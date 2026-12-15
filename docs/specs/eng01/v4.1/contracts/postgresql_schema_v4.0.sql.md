# SQL thiết kế trong gói v4.1

Tham khảo khi đối chiếu thiết kế. Repo quản lý thay đổi DB qua Alembic.

```sql
-- ENG01 v4.0 — proposed PostgreSQL 15+ migration.
-- NOT APPLIED / NOT DATABASE-TESTED in this delivery.
-- No pgvector extension is installed: choose a dimension only after an encoder decision.
-- Use a dedicated migration role, application role and trusted tenant middleware.
-- Prototype HTML does not connect to this schema.
BEGIN;
CREATE SCHEMA IF NOT EXISTS eng01;
SET search_path TO eng01, public;

CREATE TABLE analysis_requests (
  tenant_id text NOT NULL, request_id text NOT NULL,
  owner_subject_id text NOT NULL, input_revision integer NOT NULL CHECK (input_revision >= 1),
  input_hmac text NOT NULL, source_metadata jsonb NOT NULL DEFAULT '{}',
  encrypted_content_ref text, retention_consent boolean NOT NULL DEFAULT false,
  include_explanation boolean NOT NULL DEFAULT false,
  mode text NOT NULL CHECK (mode IN ('demo','production')),
  created_at timestamptz NOT NULL DEFAULT now(), expires_at timestamptz,
  PRIMARY KEY (tenant_id, request_id),
  UNIQUE (tenant_id, request_id, input_revision),
  CHECK (retention_consent OR encrypted_content_ref IS NULL)
);

CREATE TABLE model_registry (
  model_version text PRIMARY KEY, model_id text NOT NULL,
  status text NOT NULL CHECK (status IN ('NOT_RUN','CANDIDATE','VALIDATED','RELEASED','RETIRED')),
  model_sha256 text, dataset_manifest_sha256 text, split_manifest_sha256 text,
  calibrator_sha256 text, threshold_policy_sha256 text, environment_manifest jsonb,
  evaluation_artifact_ref text, approved_by text, created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (status <> 'RELEASED' OR (model_sha256 IS NOT NULL AND split_manifest_sha256 IS NOT NULL
         AND evaluation_artifact_ref IS NOT NULL AND approved_by IS NOT NULL))
);

CREATE TABLE extracted_features (
  tenant_id text NOT NULL, request_id text NOT NULL, extractor_version text NOT NULL,
  features jsonb NOT NULL, quality_flags jsonb NOT NULL DEFAULT '[]',
  PRIMARY KEY (tenant_id, request_id),
  FOREIGN KEY (tenant_id,request_id) REFERENCES analysis_requests ON DELETE CASCADE
);

CREATE TABLE model_predictions (
  tenant_id text NOT NULL, request_id text NOT NULL, model_version text NOT NULL REFERENCES model_registry,
  raw_scores jsonb NOT NULL, calibrated_probability double precision,
  calibration_version text, created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, request_id, model_version),
  FOREIGN KEY (tenant_id,request_id) REFERENCES analysis_requests ON DELETE CASCADE,
  CHECK (calibrated_probability IS NULL OR (calibrated_probability BETWEEN 0 AND 1 AND calibration_version IS NOT NULL))
);

CREATE TABLE p1_assessments (
  tenant_id text NOT NULL, request_id text NOT NULL, input_revision integer NOT NULL,
  decision_status text NOT NULL CHECK (decision_status IN ('NO_STRONG_SIGNAL','WARNING','HIGH_RISK','ABSTAINED','OUT_OF_SCOPE')),
  score_type text NOT NULL CHECK (score_type IN ('demo_heuristic','heuristic_index','calibrated_probability','unavailable')),
  heuristic_score double precision, calibrated_risk_score double precision,
  policy_version text NOT NULL, versions jsonb NOT NULL, reason_codes jsonb NOT NULL DEFAULT '[]',
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id,request_id),
  FOREIGN KEY (tenant_id,request_id,input_revision) REFERENCES analysis_requests(tenant_id,request_id,input_revision) ON DELETE CASCADE,
  CHECK (heuristic_score IS NULL OR heuristic_score BETWEEN 0 AND 1),
  CHECK (calibrated_risk_score IS NULL OR calibrated_risk_score BETWEEN 0 AND 1),
  CHECK ((score_type='calibrated_probability' AND calibrated_risk_score IS NOT NULL AND heuristic_score IS NULL)
      OR (score_type IN ('demo_heuristic','heuristic_index') AND calibrated_risk_score IS NULL)
      OR (score_type='unavailable' AND calibrated_risk_score IS NULL AND heuristic_score IS NULL))
);

CREATE FUNCTION reject_p1_update() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'P1 is immutable: create a new request for a changed input revision';
END $$;
CREATE TRIGGER p1_immutable BEFORE UPDATE ON p1_assessments
FOR EACH ROW EXECUTE FUNCTION reject_p1_update();

CREATE TABLE evidence_spans (
  tenant_id text NOT NULL, request_id text NOT NULL, span_id text NOT NULL,
  source_field text NOT NULL, source_content_hmac text NOT NULL,
  start_idx integer NOT NULL CHECK(start_idx>=0), end_idx integer NOT NULL,
  coordinate_system text NOT NULL DEFAULT 'unicode_codepoint' CHECK(coordinate_system='unicode_codepoint'),
  rule_id text NOT NULL, polarity text NOT NULL, dedup_key text NOT NULL,
  redacted_excerpt text, provenance jsonb NOT NULL,
  PRIMARY KEY (tenant_id,request_id,span_id), CHECK(end_idx>=start_idx),
  FOREIGN KEY (tenant_id,request_id) REFERENCES p1_assessments ON DELETE CASCADE
);

CREATE TABLE verification_sessions (
  tenant_id text NOT NULL, session_id text NOT NULL, request_id text NOT NULL,
  input_revision integer NOT NULL, session_revision integer NOT NULL DEFAULT 1 CHECK(session_revision>=1),
  status text NOT NULL CHECK(status IN ('ACTIVE','COMPLETED','EARLY_STOPPED','CANCELLED','EXPIRED','INVALIDATED')),
  question_count integer NOT NULL DEFAULT 0 CHECK(question_count BETWEEN 0 AND 3),
  question_version text NOT NULL, policy_version text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(), expires_at timestamptz NOT NULL,
  PRIMARY KEY(tenant_id,session_id),
  FOREIGN KEY (tenant_id,request_id,input_revision) REFERENCES analysis_requests(tenant_id,request_id,input_revision) ON DELETE CASCADE
);

CREATE TABLE verification_turns (
  tenant_id text NOT NULL, session_id text NOT NULL, question_code text NOT NULL,
  answer_code text NOT NULL CHECK(answer_code IN ('YES','NO','UNKNOWN')),
  event_key text NOT NULL, fact_status text NOT NULL DEFAULT 'USER_REPORTED_UNVERIFIED',
  revision integer NOT NULL CHECK(revision>=1), answered_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY(tenant_id,session_id,question_code),
  FOREIGN KEY(tenant_id,session_id) REFERENCES verification_sessions ON DELETE CASCADE
);

CREATE TABLE p2_shadow_assessments (
  tenant_id text NOT NULL, session_id text NOT NULL, revision integer NOT NULL,
  context_index double precision CHECK(context_index BETWEEN 0 AND 1),
  score_type text NOT NULL DEFAULT 'heuristic_context_index' CHECK(score_type='heuristic_context_index'),
  active_facts jsonb NOT NULL, deduplicated_event_keys jsonb NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(tenant_id,session_id,revision),
  FOREIGN KEY(tenant_id,session_id) REFERENCES verification_sessions ON DELETE CASCADE
);

CREATE TABLE knowledge_sources (
  source_id text PRIMARY KEY, title text NOT NULL, publisher text NOT NULL, canonical_url text NOT NULL,
  jurisdiction text NOT NULL, source_kind text NOT NULL,
  retrieved_at timestamptz, reviewed_at timestamptz, expires_at timestamptz,
  review_status text NOT NULL CHECK(review_status IN ('UNVERIFIED','REFERENCE_ONLY','REVIEWED','EXPIRED','REVOKED')),
  content_sha256 text, applicability text NOT NULL
);

CREATE TABLE knowledge_releases (
  kb_version text PRIMARY KEY, status text NOT NULL CHECK(status IN ('DRAFT','PUBLISHED','REVOKED')),
  manifest jsonb NOT NULL, approved_by text, published_at timestamptz,
  CHECK(status <> 'PUBLISHED' OR (approved_by IS NOT NULL AND published_at IS NOT NULL))
);

CREATE TABLE knowledge_revisions (
  kb_id text NOT NULL, revision integer NOT NULL CHECK(revision>=1), source_id text NOT NULL REFERENCES knowledge_sources,
  kb_version text REFERENCES knowledge_releases, title text NOT NULL, sanitized_content text NOT NULL,
  status text NOT NULL CHECK(status IN ('DRAFT','PENDING_REVIEW','APPROVED','PUBLISHED','REJECTED','REVOKED')),
  created_by text NOT NULL, reviewed_by text, reviewed_at timestamptz,
  tsv tsvector GENERATED ALWAYS AS (to_tsvector('simple',coalesce(title,'') || ' ' || coalesce(sanitized_content,''))) STORED,
  PRIMARY KEY(kb_id,revision),
  CHECK(status NOT IN ('APPROVED','PUBLISHED') OR (reviewed_by IS NOT NULL AND reviewed_by<>created_by AND reviewed_at IS NOT NULL))
);
CREATE INDEX knowledge_tsv_gin ON knowledge_revisions USING gin(tsv);
-- Runtime query must additionally check source/release/item status and expiry on every read.
-- A matching tsvector is retrieval relevance, not truth or a license check.

CREATE TABLE question_revisions (
  question_code text NOT NULL, revision integer NOT NULL, kb_version text REFERENCES knowledge_releases,
  question_vi text NOT NULL, dedup_key text NOT NULL, choices jsonb NOT NULL,
  status text NOT NULL CHECK(status IN ('DRAFT','APPROVED','PUBLISHED','REVOKED')),
  PRIMARY KEY(question_code,revision)
);

CREATE TABLE kb_candidates (
  candidate_id text PRIMARY KEY, source_id text REFERENCES knowledge_sources,
  sanitized_pattern text NOT NULL, proposed_payload jsonb NOT NULL,
  status text NOT NULL CHECK(status IN ('DRAFT','PENDING_REVIEW','APPROVED','REJECTED','REVOKED')),
  revision integer NOT NULL DEFAULT 1, created_by text NOT NULL, reviewed_by text,
  review_reason text, created_at timestamptz NOT NULL DEFAULT now(), reviewed_at timestamptz,
  CHECK(status<>'APPROVED' OR (reviewed_by IS NOT NULL AND reviewed_by<>created_by AND review_reason IS NOT NULL))
);

CREATE TABLE llm_call_ledger (
  tenant_id text NOT NULL, request_id text NOT NULL,
  state text NOT NULL CHECK(state IN ('RESERVED','SENT','COMPLETED','FAILED','TIMEOUT')),
  prompt_version text NOT NULL, provider_request_id text, created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY(tenant_id,request_id),
  FOREIGN KEY(tenant_id,request_id) REFERENCES analysis_requests ON DELETE CASCADE
);
-- Reserve with INSERT ... ON CONFLICT DO NOTHING; send only if insertion succeeded.
-- Timeout consumes the one-call budget. Do not create another session to bypass it.

CREATE TABLE idempotency_records (
  tenant_id text NOT NULL, route text NOT NULL, idempotency_key text NOT NULL,
  canonical_payload_hmac text NOT NULL, request_id text, response_ref text,
  created_at timestamptz NOT NULL DEFAULT now(), expires_at timestamptz NOT NULL,
  PRIMARY KEY(tenant_id,route,idempotency_key)
);

CREATE TABLE audit_events (
  audit_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, tenant_id text NOT NULL,
  actor_subject_id text NOT NULL, event_code text NOT NULL, object_ref_hmac text,
  event_metadata jsonb NOT NULL DEFAULT '{}', created_at timestamptz NOT NULL DEFAULT now()
);
-- Audit metadata may not contain raw input, answers, OTP, credentials or full signed URLs.

-- Tenant RLS is only a second layer. The server must enforce object ownership and role scopes.
-- The application role must not own these tables, have BYPASSRLS, or set arbitrary tenant context.
DO $$
DECLARE table_name text;
BEGIN
  FOREACH table_name IN ARRAY ARRAY['analysis_requests','extracted_features','model_predictions','p1_assessments',
    'evidence_spans','verification_sessions','verification_turns','p2_shadow_assessments','llm_call_ledger','idempotency_records','audit_events']
  LOOP
    EXECUTE format('ALTER TABLE eng01.%I ENABLE ROW LEVEL SECURITY', table_name);
    EXECUTE format('ALTER TABLE eng01.%I FORCE ROW LEVEL SECURITY', table_name);
    EXECUTE format('CREATE POLICY tenant_scope ON eng01.%I USING (tenant_id = current_setting(''eng01.tenant_id'',true)) WITH CHECK (tenant_id = current_setting(''eng01.tenant_id'',true))', table_name);
  END LOOP;
END $$;
COMMIT;

-- Required before production: DB integration tests, least-privilege GRANTs, reviewer/publisher
-- role separation, tenant/object authorization, source revocation, backups/retention and deletion,
-- atomic verification count/revision updates, one-call races and privacy scrub verification.
```
