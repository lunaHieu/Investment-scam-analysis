CREATE TABLE case_assessments (
    request_id TEXT PRIMARY KEY REFERENCES analysis_requests ON DELETE CASCADE,
    principal_id UUID NOT NULL,
    parent_request_id TEXT,
    input_revision INTEGER NOT NULL CHECK(input_revision>0),
    idempotency_sha256 CHAR(64) NOT NULL,
    payload_sha256 CHAR(64) NOT NULL,
    receipt JSONB NOT NULL CHECK(jsonb_typeof(receipt)='object'),
    FOREIGN KEY(request_id,principal_id) REFERENCES case_owners(request_id,principal_id) ON DELETE CASCADE,
    UNIQUE(principal_id,idempotency_sha256)
);
CREATE INDEX case_assessments_parent_idx ON case_assessments(parent_request_id);
CREATE TRIGGER case_assessments_immutable BEFORE UPDATE ON case_assessments
FOR EACH ROW EXECUTE FUNCTION eng01_immutable_snapshot();

CREATE FUNCTION eng01_assessment(
    credential TEXT, operation TEXT, requested TEXT, key_hash TEXT, payload_hash TEXT,
    parent TEXT, expected INTEGER, proposed TEXT, input JSONB, output JSONB, sources JSONB
) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog, public, pg_temp AS $$
DECLARE
    actor UUID;
    entry public.case_assessments%ROWTYPE;
    parent_rev INTEGER;
    receipt JSONB;
    source JSONB;
    source_keys JSONB;
    p1 JSONB;
BEGIN
    SELECT principal_id INTO actor FROM public.case_principals WHERE credential_sha256=credential
      AND role='OWNER' AND NOT revoked AND expires_at>clock_timestamp() FOR SHARE;
    IF NOT FOUND THEN RETURN '{"error":"UNAUTHENTICATED"}'::jsonb; END IF;
    IF operation='READ' THEN
        PERFORM 1 FROM public.case_owners o JOIN public.analysis_requests r USING(request_id)
          WHERE o.principal_id=actor AND o.request_id=requested AND r.expires_at>clock_timestamp() FOR SHARE OF o,r;
        IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
        SELECT * INTO entry FROM public.case_assessments WHERE request_id=requested;
        IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
        SELECT jsonb_agg(jsonb_build_object('source_id',substring(s.source_id FROM length(requested)+2),'kind',s.kind,'content',s.content)
                         ORDER BY s.source_id) INTO source
        FROM public.analysis_sources s WHERE s.request_id=requested
          AND s.expires_at>clock_timestamp() AND s.content IS NOT NULL;
        IF source IS NULL THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
        RETURN jsonb_build_object('assessment',entry.receipt,'sources',source);
    END IF;
    IF operation NOT IN ('CREATE','LOOKUP') THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
    PERFORM pg_advisory_xact_lock(hashtextextended('intake:' || actor::text,0));
    SELECT * INTO entry FROM public.case_assessments
      WHERE principal_id=actor AND idempotency_sha256=key_hash;
    IF FOUND THEN
        IF entry.payload_sha256<>payload_hash THEN RETURN '{"error":"CONFLICT"}'::jsonb; END IF;
        PERFORM 1 FROM public.analysis_requests WHERE request_id=entry.request_id AND expires_at>clock_timestamp();
        IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
        RETURN entry.receipt;
    END IF;
    IF operation='LOOKUP' THEN RETURN jsonb_build_object('missing',true); END IF;
    parent_rev:=0;
    IF parent IS NOT NULL THEN
        PERFORM pg_advisory_xact_lock(hashtextextended('agent:' || parent,0));
        SELECT coalesce(a.input_revision,c.input_revision,1) INTO parent_rev
          FROM public.case_owners o JOIN public.analysis_requests r USING(request_id)
          LEFT JOIN public.case_assessments a USING(request_id)
          LEFT JOIN public.agent_verification_cases c USING(request_id)
          WHERE o.principal_id=actor AND o.request_id=parent AND r.expires_at>clock_timestamp() FOR SHARE OF o,r;
        IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
        IF expected IS DISTINCT FROM parent_rev THEN RETURN '{"error":"CONFLICT"}'::jsonb; END IF;
    END IF;
    receipt:=output || jsonb_build_object('request_id',proposed,'parent_request_id',parent,'input_revision',parent_rev+1);
    INSERT INTO public.analysis_requests(request_id,caller_mode,raw_text_hash,url_fingerprints)
      VALUES(proposed,'kltn_workbench',CASE WHEN input->>'text' IS NULL THEN NULL
          ELSE encode(sha256(convert_to(input->>'text','UTF8')),'hex') END,'[]'::jsonb);
    INSERT INTO public.case_owners(request_id,principal_id) VALUES(proposed,actor);
    source_keys:='[]'::jsonb;
    FOR source IN SELECT value FROM jsonb_array_elements(sources) LOOP
        INSERT INTO public.analysis_sources(source_id,request_id,kind,content,content_sha256,provenance,expires_at)
          SELECT proposed || '_' || (source->>'source_id'),proposed,source->>'kind',source->>'content',
            encode(sha256(convert_to(source->>'content','UTF8')),'hex'),
            jsonb_build_array(CASE WHEN source->>'kind'='TEXT' THEN 'raw_text' ELSE 'pasted_url' END),r.expires_at
          FROM public.analysis_requests r WHERE request_id=proposed;
        source_keys:=source_keys || jsonb_build_array(proposed || '_' || (source->>'source_id'));
    END LOOP;
    IF output->'result' IS NOT NULL AND output->'result'<>'null'::jsonb THEN
        p1:=output->'result'->'p1_assessment';
        IF p1->>'decision_status'<>'ABSTAINED' OR p1->>'calibrated_risk_score' IS NOT NULL
           OR output->'result'->'xai_tier1'->'evidence_spans'<>'[]'::jsonb THEN
            RAISE EXCEPTION 'Only no-score Gate 1 results are supported before ML integration' USING ERRCODE='23514';
        END IF;
        INSERT INTO public.p1_assessments(p1_id,request_id,decision_status,decision_reason,
            policy_version,rulebase_version,preprocessor_version,extractor_version,provenance_snapshot)
          VALUES(gen_random_uuid(),proposed,'ABSTAINED',p1->>'decision_reason',
            output->'result'->>'policy_version',output->'result'->>'rulebase_version',
            'eng01-normalizer-1.0',output->'result'->>'rulebase_version',
            jsonb_build_object('schema_version',1,'source_ids',source_keys));
    END IF;
    INSERT INTO public.case_assessments VALUES(proposed,actor,parent,parent_rev+1,key_hash,payload_hash,receipt);
    RETURN receipt;
END $$;
REVOKE ALL ON FUNCTION eng01_assessment(TEXT,TEXT,TEXT,TEXT,TEXT,TEXT,INTEGER,TEXT,JSONB,JSONB,JSONB) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_assessment(TEXT,TEXT,TEXT,TEXT,TEXT,TEXT,INTEGER,TEXT,JSONB,JSONB,JSONB) TO eng01_app;

CREATE OR REPLACE FUNCTION eng01_case_history(
    credential TEXT, requested TEXT, cursor_id TEXT, feedback_cursor UUID
) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog, public, pg_temp AS $$
DECLARE
    actor UUID;
    cursor_time TIMESTAMPTZ;
    result JSONB;
BEGIN
    SELECT principal_id INTO actor FROM public.case_principals WHERE credential_sha256=credential
      AND role='OWNER' AND NOT revoked AND expires_at>clock_timestamp() FOR SHARE;
    IF NOT FOUND THEN RETURN '{"error":"UNAUTHENTICATED"}'::jsonb; END IF;
    IF requested IS NOT NULL THEN
        PERFORM 1 FROM public.case_owners o JOIN public.analysis_requests r USING(request_id)
          WHERE o.principal_id=actor AND o.request_id=requested
          AND r.expires_at>clock_timestamp() AND r.caller_mode='kltn_workbench' FOR SHARE OF o,r;
        IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
        IF feedback_cursor IS NOT NULL THEN
            SELECT created_at INTO cursor_time FROM public.case_feedback
              WHERE request_id=requested AND owner_id=actor AND feedback_id=feedback_cursor;
            IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
        END IF;
        SELECT coalesce(jsonb_agg(public.eng01_feedback_receipt(f) ORDER BY f.created_at DESC,f.feedback_id DESC),
                        '[]'::jsonb) INTO result
        FROM (SELECT * FROM public.case_feedback WHERE request_id=requested AND owner_id=actor
              AND (feedback_cursor IS NULL OR (created_at,feedback_id)<(cursor_time,feedback_cursor))
              ORDER BY created_at DESC,feedback_id DESC LIMIT 21) f;
        RETURN jsonb_build_object('items',CASE WHEN jsonb_array_length(result)>20 THEN result-20 ELSE result END,
            'next_cursor',CASE WHEN jsonb_array_length(result)>20 THEN result->19->>'feedback_id' ELSE NULL END);
    END IF;
    IF cursor_id IS NOT NULL THEN
        SELECT r.created_at INTO cursor_time FROM public.case_owners o JOIN public.analysis_requests r USING(request_id)
          WHERE o.request_id=cursor_id AND o.principal_id=actor;
        IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
    END IF;
    SELECT coalesce(jsonb_agg(x.payload ORDER BY x.created_at DESC,x.request_id DESC),'[]'::jsonb) INTO result
    FROM (
        SELECT r.created_at,r.request_id,jsonb_build_object(
            'request_id',r.request_id,'label',o.label,'metadata_revision',o.metadata_revision,
            'created_at',r.created_at,'expires_at',r.expires_at,
            'expired',r.expires_at IS NULL OR r.expires_at<=clock_timestamp(),
            'input_revision',coalesce(a.input_revision,c.input_revision,1),
            'parent_request_id',a.parent_request_id,'assessment_state',a.receipt->>'state',
            'p1',CASE WHEN r.expires_at>clock_timestamp() AND p.p1_id IS NOT NULL
                THEN jsonb_build_object('decision_status',p.decision_status,
                'calibrated_risk_score',p.calibrated_risk_score,'policy_version',p.policy_version) ELSE NULL END
        ) AS payload
        FROM public.case_owners o JOIN public.analysis_requests r USING(request_id)
        LEFT JOIN public.p1_assessments p USING(request_id)
        LEFT JOIN public.agent_verification_cases c USING(request_id)
        LEFT JOIN public.case_assessments a USING(request_id)
        WHERE o.principal_id=actor AND r.caller_mode='kltn_workbench'
          AND (cursor_id IS NULL OR (r.created_at,r.request_id)<(cursor_time,cursor_id))
        ORDER BY r.created_at DESC,r.request_id DESC LIMIT 21
    ) x;
    RETURN jsonb_build_object('items',CASE WHEN jsonb_array_length(result)>20 THEN result-20 ELSE result END,
        'next_cursor',CASE WHEN jsonb_array_length(result)>20 THEN result->19->>'request_id' ELSE NULL END);
END $$;
REVOKE ALL ON FUNCTION eng01_case_history(TEXT,TEXT,TEXT,UUID) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_case_history(TEXT,TEXT,TEXT,UUID) TO eng01_app;

CREATE OR REPLACE FUNCTION eng01_feedback(
    p_credential TEXT, p_action TEXT, p_request TEXT, p_id UUID, p_key TEXT, p_payload JSONB
) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog, public, pg_temp AS $$
DECLARE
    actor public.case_principals%ROWTYPE;
    f public.case_feedback%ROWTYPE;
    rid TEXT;
    pid UUID;
    input_rev INTEGER;
BEGIN
    SELECT * INTO actor FROM public.case_principals WHERE credential_sha256=p_credential
      AND NOT revoked AND expires_at>clock_timestamp();
    IF NOT FOUND THEN RETURN '{"error":"UNAUTHENTICATED"}'::jsonb; END IF;
    IF p_action='CREATE' THEN
        rid := p_request;
    ELSE
        SELECT request_id INTO rid FROM public.case_feedback WHERE feedback_id=p_id;
    END IF;
    IF rid IS NULL THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
    IF NOT (
       (actor.role='OWNER' AND p_action IN ('CREATE','READ') AND EXISTS(
         SELECT 1 FROM public.case_owners WHERE request_id=rid AND principal_id=actor.principal_id))
       OR
       (actor.role='CASE_REVIEWER' AND p_action IN ('READ','RESOLVE') AND EXISTS(
         SELECT 1 FROM public.case_reviewers WHERE request_id=rid AND principal_id=actor.principal_id))
    ) THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;

    PERFORM pg_advisory_xact_lock(hashtextextended('agent:' || rid,0));
    PERFORM 1 FROM public.case_principals WHERE principal_id=actor.principal_id
      AND credential_sha256=p_credential AND NOT revoked AND expires_at>clock_timestamp() FOR SHARE;
    IF NOT FOUND THEN RETURN '{"error":"UNAUTHENTICATED"}'::jsonb; END IF;
    IF actor.role='OWNER' THEN
        PERFORM 1 FROM public.case_owners WHERE request_id=rid AND principal_id=actor.principal_id FOR SHARE;
    ELSE
        PERFORM 1 FROM public.case_reviewers WHERE request_id=rid AND principal_id=actor.principal_id FOR SHARE;
    END IF;
    IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
    PERFORM 1 FROM public.analysis_requests WHERE request_id=rid
      AND expires_at>clock_timestamp() AND caller_mode='kltn_workbench' FOR SHARE;
    IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;

    IF p_action='CREATE' THEN
        SELECT * INTO f FROM public.case_feedback WHERE request_id=rid
          AND owner_id=actor.principal_id AND create_key=p_key;
        IF FOUND THEN
            IF f.create_payload IS DISTINCT FROM p_payload THEN RETURN '{"error":"CONFLICT"}'::jsonb; END IF;
            RETURN f.create_receipt;
        END IF;
        SELECT p1_id INTO pid FROM public.p1_assessments WHERE request_id=rid;
        IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
        SELECT a.input_revision INTO input_rev FROM public.case_assessments a WHERE a.request_id=rid;
        IF NOT FOUND THEN SELECT c.input_revision INTO input_rev FROM public.agent_verification_cases c WHERE c.request_id=rid; END IF;
        input_rev := coalesce(input_rev,1);
        IF (p_payload->>'input_revision')::integer IS DISTINCT FROM input_rev THEN
            RETURN '{"error":"CONFLICT"}'::jsonb;
        END IF;
        INSERT INTO public.case_feedback(feedback_id,request_id,owner_id,p1_id,input_revision,
              category,note,create_key,create_payload,create_receipt)
          VALUES(gen_random_uuid(),rid,actor.principal_id,pid,input_rev,
              p_payload->>'category',p_payload->>'note',p_key,p_payload,'{}'::jsonb)
          RETURNING * INTO f;
        UPDATE public.case_feedback SET create_receipt=public.eng01_feedback_receipt(f)
          WHERE feedback_id=f.feedback_id;
        RETURN public.eng01_feedback_receipt(f);
    END IF;

    SELECT * INTO f FROM public.case_feedback WHERE feedback_id=p_id FOR UPDATE;
    IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
    IF p_action='READ' THEN RETURN public.eng01_feedback_receipt(f); END IF;
    IF p_action='RESOLVE' THEN
        IF f.status='RESOLVED' THEN
            IF f.reviewer_id=actor.principal_id AND f.resolve_key=p_key AND f.resolve_payload=p_payload THEN
                RETURN public.eng01_feedback_receipt(f);
            END IF;
            RETURN '{"error":"CONFLICT"}'::jsonb;
        END IF;
        IF (p_payload->>'expected_revision')::integer IS DISTINCT FROM f.revision THEN
            RETURN '{"error":"CONFLICT"}'::jsonb;
        END IF;
        UPDATE public.case_feedback SET status='RESOLVED',revision=revision+1,
          resolve_key=p_key,resolve_payload=p_payload,reason=p_payload->>'reason',
          conclusion=p_payload->>'conclusion',reviewer_id=actor.principal_id,resolved_at=clock_timestamp()
          WHERE feedback_id=p_id RETURNING * INTO f;
        RETURN public.eng01_feedback_receipt(f);
    END IF;
    RETURN '{"error":"NOT_FOUND"}'::jsonb;
END $$;

