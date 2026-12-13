-- @statement
DO $$ BEGIN
 IF EXISTS(SELECT 1 FROM analysis_requests) OR EXISTS(SELECT 1 FROM knowledge_base)
    OR EXISTS(SELECT 1 FROM question_bank) OR EXISTS(SELECT 1 FROM kb_candidates) THEN
   RAISE EXCEPTION '0002 requires verified backfill for existing data; automatic fabricated lineage is forbidden';
 END IF;
END $$;
-- @statement
CREATE FUNCTION eng01_json_object(v JSONB, required_keys TEXT[], allowed_keys TEXT[])
RETURNS BOOLEAN LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT CASE WHEN jsonb_typeof(v)='object' THEN v ?& required_keys AND (v-allowed_keys)='{}'::jsonb ELSE FALSE END
$$;
-- @statement
CREATE FUNCTION eng01_code_array(v JSONB) RETURNS BOOLEAN LANGUAGE SQL IMMUTABLE STRICT AS $$
 SELECT CASE WHEN jsonb_typeof(v)='array' THEN NOT EXISTS(
   SELECT 1 FROM jsonb_array_elements(v) x WHERE jsonb_typeof(x)!='string' OR length(x #>> '{}') NOT BETWEEN 1 AND 200
 ) ELSE FALSE END
$$;
-- @statement
ALTER TABLE analysis_requests RENAME COLUMN normalized_urls TO url_fingerprints;
ALTER TABLE analysis_requests
 ALTER COLUMN expires_at SET NOT NULL,
 ALTER COLUMN expires_at SET DEFAULT (now()+INTERVAL '10 minutes'),
 ADD CONSTRAINT request_ttl CHECK(expires_at<=created_at+INTERVAL '10 minutes'),
 ADD CONSTRAINT fingerprint_array CHECK(eng01_code_array(url_fingerprints));
-- @statement
CREATE TABLE knowledge_releases (
 kb_version TEXT PRIMARY KEY, parent_version TEXT REFERENCES knowledge_releases,
 prepared_by TEXT NOT NULL CHECK(length(trim(prepared_by))>0),
 status TEXT NOT NULL DEFAULT 'DRAFT' CHECK(status IN ('DRAFT','PUBLISHED')),
 embedding_model TEXT, embedding_dimensions INTEGER CHECK(embedding_dimensions>0),
 embedding_version TEXT, manifest_sha256 CHAR(64), approved_by TEXT, approved_at TIMESTAMPTZ,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 CHECK(status='DRAFT' OR (approved_by IS NOT NULL AND approved_at IS NOT NULL AND manifest_sha256 ~ '^[a-f0-9]{64}$')),
 CHECK(approved_by IS NULL OR prepared_by<>approved_by)
);
CREATE TABLE knowledge_active_release (
 singleton BOOLEAN PRIMARY KEY DEFAULT TRUE CHECK(singleton),
 kb_version TEXT NOT NULL REFERENCES knowledge_releases, changed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE knowledge_release_events (
 event_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 action TEXT NOT NULL CHECK(action IN ('PUBLISH','ROLLBACK')),
 previous_version TEXT REFERENCES knowledge_releases, target_version TEXT NOT NULL REFERENCES knowledge_releases,
 actor_id TEXT NOT NULL, database_actor TEXT NOT NULL,
 manifest_sha256 CHAR(64) NOT NULL CHECK(manifest_sha256 ~ '^[a-f0-9]{64}$'),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
-- @statement
CREATE TABLE analysis_sources (
 source_id TEXT PRIMARY KEY CHECK(source_id ~ '^[A-Za-z0-9_-]{1,120}$'), request_id TEXT NOT NULL REFERENCES analysis_requests ON DELETE CASCADE,
 kind TEXT NOT NULL CHECK(kind IN ('TEXT','URL','OCR_TEXT')),
 content TEXT, content_sha256 CHAR(64) NOT NULL CHECK(content_sha256 ~ '^[a-f0-9]{64}$'),
 provenance JSONB NOT NULL CHECK(eng01_code_array(provenance)),
 expires_at TIMESTAMPTZ NOT NULL, purged_at TIMESTAMPTZ,
 UNIQUE(source_id,request_id),
 CHECK((content IS NOT NULL AND purged_at IS NULL) OR (content IS NULL AND purged_at IS NOT NULL))
);
-- @statement
CREATE FUNCTION eng01_guard_source() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE expiry TIMESTAMPTZ;
BEGIN
 IF TG_OP='UPDATE' THEN
   IF (NEW.source_id,NEW.request_id,NEW.kind,NEW.content_sha256,NEW.provenance,NEW.expires_at)
      IS DISTINCT FROM (OLD.source_id,OLD.request_id,OLD.kind,OLD.content_sha256,OLD.provenance,OLD.expires_at)
      OR OLD.content IS NULL OR NEW.content IS NOT NULL OR OLD.expires_at>clock_timestamp() THEN
     RAISE EXCEPTION 'Source snapshots are immutable except expiry purging' USING ERRCODE='23514';
   END IF;
   NEW.purged_at=clock_timestamp(); RETURN NEW;
 END IF;
 SELECT expires_at INTO expiry FROM analysis_requests WHERE request_id=NEW.request_id;
 IF expiry IS NULL OR expiry<=clock_timestamp() OR NEW.expires_at IS DISTINCT FROM expiry OR NEW.content IS NULL THEN
   RAISE EXCEPTION 'Source requires an unexpired request with the same TTL' USING ERRCODE='23514';
 END IF;
 IF NEW.content_sha256<>encode(sha256(convert_to(NEW.content,'UTF8')),'hex') THEN
   RAISE EXCEPTION 'Source content hash mismatch' USING ERRCODE='23514';
 END IF;
 IF EXISTS(SELECT 1 FROM jsonb_array_elements_text(NEW.provenance) x WHERE x NOT IN ('raw_text','pasted_url','ocr_extracted','user_edited_ocr')) THEN
   RAISE EXCEPTION 'Unsupported source provenance' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER analysis_source_guard BEFORE INSERT OR UPDATE ON analysis_sources FOR EACH ROW EXECUTE FUNCTION eng01_guard_source();
-- @statement
ALTER TABLE model_predictions
 ADD COLUMN rulebase_version TEXT NOT NULL,
 ADD COLUMN preprocessor_version TEXT NOT NULL,
 ADD COLUMN extractor_version TEXT NOT NULL,
 ADD COLUMN lineage JSONB NOT NULL,
 ADD CONSTRAINT prediction_identity UNIQUE(prediction_id,request_id),
 ADD CONSTRAINT prediction_lineage_shape CHECK(eng01_json_object(lineage,
   ARRAY['model_sha256','calibrator_sha256','data_manifest_id','split_manifest_id'],
   ARRAY['model_sha256','calibrator_sha256','data_manifest_id','split_manifest_id'])
   AND jsonb_typeof(lineage->'model_sha256')='string' AND jsonb_typeof(lineage->'calibrator_sha256')='string'
   AND jsonb_typeof(lineage->'data_manifest_id')='string' AND jsonb_typeof(lineage->'split_manifest_id')='string'
   AND (lineage->>'model_sha256') ~ '^[a-f0-9]{64}$' AND (lineage->>'calibrator_sha256') ~ '^[a-f0-9]{64}$'
   AND length(lineage->>'data_manifest_id')>0 AND length(lineage->>'split_manifest_id')>0),
 ADD CONSTRAINT prediction_branch_bounds CHECK(
  (p_stat IS NULL OR p_stat BETWEEN 0 AND 1) AND (p_enc IS NULL OR p_enc BETWEEN 0 AND 1)
  AND (s_rule IS NULL OR s_rule BETWEEN 0 AND 1) AND (p_raw IS NULL OR p_raw BETWEEN 0 AND 1));
-- @statement
CREATE FUNCTION eng01_immutable_snapshot() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'Immutable snapshot; create a new record/version' USING ERRCODE='55000'; END $$;
CREATE TRIGGER predictions_no_update BEFORE UPDATE ON model_predictions FOR EACH ROW EXECUTE FUNCTION eng01_immutable_snapshot();
CREATE TRIGGER release_events_no_change BEFORE UPDATE OR DELETE ON knowledge_release_events FOR EACH ROW EXECUTE FUNCTION eng01_immutable_snapshot();
-- @statement
ALTER TABLE p1_assessments
 ADD COLUMN prediction_id UUID,
 ADD COLUMN rulebase_version TEXT NOT NULL,
 ADD COLUMN preprocessor_version TEXT NOT NULL,
 ADD COLUMN extractor_version TEXT NOT NULL,
 ADD COLUMN kb_version TEXT REFERENCES knowledge_releases,
 ADD COLUMN provenance_snapshot JSONB NOT NULL,
 ADD CONSTRAINT p1_prediction_request_fk FOREIGN KEY(prediction_id,request_id)
  REFERENCES model_predictions(prediction_id,request_id) DEFERRABLE INITIALLY DEFERRED,
 ADD CONSTRAINT p1_prediction_required CHECK(calibrated_risk_score IS NULL OR prediction_id IS NOT NULL),
 ADD CONSTRAINT p1_snapshot_shape CHECK(eng01_json_object(provenance_snapshot,ARRAY['schema_version','source_ids'],ARRAY['schema_version','source_ids'])
  AND provenance_snapshot->>'schema_version'='1' AND eng01_code_array(provenance_snapshot->'source_ids')
  AND jsonb_array_length(provenance_snapshot->'source_ids')>0),
 ADD CONSTRAINT evidence_array CHECK(jsonb_typeof(evidence_spans)='array'),
 ADD CONSTRAINT attribution_array CHECK(jsonb_typeof(feature_contributions)='array'),
 ADD CONSTRAINT dimensions_object CHECK(jsonb_typeof(dimension_scores)='object');
-- @statement
CREATE FUNCTION eng01_validate_p1_snapshot() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE prediction model_predictions%ROWTYPE; source analysis_sources%ROWTYPE; evidence JSONB; source_key TEXT; attribution JSONB; dimension RECORD;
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
 RETURN NEW;
END $$;
CREATE TRIGGER p1_snapshot_guard BEFORE INSERT ON p1_assessments FOR EACH ROW EXECUTE FUNCTION eng01_validate_p1_snapshot();
-- @statement
ALTER TABLE knowledge_base
 ADD COLUMN source_url TEXT NOT NULL CHECK(source_url ~ '^https?://'),
 ADD COLUMN source_locator TEXT NOT NULL CHECK(length(trim(source_locator))>0),
 ADD COLUMN rights_record TEXT NOT NULL CHECK(length(trim(rights_record))>0),
 ADD COLUMN retrieved_at TIMESTAMPTZ NOT NULL,
 ADD COLUMN content_sha256 CHAR(64) NOT NULL,
 ADD COLUMN embedding_model TEXT, ADD COLUMN embedding_dimensions INTEGER, ADD COLUMN embedding_version TEXT,
 ADD CONSTRAINT kb_release_fk FOREIGN KEY(kb_version) REFERENCES knowledge_releases,
 ADD CONSTRAINT kb_embedding CHECK(embedding IS NULL OR (embedding_model IS NOT NULL AND embedding_version IS NOT NULL
   AND embedding_dimensions>0 AND vector_dims(embedding)=embedding_dimensions));
ALTER TABLE question_bank ADD COLUMN fact_id TEXT NOT NULL,
 ADD CONSTRAINT question_release_fk FOREIGN KEY(kb_version) REFERENCES knowledge_releases,
 ADD CONSTRAINT question_identity UNIQUE(q_id,kb_version,ctx_rule_code,fact_id),
 ADD CONSTRAINT question_options CHECK(jsonb_typeof(options)='array');
ALTER TABLE kb_candidates ADD COLUMN prepared_by TEXT NOT NULL,
 ADD COLUMN reviewed_at TIMESTAMPTZ,
 ADD CONSTRAINT candidate_reviewer CHECK(status='PENDING_REVIEW' OR (reviewed_at IS NOT NULL AND reviewed_by<>prepared_by)),
 ADD CONSTRAINT candidate_payload CHECK(jsonb_typeof(proposed_payload)='object');
-- @statement
CREATE FUNCTION eng01_guard_knowledge_content() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE release knowledge_releases%ROWTYPE;
BEGIN
 SELECT * INTO release FROM knowledge_releases WHERE kb_version=COALESCE(NEW.kb_version,OLD.kb_version) FOR SHARE;
 IF NOT FOUND OR release.status<>'DRAFT' THEN
   RAISE EXCEPTION 'Published knowledge is immutable; prepare a new release' USING ERRCODE='55000';
 END IF;
 IF TG_OP='DELETE' THEN RETURN OLD; END IF;
 IF TG_TABLE_NAME='knowledge_base' THEN
   IF NEW.content_sha256<>encode(sha256(convert_to(NEW.content,'UTF8')),'hex') THEN
     RAISE EXCEPTION 'Knowledge checksum mismatch' USING ERRCODE='23514';
   END IF;
   IF NEW.embedding IS NOT NULL AND (NEW.embedding_model,NEW.embedding_dimensions,NEW.embedding_version)
      IS DISTINCT FROM (release.embedding_model,release.embedding_dimensions,release.embedding_version) THEN
     RAISE EXCEPTION 'Embedding profile differs from release' USING ERRCODE='23514';
   END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER knowledge_content_guard BEFORE INSERT OR UPDATE OR DELETE ON knowledge_base FOR EACH ROW EXECUTE FUNCTION eng01_guard_knowledge_content();
CREATE TRIGGER question_content_guard BEFORE INSERT OR UPDATE OR DELETE ON question_bank FOR EACH ROW EXECUTE FUNCTION eng01_guard_knowledge_content();
-- @statement
CREATE FUNCTION eng01_guard_release() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF OLD.status='PUBLISHED' THEN RAISE EXCEPTION 'Published release metadata is immutable' USING ERRCODE='55000'; END IF;
 IF TG_OP='DELETE' THEN RETURN OLD; END IF; RETURN NEW;
END $$;
CREATE TRIGGER release_metadata_guard BEFORE UPDATE OR DELETE ON knowledge_releases FOR EACH ROW EXECUTE FUNCTION eng01_guard_release();
-- @statement
CREATE FUNCTION eng01_release_digest(version TEXT) RETURNS TEXT LANGUAGE SQL STABLE SECURITY DEFINER
SET search_path=pg_catalog,public SET timezone='UTC' AS $$
 SELECT encode(sha256(convert_to(jsonb_build_object(
  'knowledge',COALESCE((SELECT jsonb_agg(to_jsonb(k)-ARRAY['tsv','hit_count','is_active'] ORDER BY kb_id) FROM public.knowledge_base k WHERE kb_version=version),'[]'::jsonb),
  'questions',COALESCE((SELECT jsonb_agg(to_jsonb(q)-'is_active' ORDER BY q_id) FROM public.question_bank q WHERE kb_version=version),'[]'::jsonb)
 )::TEXT,'UTF8')),'hex')
$$;
-- @statement
CREATE FUNCTION eng01_publish_knowledge(version TEXT, reviewer TEXT, expected_sha TEXT) RETURNS TEXT
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
DECLARE release public.knowledge_releases%ROWTYPE; previous TEXT; actual TEXT;
BEGIN
 SELECT * INTO release FROM public.knowledge_releases WHERE kb_version=version FOR UPDATE;
 IF NOT FOUND OR release.status<>'DRAFT' OR length(trim(reviewer))=0 OR reviewer=release.prepared_by THEN
   RAISE EXCEPTION 'Independent review of a draft release required' USING ERRCODE='23514';
 END IF;
 actual=public.eng01_release_digest(version);
 IF expected_sha IS DISTINCT FROM actual THEN RAISE EXCEPTION 'Manifest differs from reviewed content' USING ERRCODE='23514'; END IF;
 SELECT kb_version INTO previous FROM public.knowledge_active_release WHERE singleton FOR UPDATE;
 UPDATE public.knowledge_base SET is_active=TRUE WHERE kb_version=version;
 UPDATE public.question_bank SET is_active=TRUE WHERE kb_version=version;
 UPDATE public.knowledge_releases SET status='PUBLISHED',manifest_sha256=actual,approved_by=reviewer,approved_at=clock_timestamp() WHERE kb_version=version;
 INSERT INTO public.knowledge_active_release(singleton,kb_version) VALUES(TRUE,version)
  ON CONFLICT(singleton) DO UPDATE SET kb_version=EXCLUDED.kb_version,changed_at=clock_timestamp();
 INSERT INTO public.knowledge_release_events(action,previous_version,target_version,actor_id,database_actor,manifest_sha256)
  VALUES('PUBLISH',previous,version,reviewer,session_user,actual);
 RETURN actual;
END $$;
-- @statement
CREATE FUNCTION eng01_rollback_knowledge(version TEXT, reviewer TEXT, expected_sha TEXT) RETURNS TEXT
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
DECLARE release public.knowledge_releases%ROWTYPE; previous TEXT;
BEGIN
 SELECT * INTO release FROM public.knowledge_releases WHERE kb_version=version FOR SHARE;
 IF NOT FOUND OR release.status<>'PUBLISHED' OR release.manifest_sha256 IS DISTINCT FROM expected_sha OR length(trim(reviewer))=0 THEN
   RAISE EXCEPTION 'Rollback requires a previously approved release and checksum' USING ERRCODE='23514';
 END IF;
 SELECT kb_version INTO previous FROM public.knowledge_active_release WHERE singleton FOR UPDATE;
 INSERT INTO public.knowledge_active_release(singleton,kb_version) VALUES(TRUE,version)
  ON CONFLICT(singleton) DO UPDATE SET kb_version=EXCLUDED.kb_version,changed_at=clock_timestamp();
 INSERT INTO public.knowledge_release_events(action,previous_version,target_version,actor_id,database_actor,manifest_sha256)
  VALUES('ROLLBACK',previous,version,reviewer,session_user,expected_sha);
 RETURN version;
END $$;
-- @statement
ALTER TABLE verification_sessions
 ALTER COLUMN session_status SET DEFAULT 'ACTIVE',
 ADD COLUMN revision INTEGER NOT NULL DEFAULT 1 CHECK(revision>0),
 ADD COLUMN payload_sha256 CHAR(64) NOT NULL CHECK(payload_sha256 ~ '^[a-f0-9]{64}$'),
 ADD COLUMN kb_version TEXT NOT NULL REFERENCES knowledge_releases,
 ADD COLUMN updated_at TIMESTAMPTZ NOT NULL DEFAULT now();
ALTER TABLE verification_turns
 ADD COLUMN expected_revision INTEGER NOT NULL CHECK(expected_revision>0),
 ADD COLUMN session_revision INTEGER NOT NULL CHECK(session_revision>1),
 ADD COLUMN idempotency_key TEXT NOT NULL,
 ADD COLUMN payload_sha256 CHAR(64) NOT NULL CHECK(payload_sha256 ~ '^[a-f0-9]{64}$'),
 ADD COLUMN source_id TEXT NOT NULL REFERENCES analysis_sources,
 ADD COLUMN question_kb_version TEXT NOT NULL,
 ADD COLUMN fact_id TEXT NOT NULL,
 ADD CONSTRAINT turn_retry_key UNIQUE(session_id,idempotency_key),
 ADD CONSTRAINT turn_distinct_fact UNIQUE(session_id,fact_id),
 ADD CONSTRAINT turn_question_fk FOREIGN KEY(question_code,question_kb_version,target_ctx_rule,fact_id)
  REFERENCES question_bank(q_id,kb_version,ctx_rule_code,fact_id),
 ADD CONSTRAINT fact_shape CHECK(eng01_json_object(fact_observation,
  ARRAY['observation_id','source_id','question_id','answer','provenance','verification_status','observed_at'],
  ARRAY['observation_id','source_id','question_id','answer','provenance','verification_status','observed_at'])
  AND fact_observation->>'provenance'='user_reported' AND fact_observation->>'verification_status'='UNVERIFIED'
  AND fact_observation->>'answer'=answer_code AND fact_observation->>'source_id'=source_id
  AND fact_observation->>'question_id'=question_code);
-- @statement
CREATE FUNCTION eng01_guard_session() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='INSERT' THEN
   IF NEW.turn_count<>0 OR NEW.revision<>1 OR NEW.session_status<>'ACTIVE'
     OR NOT EXISTS(SELECT 1 FROM knowledge_releases WHERE kb_version=NEW.kb_version AND status='PUBLISHED')
     OR NOT EXISTS(SELECT 1 FROM analysis_requests WHERE request_id=NEW.request_id AND expires_at>clock_timestamp()) THEN
     RAISE EXCEPTION 'Session requires a live request and a published question release' USING ERRCODE='23514';
   END IF;
 ELSE
   IF (NEW.request_id,NEW.p1_id,NEW.kb_version,NEW.payload_sha256,NEW.idempotency_key)
      IS DISTINCT FROM (OLD.request_id,OLD.p1_id,OLD.kb_version,OLD.payload_sha256,OLD.idempotency_key)
      OR (OLD.session_status<>'ACTIVE' AND NEW.session_status<>OLD.session_status)
      OR (pg_trigger_depth()<2 AND (NEW.turn_count,NEW.revision) IS DISTINCT FROM (OLD.turn_count,OLD.revision)) THEN
     RAISE EXCEPTION 'Session identity/counters/state are controlled transactionally' USING ERRCODE='23514';
   END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER session_guard BEFORE INSERT OR UPDATE ON verification_sessions FOR EACH ROW EXECUTE FUNCTION eng01_guard_session();
-- @statement
CREATE FUNCTION eng01_record_turn() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
DECLARE session public.verification_sessions%ROWTYPE;
BEGIN
 SELECT * INTO session FROM public.verification_sessions WHERE session_id=NEW.session_id FOR UPDATE;
 IF NOT FOUND OR session.session_status<>'ACTIVE' OR session.turn_count>=3 OR NEW.expected_revision<>session.revision
   OR NEW.turn_index<>session.turn_count+1 OR NEW.question_kb_version<>session.kb_version
   OR NOT EXISTS(SELECT 1 FROM public.analysis_requests WHERE request_id=session.request_id AND expires_at>clock_timestamp())
   OR NOT EXISTS(SELECT 1 FROM public.analysis_sources WHERE source_id=NEW.source_id AND request_id=session.request_id AND expires_at>clock_timestamp()) THEN
   RAISE EXCEPTION 'Stale revision, wrong source/question release or closed session' USING ERRCODE='23514';
 END IF;
 NEW.session_revision=session.revision+1;
 UPDATE public.verification_sessions SET turn_count=turn_count+1,revision=revision+1,
  session_status=CASE WHEN turn_count+1=3 THEN 'COMPLETED' ELSE 'ACTIVE' END,updated_at=clock_timestamp()
  WHERE session_id=NEW.session_id;
 RETURN NEW;
END $$;
CREATE TRIGGER turn_record_guard BEFORE INSERT ON verification_turns FOR EACH ROW EXECUTE FUNCTION eng01_record_turn();
CREATE TRIGGER turns_no_update BEFORE UPDATE ON verification_turns FOR EACH ROW EXECUTE FUNCTION eng01_immutable_snapshot();
-- @statement
CREATE FUNCTION eng01_purge_expired(batch_size INTEGER DEFAULT 100) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
DECLARE source_count INTEGER; feature_count INTEGER;
BEGIN
 IF batch_size NOT BETWEEN 1 AND 1000 THEN RAISE EXCEPTION 'Batch size out of range' USING ERRCODE='23514'; END IF;
 WITH due AS (SELECT source_id FROM public.analysis_sources WHERE expires_at<=clock_timestamp() AND content IS NOT NULL
  ORDER BY expires_at LIMIT batch_size FOR UPDATE SKIP LOCKED)
 UPDATE public.analysis_sources s SET content=NULL,purged_at=clock_timestamp() FROM due WHERE s.source_id=due.source_id;
 GET DIAGNOSTICS source_count=ROW_COUNT;
 WITH due AS (SELECT f.feature_id FROM public.extracted_features f JOIN public.analysis_requests r USING(request_id)
  WHERE r.expires_at<=clock_timestamp() ORDER BY r.expires_at LIMIT batch_size FOR UPDATE OF f SKIP LOCKED)
 DELETE FROM public.extracted_features f USING due WHERE f.feature_id=due.feature_id;
 GET DIAGNOSTICS feature_count=ROW_COUNT;
 RETURN jsonb_build_object('sources_purged',source_count,'features_deleted',feature_count);
END $$;
-- @statement
CREATE INDEX request_expiry_idx ON analysis_requests(expires_at);
CREATE INDEX source_request_idx ON analysis_sources(request_id);
CREATE INDEX source_live_expiry_idx ON analysis_sources(expires_at) WHERE content IS NOT NULL;
CREATE INDEX feature_request_idx ON extracted_features(request_id);
CREATE INDEX prediction_request_idx ON model_predictions(request_id);
CREATE INDEX session_p1_idx ON verification_sessions(p1_id,request_id);
CREATE INDEX audit_request_time_idx ON audit_and_integration_logs(request_id,created_at);
CREATE INDEX candidate_status_idx ON kb_candidates(status);
CREATE INDEX kb_release_idx ON knowledge_base(kb_version);
CREATE INDEX question_release_idx ON question_bank(kb_version,ctx_rule_code);
-- @statement
ALTER TABLE analysis_sources ENABLE ROW LEVEL SECURITY;
CREATE POLICY live_source_runtime ON analysis_sources FOR SELECT TO eng01_app USING(expires_at>clock_timestamp() AND content IS NOT NULL);
CREATE POLICY source_runtime_insert ON analysis_sources FOR INSERT TO eng01_app WITH CHECK(expires_at>clock_timestamp());
ALTER TABLE extracted_features ENABLE ROW LEVEL SECURITY;
CREATE POLICY live_features_runtime ON extracted_features FOR SELECT TO eng01_app USING(EXISTS(SELECT 1 FROM analysis_requests r WHERE r.request_id=extracted_features.request_id AND r.expires_at>clock_timestamp()));
CREATE POLICY feature_runtime_insert ON extracted_features FOR INSERT TO eng01_app WITH CHECK(EXISTS(SELECT 1 FROM analysis_requests r WHERE r.request_id=extracted_features.request_id AND r.expires_at>clock_timestamp()));
ALTER TABLE knowledge_base ENABLE ROW LEVEL SECURITY;
ALTER TABLE question_bank ENABLE ROW LEVEL SECURITY;
CREATE POLICY published_kb_runtime ON knowledge_base FOR SELECT TO eng01_app USING(is_active AND EXISTS(SELECT 1 FROM knowledge_releases r WHERE r.kb_version=knowledge_base.kb_version AND r.status='PUBLISHED'));
CREATE POLICY published_questions_runtime ON question_bank FOR SELECT TO eng01_app USING(is_active AND EXISTS(SELECT 1 FROM knowledge_releases r WHERE r.kb_version=question_bank.kb_version AND r.status='PUBLISHED'));
CREATE POLICY reviewer_kb ON knowledge_base FOR SELECT TO eng01_reviewer USING(TRUE);
CREATE POLICY reviewer_questions ON question_bank FOR SELECT TO eng01_reviewer USING(TRUE);
-- @statement
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM eng01_app,eng01_maintenance,eng01_reviewer;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO eng01_app;
GRANT INSERT ON analysis_requests,analysis_sources,extracted_features,model_predictions,p1_assessments,p2_shadow_assessments,audit_and_integration_logs TO eng01_app;
GRANT INSERT(session_id,request_id,p1_id,ctx_policy_version,idempotency_key,payload_sha256,kb_version) ON verification_sessions TO eng01_app;
GRANT UPDATE(session_status,stop_reason) ON verification_sessions TO eng01_app;
GRANT INSERT ON verification_turns TO eng01_app;
GRANT INSERT(cand_id,source_request_id,sanitized_pattern,proposed_payload,prepared_by) ON kb_candidates TO eng01_app;
GRANT SELECT ON knowledge_releases,knowledge_active_release,knowledge_release_events,knowledge_base,question_bank,kb_candidates TO eng01_reviewer;
GRANT UPDATE(status,reviewed_by,reviewed_at) ON kb_candidates TO eng01_reviewer;
-- @statement
DO $$ DECLARE fn TEXT; BEGIN
 FOR fn IN SELECT p.oid::regprocedure::TEXT FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='public' AND p.proname LIKE 'eng01_%' LOOP
  EXECUTE 'REVOKE ALL ON FUNCTION '||fn||' FROM PUBLIC';
 END LOOP;
END $$;
GRANT EXECUTE ON FUNCTION eng01_json_object(JSONB,TEXT[],TEXT[]),eng01_code_array(JSONB) TO eng01_app,eng01_reviewer;
GRANT EXECUTE ON FUNCTION eng01_release_digest(TEXT),eng01_publish_knowledge(TEXT,TEXT,TEXT),eng01_rollback_knowledge(TEXT,TEXT,TEXT) TO eng01_reviewer;
GRANT EXECUTE ON FUNCTION eng01_purge_expired(INTEGER) TO eng01_maintenance;
