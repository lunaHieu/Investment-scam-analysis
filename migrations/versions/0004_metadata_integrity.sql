-- @statement
CREATE FUNCTION eng01_required_strings(v JSONB, keys TEXT[]) RETURNS BOOLEAN LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT COALESCE(bool_and(COALESCE(jsonb_typeof(v->key)='string' AND length(trim(v->>key))>0,FALSE)),FALSE) FROM unnest(keys) key
$$;
REVOKE ALL ON FUNCTION eng01_required_strings(JSONB,TEXT[]) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_required_strings(JSONB,TEXT[]) TO eng01_app,eng01_reviewer;
ALTER TABLE model_predictions ADD CONSTRAINT prediction_nonempty_lineage CHECK(
 eng01_required_strings(lineage,ARRAY['model_sha256','calibrator_sha256','data_manifest_id','split_manifest_id'])
 AND length(trim(model_version))>0 AND length(trim(rulebase_version))>0 AND length(trim(preprocessor_version))>0 AND length(trim(extractor_version))>0
 AND (p_calibrated IS NULL OR (calibration_version IS NOT NULL AND length(trim(calibration_version))>0)));
ALTER TABLE verification_turns ADD CONSTRAINT observation_strings CHECK(eng01_required_strings(fact_observation,
 ARRAY['observation_id','source_id','question_id','answer','provenance','verification_status','observed_at']));
ALTER TABLE kb_candidates ADD COLUMN sanitization_version TEXT NOT NULL CHECK(length(trim(sanitization_version))>0),
 ADD CONSTRAINT candidate_actor_names CHECK(length(trim(prepared_by))>0 AND (reviewed_by IS NULL OR length(trim(reviewed_by))>0));
GRANT INSERT(sanitization_version) ON kb_candidates TO eng01_app;
ALTER TABLE audit_and_integration_logs
 ADD CONSTRAINT audit_event_code CHECK(security_event IS NULL OR security_event ~ '^[A-Z][A-Z0-9_]{0,79}$'),
 ADD CONSTRAINT audit_endpoint CHECK(endpoint ~ '^/api/v1/[A-Za-z0-9_/{}/-]{1,180}$'),
 ADD CONSTRAINT audit_generation CHECK(generation_mode IS NULL OR generation_mode IN ('SKIPPED','KN_CACHE_HIT','LLM_GROUNDED','DETERMINISTIC_FALLBACK')),
 ADD CONSTRAINT audit_latency_object CHECK(jsonb_typeof(latency_ms)='object');
-- @statement
CREATE FUNCTION eng01_guard_request() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE fingerprint TEXT;
BEGIN
 IF TG_OP='UPDATE' THEN RAISE EXCEPTION 'Request identity and TTL are immutable' USING ERRCODE='55000'; END IF;
 NEW.created_at=clock_timestamp();
 IF NEW.expires_at<=NEW.created_at OR NEW.expires_at>NEW.created_at+INTERVAL '10 minutes' THEN
  RAISE EXCEPTION 'Live request TTL must be within ten minutes of server time' USING ERRCODE='23514'; END IF;
 IF NEW.raw_text_hash IS NOT NULL AND NEW.raw_text_hash !~ '^[a-f0-9]{64}$' THEN
  RAISE EXCEPTION 'Invalid text fingerprint' USING ERRCODE='23514'; END IF;
 FOR fingerprint IN SELECT jsonb_array_elements_text(NEW.url_fingerprints) LOOP
  IF fingerprint !~ '^[a-f0-9]{64}$' THEN RAISE EXCEPTION 'Store raw URLs in TTL sources, not metadata' USING ERRCODE='23514'; END IF;
 END LOOP;
 RETURN NEW;
END $$;
CREATE TRIGGER request_metadata_guard BEFORE INSERT OR UPDATE ON analysis_requests FOR EACH ROW EXECUTE FUNCTION eng01_guard_request();
REVOKE ALL ON FUNCTION eng01_guard_request() FROM PUBLIC;
-- @statement

CREATE OR REPLACE FUNCTION eng01_validate_p1_snapshot() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE prediction model_predictions%ROWTYPE; source analysis_sources%ROWTYPE; evidence JSONB; source_key TEXT; attribution JSONB; dimension RECORD; reference TEXT;
BEGIN
 IF NEW.prediction_id IS NOT NULL THEN
   SELECT * INTO prediction FROM model_predictions WHERE prediction_id=NEW.prediction_id AND request_id=NEW.request_id;
   IF NOT FOUND OR (NEW.calibrated_risk_score,NEW.model_version,NEW.calibration_version,NEW.rulebase_version,NEW.preprocessor_version,NEW.extractor_version)
     IS DISTINCT FROM (prediction.p_calibrated,prediction.model_version,prediction.calibration_version,prediction.rulebase_version,prediction.preprocessor_version,prediction.extractor_version) THEN
     RAISE EXCEPTION 'P1 and prediction lineage disagree' USING ERRCODE='23514';
   END IF;
 END IF;
 IF NEW.kb_version IS NOT NULL AND NOT EXISTS(SELECT 1 FROM knowledge_releases WHERE kb_version=NEW.kb_version AND status='PUBLISHED') THEN
   RAISE EXCEPTION 'P1 requires a published knowledge release' USING ERRCODE='23514';
 END IF;
 FOR source_key IN SELECT jsonb_array_elements_text(NEW.provenance_snapshot->'source_ids') LOOP
   IF NOT EXISTS(SELECT 1 FROM analysis_sources WHERE source_id=source_key AND request_id=NEW.request_id AND content IS NOT NULL AND expires_at>clock_timestamp()) THEN
     RAISE EXCEPTION 'P1 source does not belong to live request' USING ERRCODE='23514';
   END IF;
 END LOOP;
 FOR evidence IN SELECT jsonb_array_elements(NEW.evidence_spans) LOOP
   IF NOT eng01_json_object(evidence,ARRAY['span_id','source_id','rule_id','start_idx','end_idx','severity','offset_unit'],
      ARRAY['span_id','source_id','rule_id','start_idx','end_idx','severity','offset_unit'])
      OR evidence->>'offset_unit'<>'unicode_code_point'
      OR NOT (NEW.provenance_snapshot->'source_ids') ? (evidence->>'source_id') THEN
     RAISE EXCEPTION 'Evidence metadata invalid; raw matched_text is not persistent' USING ERRCODE='23514';
   END IF;
   SELECT * INTO source FROM analysis_sources WHERE source_id=evidence->>'source_id' AND request_id=NEW.request_id;
   IF (evidence->>'start_idx')::INTEGER<0 OR (evidence->>'end_idx')::INTEGER<=(evidence->>'start_idx')::INTEGER
      OR (evidence->>'end_idx')::INTEGER>char_length(source.content) THEN
     RAISE EXCEPTION 'Evidence locator exceeds original source' USING ERRCODE='23514';
   END IF;
 END LOOP;
 FOR attribution IN SELECT jsonb_array_elements(NEW.feature_contributions) LOOP
   IF NOT eng01_json_object(attribution,ARRAY['attribution_id','evidence_ids','method_id','value'],ARRAY['attribution_id','evidence_ids','method_id','value'])
      OR NOT eng01_code_array(attribution->'evidence_ids') OR jsonb_typeof(attribution->'value')<>'number'
      OR NOT COALESCE((attribution->>'method_id') ~ '^[A-Za-z0-9_.-]{1,64}$',FALSE) THEN
     RAISE EXCEPTION 'Attribution must contain metadata only' USING ERRCODE='23514';
   END IF;
 END LOOP;
 FOR dimension IN SELECT * FROM jsonb_each(NEW.dimension_scores) LOOP
   IF dimension.key NOT IN ('financial_claims','url_infrastructure','precedent_similarity','manipulation_language')
      OR jsonb_typeof(dimension.value)<>'number' OR (dimension.value::TEXT)::NUMERIC NOT BETWEEN 0 AND 1 THEN
     RAISE EXCEPTION 'Dimensions must be defined numeric metadata' USING ERRCODE='23514';
   END IF;
 END LOOP;

 IF (SELECT count(DISTINCT x->>'span_id') FROM jsonb_array_elements(NEW.evidence_spans) x)<>jsonb_array_length(NEW.evidence_spans) THEN
  RAISE EXCEPTION 'Duplicate evidence identifiers' USING ERRCODE='23514'; END IF;
 FOR evidence IN SELECT jsonb_array_elements(NEW.evidence_spans) LOOP
  IF NOT COALESCE((evidence->>'span_id') ~ '^[A-Za-z0-9_-]{1,120}$',FALSE)
   OR evidence->>'rule_id' NOT IN ('FIN_R01','FIN_R02','FIN_R03','FIN_R04','FIN_R05','URL_R01','URL_R02','URL_R03','URL_R04')
   OR evidence->>'severity' NOT IN ('MEDIUM','HIGH') THEN
    RAISE EXCEPTION 'Evidence requires defined rule/locator metadata' USING ERRCODE='23514'; END IF;
 END LOOP;
 FOR attribution IN SELECT jsonb_array_elements(NEW.feature_contributions) LOOP
  FOR reference IN SELECT jsonb_array_elements_text(attribution->'evidence_ids') LOOP
   IF NOT EXISTS(SELECT 1 FROM jsonb_array_elements(NEW.evidence_spans) x WHERE x->>'span_id'=reference) THEN
    RAISE EXCEPTION 'Attribution refers to missing evidence' USING ERRCODE='23514'; END IF;
  END LOOP;
 END LOOP;
 RETURN NEW;
END $$;
