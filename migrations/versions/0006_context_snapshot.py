"""Keep P2 context lineage and advice metadata consistent with its session."""
from alembic import op

revision='0006_context_snapshot'
down_revision='0005_release_serialization'
branch_labels=None
depends_on=None


def upgrade():
    op.execute("""ALTER TABLE p2_shadow_assessments
      ADD COLUMN advice_codes JSONB NOT NULL DEFAULT '[]'::jsonb CHECK(eng01_code_array(advice_codes)),
      ADD CONSTRAINT no_persistent_advice_prose CHECK(advice_vi IS NULL),
      ADD CONSTRAINT p2_ctx_version CHECK(length(trim(ctx_policy_version))>0)""")
    op.execute("ALTER TABLE verification_sessions ADD CONSTRAINT session_ctx_version CHECK(length(trim(ctx_policy_version))>0)")
    op.execute("ALTER TABLE question_bank ADD CONSTRAINT defined_ctx_rule CHECK(ctx_rule_code ~ '^CTX_R0[1-7]$')")
    op.execute("""CREATE OR REPLACE FUNCTION eng01_validate_p2_reference() RETURNS trigger LANGUAGE plpgsql AS $$
      DECLARE original_score DOUBLE PRECISION; original_status TEXT; session_policy TEXT;
      BEGIN
        SELECT p.calibrated_risk_score,p.decision_status,s.ctx_policy_version
          INTO original_score,original_status,session_policy
          FROM verification_sessions s JOIN p1_assessments p ON p.p1_id=s.p1_id WHERE s.session_id=NEW.session_id;
        IF original_score IS NULL OR original_status='ABSTAINED'
           OR NEW.p1_score_ref IS DISTINCT FROM original_score OR NEW.ctx_policy_version IS DISTINCT FROM session_policy
           OR NOT eng01_code_array(NEW.matched_ctx_rules) THEN
          RAISE EXCEPTION 'P2 requires the actual non-abstained P1 and pinned context policy' USING ERRCODE='23514';
        END IF;
        IF EXISTS(SELECT 1 FROM jsonb_array_elements_text(NEW.matched_ctx_rules) x WHERE x !~ '^CTX_R0[1-7]$')
           OR EXISTS(SELECT 1 FROM jsonb_array_elements_text(NEW.advice_codes) x WHERE x !~ '^[A-Z][A-Z0-9_]{0,79}$') THEN
          RAISE EXCEPTION 'P2 stores rule/advice identifiers only' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
      END $$""")


def downgrade():
    raise RuntimeError('Context snapshots require a reviewed forward migration.')
