-- @statement
DO $$ BEGIN IF EXISTS(SELECT 1 FROM verification_sessions) THEN
 RAISE EXCEPTION 'Question snapshot backfill requires verified session offers'; END IF; END $$;
ALTER TABLE verification_sessions ADD COLUMN question_snapshot JSONB NOT NULL
 CHECK(eng01_code_array(question_snapshot) AND jsonb_array_length(question_snapshot) BETWEEN 1 AND 3);

-- @statement

CREATE OR REPLACE FUNCTION eng01_guard_session() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='INSERT' THEN
   IF NEW.turn_count<>0 OR NEW.revision<>1 OR NEW.session_status<>'ACTIVE'
     OR NOT EXISTS(SELECT 1 FROM knowledge_releases WHERE kb_version=NEW.kb_version AND status='PUBLISHED')
     OR NOT EXISTS(SELECT 1 FROM analysis_requests WHERE request_id=NEW.request_id AND expires_at>clock_timestamp())
     OR (SELECT count(DISTINCT fact_id) FROM question_bank WHERE kb_version=NEW.kb_version AND q_id IN (SELECT jsonb_array_elements_text(NEW.question_snapshot)))<>jsonb_array_length(NEW.question_snapshot) THEN
     RAISE EXCEPTION 'Session requires a live request and a published question release' USING ERRCODE='23514';
   END IF;
 ELSE
   IF (NEW.request_id,NEW.p1_id,NEW.kb_version,NEW.payload_sha256,NEW.idempotency_key,NEW.question_snapshot)
      IS DISTINCT FROM (OLD.request_id,OLD.p1_id,OLD.kb_version,OLD.payload_sha256,OLD.idempotency_key,OLD.question_snapshot)
      OR (OLD.session_status<>'ACTIVE' AND NEW.session_status<>OLD.session_status)
      OR (pg_trigger_depth()<2 AND (NEW.turn_count,NEW.revision) IS DISTINCT FROM (OLD.turn_count,OLD.revision)) THEN
     RAISE EXCEPTION 'Session identity/counters/state are controlled transactionally' USING ERRCODE='23514';
   END IF;
 END IF;
 RETURN NEW;
END $$;

-- @statement

CREATE OR REPLACE FUNCTION eng01_record_turn() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
DECLARE session public.verification_sessions%ROWTYPE;
BEGIN
 SELECT * INTO session FROM public.verification_sessions WHERE session_id=NEW.session_id FOR UPDATE;
 IF NOT FOUND OR session.session_status<>'ACTIVE' OR session.turn_count>=3 OR NEW.expected_revision<>session.revision
   OR NOT session.question_snapshot ? NEW.question_code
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

-- @statement
GRANT INSERT(question_snapshot) ON verification_sessions TO eng01_app;
