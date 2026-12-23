"""PostgreSQL ledger for the independent context index."""
from contextlib import contextmanager
from functools import cached_property
import json

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from eng01.application import VerifyMissing, VerifyUnavailable

CASE = """
SELECT c.*, s.session_id, s.plan, p.p1_id, p.decision_status, p.decision_reason,
       p.calibrated_risk_score AS score
FROM agent_verification_cases c
JOIN analysis_requests r USING (request_id)
JOIN p1_assessments p USING (request_id)
LEFT JOIN agent_verification_sessions s
  ON s.request_id = c.request_id AND s.input_revision = c.input_revision AND s.p1_id = p.p1_id
WHERE c.request_id = :request_id AND c.request_id = eng01_live_verify_request(:token)
  AND NOT c.revoked AND r.expires_at > clock_timestamp() AND r.caller_mode = 'kltn_workbench'
"""


class PilotVerificationStore:
    def for_batch(self,claim):
        from .batch_assessment_store import BatchAssessmentStore
        return BatchAssessmentStore(self,claim)
    def __init__(self, engine):
        self.make_engine = engine

    @cached_property
    def engine(self):
        try:
            return self.make_engine()
        except ValueError as exc:
            raise VerifyUnavailable() from exc

    @contextmanager
    def transaction(self, identifier, token, *, by_request):
        try:
            with self.engine.begin() as connection:
                connection.exec_driver_sql("SET LOCAL statement_timeout = '5s'")
                connection.exec_driver_sql("SET LOCAL search_path = pg_catalog, public")
                if by_request:
                    request_id = identifier
                else:
                    request_id = connection.execute(text("""
                        SELECT s.request_id FROM agent_verification_sessions s
                        JOIN agent_verification_cases c USING (request_id)
                        WHERE s.session_id = :id AND c.request_id = eng01_live_verify_request(:token)
                        AND NOT c.revoked AND s.input_revision = c.input_revision
                    """), {"id": identifier, "token": token}).scalar_one_or_none()
                if request_id is None:
                    raise VerifyMissing()
                params = {"request_id": request_id, "token": token}
                # Authenticate before waiting on a lock. Validate again after acquiring it.
                if connection.execute(text(CASE), params).first() is None:
                    raise VerifyMissing()
                connection.execute(text("SELECT pg_advisory_xact_lock(hashtextextended('agent:' || :id, 0))"),
                                   {"id": request_id})
                case = connection.execute(text(CASE), params).mappings().one_or_none()
                if case is None or (not by_request and case["session_id"] != identifier):
                    raise VerifyMissing()
                observations = case["plan"]["observations"] if case["plan"] else case["observations"]
                sources = {o["source_id"] for o in observations}
                live_sources = set(connection.execute(text("""
                    SELECT source_id FROM analysis_sources WHERE request_id = :request_id
                    AND expires_at > clock_timestamp() AND purged_at IS NULL
                """), params).scalars())
                if not sources <= live_sources:
                    raise VerifyMissing()
                yield _Ledger(connection, request_id), case
        except SQLAlchemyError as exc:
            raise VerifyUnavailable() from exc

    def case_access(self, *, credential, action, request_id, label, expected, child):
        try:
            with self.engine.begin() as c:
                c.exec_driver_sql("SET LOCAL statement_timeout = '5s'")
                return c.execute(text("""
                    SELECT public.eng01_case_access(:credential, :action, :request_id, :label, :expected, :child)
                """), dict(credential=credential, action=action, request_id=request_id,
                           label=label, expected=expected, child=child)).scalar_one()
        except SQLAlchemyError as exc:
            raise VerifyUnavailable() from exc

    def feedback(self, *, credential, action, request_id, feedback_id, key, payload):
        try:
            with self.engine.begin() as c:
                c.exec_driver_sql("SET LOCAL statement_timeout = '5s'")
                return c.execute(text("""
                    SELECT public.eng01_feedback(:credential,:action,:request_id,:feedback_id,:key,
                                                  CAST(:payload AS jsonb))
                """), dict(credential=credential, action=action, request_id=request_id,
                           feedback_id=feedback_id, key=key, payload=json.dumps(payload))).scalar_one()
        except SQLAlchemyError as exc:
            raise VerifyUnavailable() from exc

    def history(self, credential, request_id, cursor, feedback_cursor):
        try:
            with self.engine.begin() as c:
                c.exec_driver_sql("SET LOCAL statement_timeout = '5s'")
                return c.execute(text("""
                    SELECT public.eng01_case_history(:credential,:request_id,:cursor,:feedback_cursor)
                """), dict(credential=credential, request_id=request_id, cursor=cursor,
                           feedback_cursor=feedback_cursor)).scalar_one()
        except SQLAlchemyError as exc:
            raise VerifyUnavailable() from exc

    def assessment(self, **values):
        epoch=values.pop("pilot_epoch",None)
        for name in ("input", "output", "sources"):
            values[name] = json.dumps(values[name])
        try:
            with self.engine.begin() as c:
                c.exec_driver_sql("SET LOCAL statement_timeout = '5s'")
                if epoch is not None:c.execute(text("SELECT set_config('eng01.pilot_epoch',:e,true)"),{'e':str(epoch)})
                row=c.execute(text("""
                    SELECT public.eng01_assessment(:credential,:operation,:requested,:key_hash,:payload_hash,
                        :parent,:expected,:proposed,CAST(:input AS jsonb),CAST(:output AS jsonb),CAST(:sources AS jsonb))
                """), values).scalar_one()
                if values['operation']=='LOOKUP' and row.get('missing') and c.exec_driver_sql("SELECT to_regprocedure('public.eng01_pilot_admit()')").scalar_one() is not None:
                    row['pilot_epoch']=c.exec_driver_sql('SELECT eng01_pilot_admit()').scalar_one()
                return row
        except SQLAlchemyError as exc:
            raise VerifyUnavailable() from exc

    def metrics(self):
        """Compute metrics for retained sessions inside a single database snapshot."""
        with self.engine.connect() as connection:
            rows = connection.execute(text("""
                SELECT count(*) AS sessions, count(*) FILTER (WHERE offered = 3) AS at_limit,
                       coalesce(sum(offered),0) AS asked,
                       coalesce(sum(offered - distinct_questions),0) AS duplicates
                FROM (
                    SELECT session_id, count(*) AS offered, count(DISTINCT question->>'code') AS distinct_questions
                    FROM agent_verification_events,
                         LATERAL jsonb_array_elements(receipt->'questions') AS question
                    WHERE action = 'START'
                    GROUP BY session_id
                ) grouped
            """)).mappings().one()
        return {"sessions": rows["sessions"], "questions_asked": int(rows["asked"]),
                "duplicate_question_rate": float(rows["duplicates"] / rows["asked"]) if rows["asked"] else None,
                "limit_rate": rows["at_limit"] / rows["sessions"] if rows["sessions"] else None,
                "actual_llm_sends": 0}



class _Ledger:
    def __init__(self, connection, request_id):
        self.connection = connection
        self.request_id = request_id

    def events(self, sid):
        return self.connection.execute(text("""
            SELECT action,key_sha256,payload_sha256,reply,receipt
            FROM agent_verification_events WHERE session_id = :sid ORDER BY revision
        """), {"sid": sid}).mappings().all()

    def start(self, sid, case, plan):
        self.connection.execute(text("""
            INSERT INTO agent_verification_sessions
              (session_id, request_id, p1_id, input_revision, policy_version, plan)
            VALUES (:sid, :request_id, :p1, :revision, :version, CAST(:plan AS jsonb))
        """), {"sid": sid, "request_id": self.request_id, "p1": case["p1_id"],
               "revision": case["input_revision"], "version": plan["version"], "plan": json.dumps(plan)})

    def append(self, sid, receipt, action, key, payload_hash, reply, duration_us):
        result = self.connection.execute(text("""
            INSERT INTO agent_verification_events
              (session_id, revision, action, key_sha256, payload_sha256, reply, receipt, duration_us)
            SELECT :sid, :revision, :action, :key, :payload, CAST(:reply AS jsonb), CAST(:receipt AS jsonb), :duration
            FROM analysis_requests WHERE request_id = :request_id AND expires_at > clock_timestamp()
        """), {"sid": sid, "revision": receipt.revision, "action": action, "key": key,
               "payload": payload_hash, "reply": json.dumps(reply) if reply else None,
               "receipt": receipt.model_dump_json(), "duration": duration_us, "request_id": self.request_id})
        if result.rowcount != 1:
            raise VerifyMissing()
        if receipt.context_index is not None:
            self.connection.execute(text("""
                INSERT INTO agent_context_snapshots VALUES (:sid, :revision, :value)
            """), {"sid": sid, "revision": receipt.revision, "value": receipt.context_index})
