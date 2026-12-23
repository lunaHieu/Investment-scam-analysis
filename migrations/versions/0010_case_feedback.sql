ALTER TABLE case_principals DROP CONSTRAINT case_principals_role_check;
ALTER TABLE case_principals ADD CONSTRAINT case_principals_role_check
    CHECK (role IN ('OWNER','OPS_ADMIN','CASE_REVIEWER'));

CREATE TABLE case_reviewers (
    request_id TEXT NOT NULL REFERENCES analysis_requests ON DELETE CASCADE,
    principal_id UUID NOT NULL REFERENCES case_principals,
    PRIMARY KEY(request_id,principal_id)
);
CREATE INDEX case_reviewers_principal_idx ON case_reviewers(principal_id);

CREATE TABLE case_feedback (
    feedback_id UUID PRIMARY KEY,
    request_id TEXT NOT NULL,
    owner_id UUID NOT NULL,
    p1_id UUID NOT NULL,
    input_revision INTEGER NOT NULL CHECK(input_revision > 0),
    category TEXT NOT NULL CHECK(category IN ('INCORRECT_RESULT','MISSING_CONTEXT','OTHER')),
    note TEXT NOT NULL CHECK(length(note) BETWEEN 1 AND 1000),
    revision INTEGER NOT NULL DEFAULT 1 CHECK(revision IN (1,2)),
    status TEXT NOT NULL DEFAULT 'OPEN' CHECK(status IN ('OPEN','RESOLVED')),
    create_key CHAR(64) NOT NULL CHECK(create_key ~ '^[a-f0-9]{64}$'),
    create_payload JSONB NOT NULL,
    create_receipt JSONB NOT NULL,
    resolve_key CHAR(64),
    resolve_payload JSONB,
    reason TEXT,
    conclusion TEXT CHECK(conclusion IN ('CONFIRMED','CORRECTION_NEEDED','INSUFFICIENT_EVIDENCE')),
    reviewer_id UUID REFERENCES case_principals,
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    resolved_at TIMESTAMPTZ,
    FOREIGN KEY(request_id,owner_id) REFERENCES case_owners(request_id,principal_id) ON DELETE CASCADE,
    FOREIGN KEY(p1_id,request_id) REFERENCES p1_assessments(p1_id,request_id) ON DELETE CASCADE,
    UNIQUE(request_id,owner_id,create_key),
    CHECK ((status='OPEN' AND revision=1 AND resolve_key IS NULL AND resolve_payload IS NULL
            AND reason IS NULL AND conclusion IS NULL AND reviewer_id IS NULL AND resolved_at IS NULL)
        OR (status='RESOLVED' AND revision=2 AND resolve_key ~ '^[a-f0-9]{64}$'
            AND resolve_payload IS NOT NULL AND length(reason) BETWEEN 1 AND 1000
            AND conclusion IS NOT NULL AND reviewer_id IS NOT NULL AND resolved_at IS NOT NULL))
);
CREATE INDEX case_feedback_request_idx ON case_feedback(request_id,created_at);

CREATE FUNCTION eng01_feedback_receipt(f case_feedback) RETURNS JSONB
LANGUAGE sql IMMUTABLE SET search_path TO pg_catalog, public, pg_temp AS $$
    SELECT jsonb_build_object(
        'feedback_id',f.feedback_id,'request_id',f.request_id,'p1_id',f.p1_id,
        'input_revision',f.input_revision,'category',f.category,'note',f.note,
        'revision',f.revision,'status',f.status,'created_at',f.created_at,
        'reason',f.reason,'conclusion',f.conclusion,'reviewer_id',f.reviewer_id,'resolved_at',f.resolved_at)
$$;

CREATE FUNCTION eng01_feedback(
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
        SELECT input_revision INTO input_rev FROM public.agent_verification_cases WHERE request_id=rid;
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

REVOKE ALL ON FUNCTION eng01_feedback_receipt(case_feedback),
    eng01_feedback(TEXT,TEXT,TEXT,UUID,TEXT,JSONB) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_feedback(TEXT,TEXT,TEXT,UUID,TEXT,JSONB) TO eng01_app;
