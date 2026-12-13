"""11 PostgreSQL tables, vector/full-text support and immutable P1 updates.

Schema only: no raw user data, model outputs, question bank or KB fixtures are seeded.
Embedding dimensions/index choice await the selected encoder release.
"""

from alembic import op

revision = "0001_eng01_foundation"
down_revision = None
branch_labels = None
depends_on = None


STATEMENTS = [
    "CREATE EXTENSION IF NOT EXISTS vector",
    """CREATE TABLE analysis_requests (
        request_id TEXT PRIMARY KEY, raw_text_hash CHAR(64),
        normalized_urls JSONB NOT NULL DEFAULT '[]'::jsonb,
        caller_mode TEXT NOT NULL CHECK(caller_mode IN ('kltn_workbench','mfi01_orc01')),
        include_explanation BOOLEAN NOT NULL DEFAULT FALSE,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now(), expires_at TIMESTAMPTZ,
        CHECK(expires_at IS NULL OR expires_at > created_at))""",
    """CREATE TABLE extracted_features (
        feature_id UUID PRIMARY KEY, request_id TEXT NOT NULL REFERENCES analysis_requests ON DELETE CASCADE,
        features_json JSONB NOT NULL, extractor_version TEXT NOT NULL)""",
    """CREATE TABLE model_predictions (
        prediction_id UUID PRIMARY KEY, request_id TEXT NOT NULL REFERENCES analysis_requests ON DELETE CASCADE,
        p_stat DOUBLE PRECISION, p_enc DOUBLE PRECISION, s_rule DOUBLE PRECISION,
        p_raw DOUBLE PRECISION, p_calibrated DOUBLE PRECISION,
        model_version TEXT NOT NULL, calibration_version TEXT,
        CHECK(p_calibrated IS NULL OR p_calibrated BETWEEN 0 AND 1))""",
    """CREATE TABLE p1_assessments (
        p1_id UUID PRIMARY KEY, request_id TEXT NOT NULL UNIQUE REFERENCES analysis_requests ON DELETE CASCADE,
        decision_status TEXT NOT NULL CHECK(decision_status IN ('SAFE','WARNING','HIGH_RISK','ABSTAINED')),
        decision_reason TEXT NOT NULL, calibrated_risk_score DOUBLE PRECISION,
        dimension_scores JSONB NOT NULL DEFAULT '{}'::jsonb,
        evidence_spans JSONB NOT NULL DEFAULT '[]'::jsonb,
        feature_contributions JSONB NOT NULL DEFAULT '[]'::jsonb,
        policy_version TEXT NOT NULL, model_version TEXT, calibration_version TEXT,
        CHECK(calibrated_risk_score IS NULL OR calibrated_risk_score BETWEEN 0 AND 1),
        CHECK(decision_status='ABSTAINED' OR calibrated_risk_score IS NOT NULL),
        CHECK(calibrated_risk_score IS NULL OR (model_version IS NOT NULL AND calibration_version IS NOT NULL)),
        UNIQUE(p1_id,request_id))""",
    """CREATE TABLE verification_sessions (
        session_id UUID PRIMARY KEY, request_id TEXT NOT NULL REFERENCES analysis_requests ON DELETE CASCADE,
        p1_id UUID NOT NULL,
        session_status TEXT NOT NULL CHECK(session_status IN ('ACTIVE','COMPLETED','EARLY_STOPPED')),
        turn_count INTEGER NOT NULL DEFAULT 0 CHECK(turn_count BETWEEN 0 AND 3),
        stop_reason TEXT, ctx_policy_version TEXT NOT NULL,
        idempotency_key TEXT NOT NULL, UNIQUE(request_id,idempotency_key),
        FOREIGN KEY(p1_id,request_id) REFERENCES p1_assessments(p1_id,request_id) ON DELETE CASCADE)""",
    """CREATE TABLE verification_turns (
        turn_id UUID PRIMARY KEY, session_id UUID NOT NULL REFERENCES verification_sessions ON DELETE CASCADE,
        turn_index INTEGER NOT NULL CHECK(turn_index BETWEEN 1 AND 3),
        target_ctx_rule TEXT NOT NULL, question_code TEXT NOT NULL,
        answer_code TEXT NOT NULL CHECK(answer_code IN ('YES','NO','UNKNOWN','SKIPPED')),
        fact_observation JSONB NOT NULL,
        UNIQUE(session_id,turn_index), UNIQUE(session_id,question_code))""",
    """CREATE TABLE p2_shadow_assessments (
        p2_id UUID PRIMARY KEY, session_id UUID NOT NULL UNIQUE REFERENCES verification_sessions ON DELETE CASCADE,
        p1_score_ref DOUBLE PRECISION NOT NULL CHECK(p1_score_ref BETWEEN 0 AND 1),
        p2_shadow_score DOUBLE PRECISION NOT NULL CHECK(p2_shadow_score BETWEEN 0 AND 1),
        matched_ctx_rules JSONB NOT NULL DEFAULT '[]'::jsonb,
        ctx_policy_version TEXT NOT NULL, advice_vi TEXT,
        CHECK(p2_shadow_score >= p1_score_ref))""",
    """CREATE TABLE knowledge_base (
        kb_id TEXT PRIMARY KEY, source_id TEXT NOT NULL, title TEXT NOT NULL, content TEXT NOT NULL,
        tsv TSVECTOR GENERATED ALWAYS AS (to_tsvector('simple', coalesce(title,'') || ' ' || coalesce(content,''))) STORED,
        embedding VECTOR, kb_version TEXT NOT NULL,
        hit_count BIGINT NOT NULL DEFAULT 0 CHECK(hit_count>=0), is_active BOOLEAN NOT NULL DEFAULT FALSE)""",
    "CREATE INDEX knowledge_base_tsv_idx ON knowledge_base USING GIN(tsv)",
    """CREATE TABLE question_bank (
        q_id TEXT PRIMARY KEY, ctx_rule_code TEXT NOT NULL, trigger_pattern JSONB NOT NULL,
        question_vi TEXT NOT NULL, options JSONB NOT NULL, kb_version TEXT NOT NULL,
        is_active BOOLEAN NOT NULL DEFAULT FALSE)""",
    """CREATE TABLE kb_candidates (
        cand_id UUID PRIMARY KEY, source_request_id TEXT REFERENCES analysis_requests ON DELETE SET NULL,
        sanitized_pattern TEXT NOT NULL, proposed_payload JSONB NOT NULL,
        status TEXT NOT NULL DEFAULT 'PENDING_REVIEW' CHECK(status IN ('PENDING_REVIEW','APPROVED','REJECTED')),
        reviewed_by TEXT, CHECK(status='PENDING_REVIEW' OR reviewed_by IS NOT NULL))""",
    """CREATE TABLE audit_and_integration_logs (
        log_id UUID PRIMARY KEY, request_id TEXT REFERENCES analysis_requests ON DELETE SET NULL,
        endpoint TEXT NOT NULL, caller_id TEXT, generation_mode TEXT,
        latency_ms JSONB NOT NULL DEFAULT '{}'::jsonb, security_event TEXT,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now())""",
    """CREATE FUNCTION eng01_reject_p1_update() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN RAISE EXCEPTION 'P1 assessments are immutable; create a new analysis' USING ERRCODE='55000'; END;
    $$""",
    """CREATE TRIGGER p1_assessments_no_update BEFORE UPDATE ON p1_assessments
        FOR EACH ROW EXECUTE FUNCTION eng01_reject_p1_update()""",
    """CREATE FUNCTION eng01_validate_p2_reference() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE original_score DOUBLE PRECISION; original_status TEXT;
        BEGIN
          SELECT p.calibrated_risk_score,p.decision_status INTO original_score,original_status
            FROM verification_sessions s JOIN p1_assessments p ON p.p1_id=s.p1_id
            WHERE s.session_id=NEW.session_id;
          IF original_score IS NULL OR original_status='ABSTAINED'
             OR NEW.p1_score_ref IS DISTINCT FROM original_score THEN
            RAISE EXCEPTION 'P2 requires the actual non-abstained P1 score' USING ERRCODE='23514';
          END IF;
          RETURN NEW;
        END;
    $$""",
    """CREATE TRIGGER p2_shadow_validate_reference BEFORE INSERT OR UPDATE ON p2_shadow_assessments
        FOR EACH ROW EXECUTE FUNCTION eng01_validate_p2_reference()""",
]


def upgrade():
    for statement in STATEMENTS:
        op.execute(statement)


def downgrade():
    # Explicit opt-in migration command only; local dev stop never deletes volumes.
    for name in ["audit_and_integration_logs", "kb_candidates", "question_bank", "knowledge_base",
                 "p2_shadow_assessments", "verification_turns", "verification_sessions",
                 "p1_assessments", "model_predictions", "extracted_features", "analysis_requests"]:
        op.execute(f"DROP TABLE {name}")
    op.execute("DROP FUNCTION eng01_reject_p1_update()")
    op.execute("DROP FUNCTION eng01_validate_p2_reference()")
