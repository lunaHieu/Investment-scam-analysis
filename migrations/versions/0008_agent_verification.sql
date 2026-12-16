CREATE TABLE agent_verification_cases (
    request_id TEXT PRIMARY KEY REFERENCES analysis_requests ON DELETE CASCADE,
    token_sha256 CHAR(64) NOT NULL UNIQUE CHECK (token_sha256 ~ '^[a-f0-9]{64}$'),
    input_revision INTEGER NOT NULL CHECK (input_revision > 0),
    investment_id UUID NOT NULL,
    event_id UUID NOT NULL,
    period_id UUID NOT NULL,
    observations JSONB NOT NULL CHECK (jsonb_typeof(observations) = 'array'),
    revoked BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE agent_verification_sessions (
    session_id UUID PRIMARY KEY,
    request_id TEXT NOT NULL REFERENCES agent_verification_cases ON DELETE CASCADE,
    p1_id UUID NOT NULL,
    input_revision INTEGER NOT NULL CHECK (input_revision > 0),
    policy_version TEXT NOT NULL CHECK (policy_version = 'ctx-index-pilot-1'),
    plan JSONB NOT NULL CHECK (jsonb_typeof(plan) = 'object'),
    UNIQUE(request_id, input_revision),
    FOREIGN KEY (p1_id, request_id) REFERENCES p1_assessments(p1_id, request_id) ON DELETE CASCADE
);

CREATE TABLE agent_verification_events (
    session_id UUID NOT NULL REFERENCES agent_verification_sessions ON DELETE CASCADE,
    revision INTEGER NOT NULL CHECK (revision > 0),
    action TEXT NOT NULL CHECK (action IN ('START','ANSWER','EDIT','STOP','CANCEL')),
    key_sha256 CHAR(64) NOT NULL CHECK (key_sha256 ~ '^[a-f0-9]{64}$'),
    payload_sha256 CHAR(64) NOT NULL CHECK (payload_sha256 ~ '^[a-f0-9]{64}$'),
    reply JSONB,
    receipt JSONB NOT NULL CHECK (jsonb_typeof(receipt) = 'object'),
    duration_us BIGINT NOT NULL CHECK (duration_us >= 0),
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY(session_id, revision),
    UNIQUE(session_id, key_sha256),
    CHECK ((action = 'START') = (revision = 1)),
    CHECK ((action IN ('ANSWER','EDIT')) = (reply IS NOT NULL))
);

CREATE TABLE agent_context_snapshots (
    session_id UUID NOT NULL,
    revision INTEGER NOT NULL,
    context_index NUMERIC(3,2) NOT NULL CHECK (context_index BETWEEN 0 AND 1),
    PRIMARY KEY(session_id, revision),
    FOREIGN KEY (session_id, revision) REFERENCES agent_verification_events ON DELETE CASCADE
);

CREATE FUNCTION eng01_validate_context_index() RETURNS trigger
LANGUAGE plpgsql SET search_path TO pg_catalog, public, pg_temp AS $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM public.agent_verification_sessions s
        JOIN public.p1_assessments p ON p.p1_id = s.p1_id AND p.request_id = s.request_id
        JOIN public.agent_verification_events e ON e.session_id = s.session_id
        WHERE s.session_id = NEW.session_id AND e.revision = NEW.revision
          AND p.decision_status <> 'ABSTAINED' AND p.calibrated_risk_score IS NOT NULL
          AND (e.receipt->>'context_index')::numeric = NEW.context_index
    ) THEN
        RAISE EXCEPTION 'Invalid context snapshot' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER agent_context_validate BEFORE INSERT ON agent_context_snapshots
FOR EACH ROW EXECUTE FUNCTION eng01_validate_context_index();

GRANT SELECT ON agent_verification_cases TO eng01_app;
GRANT SELECT, INSERT ON agent_verification_sessions, agent_verification_events,
    agent_context_snapshots TO eng01_app;


CREATE FUNCTION eng01_lock_verification_case() RETURNS trigger
LANGUAGE plpgsql SET search_path TO pg_catalog, public, pg_temp AS $$
BEGIN
    PERFORM pg_advisory_xact_lock(hashtextextended('agent:' || OLD.request_id, 0));
    IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
    IF NEW.request_id <> OLD.request_id OR NEW.input_revision < OLD.input_revision
       OR (NEW.input_revision = OLD.input_revision AND
           (NEW.investment_id, NEW.event_id, NEW.period_id, NEW.observations) IS DISTINCT FROM
           (OLD.investment_id, OLD.event_id, OLD.period_id, OLD.observations)) THEN
        RAISE EXCEPTION 'Changed verification input requires a new revision' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER agent_case_change BEFORE UPDATE ON agent_verification_cases
FOR EACH ROW EXECUTE FUNCTION eng01_lock_verification_case();
