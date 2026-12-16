CREATE TABLE case_principals (
    principal_id UUID PRIMARY KEY,
    role TEXT NOT NULL CHECK (role IN ('OWNER', 'OPS_ADMIN')),
    credential_sha256 CHAR(64) NOT NULL UNIQUE CHECK (credential_sha256 ~ '^[a-f0-9]{64}$'),
    expires_at TIMESTAMPTZ NOT NULL,
    revoked BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE case_owners (
    request_id TEXT PRIMARY KEY REFERENCES analysis_requests ON DELETE CASCADE,
    principal_id UUID NOT NULL REFERENCES case_principals,
    label TEXT NOT NULL DEFAULT '' CHECK (length(label) <= 100),
    metadata_revision INTEGER NOT NULL DEFAULT 1 CHECK (metadata_revision > 0),
    UNIQUE(request_id, principal_id)
);
CREATE INDEX case_owners_principal_idx ON case_owners(principal_id);

CREATE TABLE case_verify_tokens (
    request_id TEXT PRIMARY KEY REFERENCES agent_verification_cases ON DELETE CASCADE,
    principal_id UUID NOT NULL,
    token_sha256 CHAR(64) NOT NULL UNIQUE CHECK (token_sha256 ~ '^[a-f0-9]{64}$'),
    input_revision INTEGER NOT NULL CHECK (input_revision > 0),
    expires_at TIMESTAMPTZ NOT NULL,
    FOREIGN KEY (request_id, principal_id) REFERENCES case_owners(request_id, principal_id) ON DELETE CASCADE
);

CREATE TABLE case_access_audit (
    audit_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    principal_id UUID NOT NULL,
    action TEXT NOT NULL CHECK (action IN ('READ','EXPORT','RENAME','DELETE','ISSUE','REVOKE','OPS')),
    request_sha256 TEXT,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);

ALTER TABLE agent_verification_cases ALTER COLUMN token_sha256 DROP NOT NULL;

CREATE FUNCTION eng01_live_verify_request(token TEXT) RETURNS TEXT
LANGUAGE sql SECURITY DEFINER SET search_path TO pg_catalog, public, pg_temp AS $$
    SELECT t.request_id
    FROM public.case_verify_tokens t
    JOIN public.case_principals p USING (principal_id)
    JOIN public.agent_verification_cases c USING (request_id)
    WHERE t.token_sha256 = token AND c.input_revision = t.input_revision AND NOT c.revoked
      AND p.role = 'OWNER' AND NOT p.revoked
      AND LEAST(t.expires_at, p.expires_at) > clock_timestamp()
$$;

CREATE FUNCTION eng01_case_access(
    credential TEXT, action TEXT, requested TEXT, new_label TEXT, expected INTEGER, child TEXT
) RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog, public, pg_temp AS $$
DECLARE
    actor public.case_principals%ROWTYPE;
    owned public.case_owners%ROWTYPE;
    available_until TIMESTAMPTZ;
    input_rev INTEGER;
    result JSONB;
BEGIN
    SELECT * INTO actor FROM public.case_principals
    WHERE credential_sha256 = credential AND NOT revoked AND expires_at > clock_timestamp();
    IF NOT FOUND THEN RETURN '{"error":"UNAUTHENTICATED"}'::jsonb; END IF;

    IF action = 'OPS' AND actor.role = 'OPS_ADMIN' THEN
        SELECT jsonb_build_object('owner_actions', count(*)) INTO result
        FROM public.case_access_audit a WHERE a.action <> 'OPS';
        INSERT INTO public.case_access_audit(principal_id, action) VALUES (actor.principal_id, 'OPS');
        RETURN result;
    END IF;
    IF actor.role <> 'OWNER' OR action NOT IN ('READ','EXPORT','RENAME','DELETE','ISSUE','REVOKE') THEN
        RETURN '{"error":"NOT_FOUND"}'::jsonb;
    END IF;

    IF NOT EXISTS(SELECT 1 FROM public.case_owners
                  WHERE request_id = requested AND principal_id = actor.principal_id) THEN
        RETURN '{"error":"NOT_FOUND"}'::jsonb;
    END IF;
    PERFORM pg_advisory_xact_lock(hashtextextended('agent:' || requested, 0));
    PERFORM 1 FROM public.case_principals WHERE principal_id = actor.principal_id
      AND credential_sha256 = credential AND role = 'OWNER' AND NOT revoked AND expires_at > clock_timestamp() FOR SHARE;
    IF NOT FOUND THEN RETURN '{"error":"UNAUTHENTICATED"}'::jsonb; END IF;
    SELECT * INTO owned FROM public.case_owners
      WHERE request_id = requested AND principal_id = actor.principal_id FOR UPDATE;
    IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
    SELECT expires_at INTO available_until FROM public.analysis_requests
      WHERE request_id = requested AND caller_mode = 'kltn_workbench';
    IF NOT FOUND OR (action <> 'DELETE' AND (available_until IS NULL OR available_until <= clock_timestamp())) THEN
        RETURN '{"error":"NOT_FOUND"}'::jsonb;
    END IF;

    IF action = 'RENAME' THEN
        IF expected IS DISTINCT FROM owned.metadata_revision OR new_label IS NULL OR length(new_label) > 100 THEN
            RETURN '{"error":"CONFLICT"}'::jsonb;
        END IF;
        UPDATE public.case_owners SET label = new_label, metadata_revision = metadata_revision + 1
          WHERE request_id = requested RETURNING * INTO owned;
    ELSIF action = 'DELETE' THEN
        DELETE FROM public.analysis_requests WHERE request_id = requested;
        result := jsonb_build_object('deleted', true);
    ELSIF action = 'ISSUE' THEN
        SELECT input_revision INTO input_rev FROM public.agent_verification_cases
          WHERE request_id = requested AND NOT revoked;
        IF NOT FOUND THEN RETURN '{"error":"NOT_FOUND"}'::jsonb; END IF;
        available_until := LEAST(available_until, actor.expires_at, clock_timestamp() + interval '5 minutes');
        INSERT INTO public.case_verify_tokens(request_id, principal_id, token_sha256, input_revision, expires_at)
          VALUES (requested, actor.principal_id, child, input_rev, available_until)
          ON CONFLICT (request_id) DO UPDATE SET token_sha256 = EXCLUDED.token_sha256,
            expires_at = EXCLUDED.expires_at, input_revision = EXCLUDED.input_revision;
        result := jsonb_build_object('expires_at', available_until);
    ELSIF action = 'REVOKE' THEN
        DELETE FROM public.case_verify_tokens WHERE request_id = requested;
        result := jsonb_build_object('revoked', true);
    END IF;

    IF result IS NULL THEN
        result := jsonb_build_object('request_id', owned.request_id, 'label', owned.label,
                                     'metadata_revision', owned.metadata_revision);
        IF action = 'EXPORT' THEN
            result := result || (SELECT jsonb_build_object('p1', jsonb_build_object(
                'decision_status', p.decision_status, 'calibrated_risk_score', p.calibrated_risk_score,
                'policy_version', p.policy_version))
                FROM public.p1_assessments p WHERE p.request_id = requested);
            IF result IS NULL THEN
                result := jsonb_build_object('request_id', owned.request_id, 'label', owned.label,
                                             'metadata_revision', owned.metadata_revision, 'p1', NULL);
            END IF;
        END IF;
    END IF;
    INSERT INTO public.case_access_audit(principal_id, action, request_sha256)
        VALUES (actor.principal_id, action, encode(sha256(convert_to(requested,'UTF8')), 'hex'));
    RETURN result;
END $$;

REVOKE ALL ON FUNCTION eng01_live_verify_request(TEXT), eng01_case_access(TEXT,TEXT,TEXT,TEXT,INTEGER,TEXT) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION eng01_live_verify_request(TEXT), eng01_case_access(TEXT,TEXT,TEXT,TEXT,INTEGER,TEXT) TO eng01_app;
