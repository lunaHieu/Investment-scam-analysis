"""Real PostgreSQL, least privilege, HTTP and concurrency for the approved K1-K8."""
import os
import json
import secrets
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from threading import Barrier, Event
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError

from eng01.application import AnalysisService, HealthService, CoreSessionService, CoreMissing, CoreConflict
from eng01.contracts import CoreEvaluate, CoreAnswer
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from eng01.interfaces.http import create_app
from tests.db_support import request_fixture
from tests.test_core_021_snapshot import factory
from tests.test_core_020_b2_b3 import _c01_case

pytestmark = [pytest.mark.integration,
              pytest.mark.skipif(not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"), reason="Dedicated CORE021 PostgreSQL runner required")]
PATH = "/internal/v1/core/cases"


@pytest.fixture
def db():
    admin = create_engine(os.environ["ENG01_VERIFY_TEST_ADMIN_URL"], hide_parameters=True)
    runtime = create_engine(os.environ["ENG01_CORE_TEST_RUNTIME_URL"], hide_parameters=True)
    with admin.connect() as c:
        assert c.exec_driver_sql("SELECT current_database()").scalar_one().startswith("eng01_verify_test_core021_")
    yield admin, runtime
    runtime.dispose()
    admin.dispose()


def owner_case(admin, ttl=590):
    token = secrets.token_urlsafe(32)
    owner = str(uuid4())
    with admin.begin() as c:
        row = request_fixture(c, make_session=False, ttl_seconds=ttl)
        c.execute(text("INSERT INTO case_principals(principal_id,role,credential_sha256,expires_at) VALUES (:p,'OWNER',:h,clock_timestamp()+interval '1 hour')"),
                  {"p": owner, "h": sha256(token.encode()).hexdigest()})
        c.execute(text("INSERT INTO case_owners(request_id,principal_id) VALUES (:r,:p)"), {"r": row["request_id"], "p": owner})
    return row, token, owner


def service(runtime, create=None):
    return CoreSessionService(PostgresCoreSessionStore(runtime), create or factory())


def opened(admin, runtime, create=None, ttl=590):
    row, token, owner = owner_case(admin, ttl)
    payload = CoreEvaluate(expected_version=0, case_input=_c01_case())
    receipt = service(runtime, create).execute("EVALUATE", row["request_id"], token, "start", payload)
    return row, token, owner, receipt, payload


def client(runtime, create=None):
    return TestClient(create_app(health_service=HealthService(database_probe=lambda: {"ready": True}, engine_version="test"),
        analysis_service=AnalysisService(engine_version="test"),
        core_session_service=service(runtime, create)))


def headers(token, key="start"):
    return {"Authorization": "Bearer " + token, "Idempotency-Key": key}


def test_real_pg17_vector_and_runtime_cannot_bypass_owner(db):
    admin, runtime = db
    with admin.connect() as c:
        assert int(c.exec_driver_sql("SHOW server_version_num").scalar_one()) >= 170000
        assert c.exec_driver_sql("SELECT '[1,2]'::vector <-> '[1,3]'::vector").scalar_one() == 1
    with runtime.begin() as c:
        assert not any(c.exec_driver_sql("SELECT rolsuper,rolcreatedb,rolcreaterole,rolbypassrls FROM pg_roles WHERE rolname=current_user").one())
        for table in ("core_sessions", "core_commands"):
            for operation in ("SELECT", "INSERT", "UPDATE", "DELETE"):
                assert c.execute(text("SELECT has_table_privilege(current_user,:t,:p)"), {"t": table, "p": operation}).scalar_one() is False


def test_restart_new_service_preserves_question_and_exact_replay(db):
    admin, runtime = db
    row, token, owner, first, payload = opened(admin, runtime)
    qid = first.result.targets[0].pending_question_id
    answer = CoreAnswer(expected_version=first.state_version, question_id=qid, answer_value="UNKNOWN")
    second = service(runtime).execute("ANSWER", row["request_id"], token, "answer", answer)
    assert service(runtime).execute("READ", row["request_id"], token) == second
    assert service(runtime).execute("ANSWER", row["request_id"], token, "answer", answer) == second
    assert second.result.turns_used >= first.result.turns_used
    assert second.result.fact_version == first.result.fact_version


def test_http_real_postgres_create_read_answer_and_strict_dto(db):
    admin, runtime = db
    row, token, owner = owner_case(admin)
    url = f"{PATH}/{row['request_id']}/session"
    body = CoreEvaluate(expected_version=0, case_input=_c01_case()).model_dump(mode="json")
    with client(runtime) as c:
        first = c.post(url, headers=headers(token), json=body)
        assert first.status_code == 200, first.text
        first = first.json()
    with client(runtime) as c:
        assert c.get(url, headers=headers(token)).json() == first
        answer = {"expected_version": 1, "question_id": first["result"]["targets"][0]["pending_question_id"], "answer_value": "UNKNOWN"}
        second = c.post(url + "/answers", headers=headers(token, "answer"), json=answer)
        assert second.status_code == 200, second.text
        assert c.post(url + "/answers", headers=headers(token, "answer"), json=answer).json() == second.json()
        assert c.post(url, headers=headers(token, "bad"), json={**body, "risk_score": 100}).status_code == 422
        assert c.get(url).status_code == 401
        assert c.get(url, headers=headers(secrets.token_urlsafe(32))).status_code == 404


@pytest.mark.parametrize("kind", ["same", "different"])
def test_two_database_connections_share_key_or_cas(db, kind):
    admin, runtime = db
    row, token, owner = owner_case(admin)
    gate = Barrier(2)
    pids = []
    class PausedStore:
        def __init__(self, engine):
            self.base = PostgresCoreSessionStore(engine)
        def load(self, *a, **kw):
            value = self.base.load(*a, **kw)
            gate.wait(timeout=10)
            return value
        def commit(self, *a, **kw):
            return self.base.commit(*a, **kw)
    def submit(key):
        isolated_engine = create_engine(runtime.url, hide_parameters=True)
        try:
            with isolated_engine.connect() as c:
                pids.append(c.exec_driver_sql("SELECT pg_backend_pid()").scalar_one())
            return CoreSessionService(PausedStore(isolated_engine), factory()).execute("EVALUATE", row["request_id"], token, key,
                CoreEvaluate(expected_version=0, case_input=_c01_case()))
        except CoreConflict:
            return "conflict"
        finally:
            isolated_engine.dispose()
    with ThreadPoolExecutor(2) as pool:
        a, b = list(pool.map(submit, ["one", "one" if kind == "same" else "two"]))
    assert len(set(pids)) == 2
    if kind == "same":
        assert a == b
    else:
        assert sum(x == "conflict" for x in (a, b)) == 1
    with admin.connect() as c:
        assert c.execute(text("SELECT count(*) FROM core_commands WHERE request_id=:r"), {"r": row["request_id"]}).scalar_one() == 1


@pytest.mark.parametrize("what", ["owner", "request", "source", "revoked"])
def test_auth_expiry_checked_before_read_or_replay(db, what):
    admin, runtime = db
    row, token, owner, receipt, payload = opened(admin, runtime, ttl=.5 if what in ("request", "source") else 590)
    with admin.begin() as c:
        if what == "owner":
            c.execute(text("UPDATE case_principals SET expires_at=clock_timestamp()-interval '1 sec' WHERE principal_id=:p"), {"p": owner})
        elif what == "revoked":
            c.execute(text("UPDATE case_principals SET revoked=TRUE WHERE principal_id=:p"), {"p": owner})
        else:
            c.execute(text("SELECT pg_sleep(.6)"))
            if what == "source":
                c.execute(text("UPDATE analysis_sources SET content=NULL WHERE source_id=:s"), {"s": row["source_id"]})
    for action, key, body in [("READ", None, None), ("EVALUATE", "start", payload)]:
        with pytest.raises(CoreMissing):
            service(runtime).execute(action, row["request_id"], token, key, body)


def test_missing_original_source_cannot_resurrect_snapshot(db):
    admin, runtime = db
    row, token, owner, receipt, payload = opened(admin, runtime)
    with admin.begin() as c:
        c.execute(text("DELETE FROM analysis_sources WHERE source_id=:s"), {"s": row["source_id"]})
    with pytest.raises(CoreMissing):
        service(runtime).execute("READ", row["request_id"], token)


def test_actual_new_python_process_resumes_pending_question(db):
    import subprocess
    import sys
    admin, runtime = db
    row, token, owner, first, payload = opened(admin, runtime)
    script = """
import json,os
from sqlalchemy import create_engine
from eng01.application import CoreSessionService
from eng01.contracts import CoreAnswer
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from tests.test_core_021_snapshot import factory
e=create_engine(os.environ["ENG01_CORE_TEST_RUNTIME_URL"],hide_parameters=True)
s=CoreSessionService(PostgresCoreSessionStore(e),factory())
r=s.execute("READ",os.environ["CORE021_REQUEST"],os.environ["CORE021_TOKEN"])
q=r.result.targets[0].pending_question_id
a=s.execute("ANSWER",os.environ["CORE021_REQUEST"],os.environ["CORE021_TOKEN"],"process-answer",CoreAnswer(expected_version=r.state_version,question_id=q,answer_value="UNKNOWN"))
print(a.model_dump_json())
e.dispose()
"""
    result = subprocess.run([sys.executable, "-B", "-c", script], capture_output=True, text=True,
        encoding="utf8", timeout=20, env={**os.environ, "CORE021_REQUEST": row["request_id"], "CORE021_TOKEN": token})
    assert result.returncode == 0, result.stderr
    receipt = json.loads(result.stdout)
    assert receipt["state_version"] == first.state_version + 1
    assert receipt["result"]["fact_version"] == first.result.fact_version
    assert service(runtime).execute("READ", row["request_id"], token).model_dump(mode="json") == receipt


@pytest.mark.parametrize("action", ["expire", "revoke", "new_revision"])
def test_provider_runs_outside_transaction_and_stale_result_never_applied(db, action):
    from eng01.application import AgentOutput, CoreSession, RoutingConfig
    from tests.test_core_020_b2_b3 import SpyAgentPort
    admin, runtime = db
    row, token, owner, first, payload = opened(admin, runtime, ttl=.8 if action == "expire" else 590)
    entered, release = Event(), Event()
    class SlowAgent:
        def review(self, *a, **kw):
            entered.set()
            assert release.wait(10)
            return AgentOutput("NEEDS_INPUT", proposed_question_field="source")
    def slow(case_id, owner_id):
        return CoreSession(case_id, owner_id, config=RoutingConfig(ml_enabled=False), agent_port=SlowAgent())
    changed = _c01_case().model_dump(mode="json")
    changed["sources"][0]["source"]["content"] += " Xin lưu ý điều kiện đã nêu."
    update = CoreEvaluate(expected_version=first.state_version, case_input=changed)
    def work():
        try:
            return service(runtime, slow).execute("EVALUATE", row["request_id"], token, "slow", update)
        except (CoreConflict, CoreMissing) as exc:
            return type(exc).__name__
    with ThreadPoolExecutor(1) as pool:
        future = pool.submit(work)
        assert entered.wait(5)
        try:
            if action == "new_revision":
                answer = CoreAnswer(expected_version=1, question_id=first.result.targets[0].pending_question_id, answer_value="UNKNOWN")
                latest = service(runtime).execute("ANSWER", row["request_id"], token, "fast", answer)
            else:
                # This write completes while provider waits: no DB transaction lock held.
                with admin.begin() as c:
                    if action == "revoke":
                        c.execute(text("UPDATE case_principals SET revoked=TRUE WHERE principal_id=:p"), {"p": owner})
                    else:
                        c.execute(text("SELECT pg_sleep(.9)"))
        finally:
            release.set()
        assert future.result(10) == ("CoreConflict" if action == "new_revision" else "CoreMissing")
    with admin.connect() as c:
        count = c.execute(text("SELECT count(*) FROM core_commands WHERE request_id=:r"), {"r": row["request_id"]}).scalar_one()
        assert count == (2 if action == "new_revision" else 1)
    if action == "new_revision":
        assert service(runtime).execute("READ", row["request_id"], token) == latest


@pytest.mark.parametrize("table", ["core_sessions", "core_commands"])
def test_injected_write_failure_rolls_back_checkpoint_trace_and_receipt(db, table):
    from eng01.application import CoreUnavailable
    admin, runtime = db
    row, token, owner = owner_case(admin)
    name = "core021_fault_" + uuid4().hex
    with admin.begin() as c:
        c.exec_driver_sql(f"CREATE FUNCTION {name}() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Injected checkpoint failure'; END $$")
        c.exec_driver_sql(f"CREATE TRIGGER {name} AFTER INSERT ON {table} FOR EACH ROW EXECUTE FUNCTION {name}()")
    try:
        with pytest.raises(CoreUnavailable):
            service(runtime).execute("EVALUATE", row["request_id"], token, "fault",
                CoreEvaluate(expected_version=0, case_input=_c01_case()))
        with admin.connect() as c:
            for name_table in ("core_sessions", "core_commands"):
                assert c.execute(text(f"SELECT count(*) FROM {name_table} WHERE request_id=:r"), {"r": row["request_id"]}).scalar_one() == 0
    finally:
        with admin.begin() as c:
            c.exec_driver_sql(f"DROP TRIGGER {name} ON {table}")
            c.exec_driver_sql(f"DROP FUNCTION {name}()")


def test_ttl_during_sql_commit_raises_and_rolls_back_all_writes(db):
    admin, runtime = db
    row, token, owner = owner_case(admin, ttl=.5)
    name = "core021_slow_" + uuid4().hex
    with admin.begin() as c:
        c.exec_driver_sql(f"CREATE FUNCTION {name}() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN PERFORM pg_sleep(.6); RETURN NEW; END $$")
        c.exec_driver_sql(f"CREATE TRIGGER {name} AFTER INSERT ON core_commands FOR EACH ROW EXECUTE FUNCTION {name}()")
    try:
        with pytest.raises(CoreMissing):
            service(runtime).execute("EVALUATE", row["request_id"], token, "expire-in-sql",
                CoreEvaluate(expected_version=0, case_input=_c01_case()))
        with admin.connect() as c:
            assert c.execute(text("SELECT count(*) FROM core_sessions WHERE request_id=:r"), {"r": row["request_id"]}).scalar_one() == 0
    finally:
        with admin.begin() as c:
            c.exec_driver_sql(f"DROP TRIGGER {name} ON core_commands")
            c.exec_driver_sql(f"DROP FUNCTION {name}()")


def test_get_does_not_extend_ttl_and_existing_worker_purges_core_raw(db):
    from eng01.infrastructure.retention import sweep
    admin, runtime = db
    row, token, owner, receipt, payload = opened(admin, runtime, ttl=.5)
    with admin.connect() as c:
        original = c.execute(text("SELECT expires_at FROM analysis_requests WHERE request_id=:r"), {"r": row["request_id"]}).scalar_one()
    for _ in range(3):
        assert service(runtime).execute("READ", row["request_id"], token) == receipt
    with admin.connect() as c:
        assert c.execute(text("SELECT expires_at FROM analysis_requests WHERE request_id=:r"), {"r": row["request_id"]}).scalar_one() == original
        c.execute(text("SELECT pg_sleep(.6)"))
    maintenance = create_engine(runtime.url.set(username="eng01_maintenance"), hide_parameters=True)
    try:
        result = sweep(maintenance)
        assert result["core_sessions_deleted"] >= 1
    finally:
        maintenance.dispose()
    with admin.connect() as c:
        for table in ("core_sessions", "core_commands"):
            assert c.execute(text(f"SELECT count(*) FROM {table} WHERE request_id=:r"), {"r": row["request_id"]}).scalar_one() == 0
    with pytest.raises(CoreMissing):
        service(runtime).execute("EVALUATE", row["request_id"], token, "start", payload)


def test_three_questions_across_restart_and_final_answer_processed(db):
    from eng01.application import CoreSession, RoutingConfig, AgentOutput
    admin, runtime = db
    class FollowupAgent:
        def review(self, target, **kwargs):
            missing = next((f for f in ("source", "time", "recipient", "fee") if f not in kwargs["asked_fields"]), "fee")
            return AgentOutput("NEEDS_INPUT", proposed_question_field=missing)
    def adaptive(case_id, owner_id):
        return CoreSession(case_id, owner_id, config=RoutingConfig(ml_enabled=False), agent_port=FollowupAgent())
    row, token, owner, receipt, payload = opened(admin, runtime, adaptive)
    for i in range(3):
        qid = next(t.pending_question_id for t in receipt.result.targets if t.pending_question_id)
        old_fact = receipt.result.fact_version
        answer = CoreAnswer(expected_version=receipt.state_version, question_id=qid,
                            answer_value="Nguồn tin là lời kể của tôi." if i == 2 else "UNKNOWN")
        receipt = service(runtime, adaptive).execute("ANSWER", row["request_id"], token, f"answer-{i}", answer)
        assert receipt.result.turns_used <= 3
        if i == 2:
            assert receipt.result.fact_version == old_fact + 1
    assert receipt.result.turns_used == 3
    assert receipt.result.session_closed
    assert any(e.event_type == "ANSWER" for e in receipt.result.trace)
    with pytest.raises(CoreConflict):
        service(runtime, adaptive).execute("ANSWER", row["request_id"], token, "four",
            CoreAnswer(expected_version=receipt.state_version, question_id=qid, answer_value="UNKNOWN"))


def test_http_edit_new_facts_keeps_budget_and_old_question_is_rejected(db):
    admin, runtime = db
    row, token, owner, first, payload = opened(admin, runtime)
    case = _c01_case().model_dump(mode="json")
    case["sources"][0]["source"]["content"] = "Chuyên viên tư vấn A mời bạn đầu tư gói Alpha-01 và nói có thể rút vốn sau kỳ hạn."
    url = f"{PATH}/{row['request_id']}/session"
    with client(runtime) as c:
        response = c.put(url, headers=headers(token, "edit"), json={"expected_version": 1, "case_input": case})
        assert response.status_code == 200, response.text
        result = response.json()
        assert result["result"]["fact_version"] == first.result.fact_version + 1
        assert result["result"]["turns_used"] >= first.result.turns_used
        old_answer = {"expected_version": result["state_version"], "question_id": first.result.targets[0].pending_question_id, "answer_value": "UNKNOWN"}
        assert c.post(url + "/answers", headers=headers(token, "old-question"), json=old_answer).status_code == 409
        assert c.put(url, headers=headers(token, "edit"), json={"expected_version": 1, "case_input": case}).json() == result
        assert c.get(url, headers=headers(token)).json() == result


def test_two_targets_restore_keeps_evidence_and_action_ownership(db):
    from eng01.application.core_scenario_session import ScenarioSession
    from tests.test_core_020_b4_b5 import _case
    admin, runtime = db
    row, token, owner = owner_case(admin)
    case = _case([
      ("s-a", "Gói Alpha-01 yêu cầu P01. Phải nộp thêm phí ngoài số dư mới được rút vốn.", "USER_PROVIDED"),
      ("s-b", "Gói Beta-02 yêu cầu P02. Phí rút vốn được khấu trừ vào số dư, không nộp tiền ngoài.", "USER_PROVIDED"),
    ], [("m-a","s-a","Chuyên viên tư vấn A"),("m-b","s-b","Chuyên viên tư vấn B")], case_id="two-targets")
    create = factory(ScenarioSession)
    first = service(runtime, create).execute("EVALUATE", row["request_id"], token, "start",
        CoreEvaluate(expected_version=0, case_input=case))
    restored = service(runtime, create).execute("READ", row["request_id"], token)
    assert first == restored
    assert len(restored.result.targets) == 2
    assert len({t.target_id for t in restored.result.targets}) == 2
    for t in restored.result.targets:
        assert all(a.target_id == t.target_id for a in t.actions)


def test_caller_cannot_inject_owner_config_or_ml_score(db):
    admin, runtime = db
    row, token, owner = owner_case(admin)
    other_row, other_token, other_owner = owner_case(admin)
    body = CoreEvaluate(expected_version=0, case_input=_c01_case()).model_dump(mode="json")
    url = f"{PATH}/{row['request_id']}/session"
    with client(runtime) as c:
        for field, value in [("owner_id", owner), ("config", {"ml_enabled": True}), ("score", .99)]:
            assert c.post(url, headers=headers(token), json={**body, field: value}).status_code == 422
        assert c.post(url, headers=headers(other_token), json=body).status_code == 404
        first = c.post(url, headers=headers(token), json=body)
        assert first.status_code == 200
        assert c.post(url, headers=headers(other_token), json=body).status_code == 404
        assert "Bearer" not in first.text and token not in first.text


def test_0013_downgrade_upgrade_preserves_legacy_data(db):
    from alembic.config import Config
    from alembic import command
    from pathlib import Path
    admin, runtime = db
    row, token, owner, receipt, payload = opened(admin, runtime)
    migrate = create_engine(runtime.url.set(username="eng01_migrator"), hide_parameters=True)
    cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    try:
        with migrate.begin() as c:
            cfg.attributes["connection"] = c
            command.downgrade(cfg, "0012_case_assessments")
            assert c.exec_driver_sql("SELECT to_regclass('public.core_sessions')").scalar_one() is None
            assert c.execute(text("SELECT count(*) FROM analysis_requests WHERE request_id=:r"), {"r": row["request_id"]}).scalar_one() == 1
            assert c.exec_driver_sql("SELECT to_regprocedure('public.eng01_case_access(text,text,text,text,integer,text)')").scalar_one() is not None
            command.upgrade(cfg, "head")
        with runtime.connect() as c:
            assert not c.exec_driver_sql("SELECT has_table_privilege(current_user,'core_sessions','SELECT')").scalar_one()
    finally:
        migrate.dispose()


def test_opt_in_bootstrap_keeps_ml_rules_off_and_uses_versioned_context_agent(db, monkeypatch):
    from eng01.bootstrap import create_application
    admin, runtime = db
    row, token, owner = owner_case(admin)
    monkeypatch.setenv("ENG01_CORE_SESSIONS", "true")
    monkeypatch.setenv("ENG01_AGENT_VERIFICATION", "false")
    monkeypatch.setenv("ENG01_AGENT_KNOWLEDGE_PREVIEW", "false")
    url = f"{PATH}/{row['request_id']}/session"
    with TestClient(create_application()) as c:
        health = c.get("/api/v1/scam/health").json()
        assert health["database_ready"] and not health["model_ready"]
        assert len(health["configured_rule_coverage"]) == 9
        assert not any(v["enabled"] for v in health["configured_rule_coverage"])
        result = c.post(url, headers=headers(token),
            json=CoreEvaluate(expected_version=0, case_input=_c01_case()).model_dump(mode="json"))
        assert result.status_code == 200, result.text
        result = result.json()["result"]
        assert result["processing_status"] == "COMPLETED"
        assert any(e["event_type"]=="CONTEXT_REVIEW" and e["component_versions"]["agent_version"]=="core-context-kn-1" for e in result["trace"])
        assert all(t["ml_score"] is None for t in result["targets"])
        assert not any(e["ml_calls"] or e["fusion_calls"] for e in result["trace"])
        assert result["turns_used"] == 0  # complete structured context needs no invented followup
