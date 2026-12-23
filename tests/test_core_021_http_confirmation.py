"""Fresh HTTP + PostgreSQL confirmation after independent review; fixed fixture expectations."""
import json
import os
from pathlib import Path
from threading import Barrier, Event
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from eng01.application import AnalysisService, HealthService, CoreSessionService, CoreSession, RoutingConfig, AgentOutput
from eng01.contracts import CoreEvaluate
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from eng01.interfaces.http import create_app
from tests.test_core_021_snapshot import factory
from tests.test_core_021_postgres import db, opened, owner_case, client, headers, PATH
from tests.test_core_020_b2_b3 import _c01_case

pytestmark = [pytest.mark.integration,
    pytest.mark.skipif(not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"), reason="Dedicated CORE021 database required")]
LOCK = json.loads((Path(__file__).parent / "fixtures/core_session_v1/http_confirmation.json").read_text(encoding="utf8"))


def app_for(service):
    return create_app(health_service=HealthService(database_probe=lambda: {"ready": True}, engine_version="test"),
                      analysis_service=AnalysisService(engine_version="test"), core_session_service=service)


@pytest.mark.parametrize("operation,same_key", [("answer", True), ("answer", False), ("edit", False)])
def test_http_two_workers_mutating_existing_revision(db, operation, same_key):
    admin, runtime = db
    row, token, owner, first, payload = opened(admin, runtime)
    barrier = Barrier(2)
    backend_pids = []
    url = f"{PATH}/{row['request_id']}/session"
    def worker(number):
        engine = create_engine(runtime.url, hide_parameters=True)
        base = PostgresCoreSessionStore(engine)
        class WaitOnLoadedState:
            def load(self, *a, **kw):
                value = base.load(*a, **kw)
                barrier.wait(10)
                return value
            def commit(self, *a, **kw):
                return base.commit(*a, **kw)
        try:
            with engine.connect() as c:
                backend_pids.append(c.exec_driver_sql("SELECT pg_backend_pid()").scalar_one())
            with TestClient(app_for(CoreSessionService(WaitOnLoadedState(), factory()))) as c:
                key = "same" if same_key else f"worker-{number}"
                if operation == "answer":
                    return c.post(url + "/answers", headers=headers(token, key), json={
                        "expected_version": first.state_version,
                        "question_id": first.result.targets[0].pending_question_id, "answer_value": "UNKNOWN"})
                case = _c01_case().model_dump(mode="json")
                case["sources"][0]["source"]["content"] += f" Thông báo cập nhật {number}."
                return c.put(url, headers=headers(token, key), json={"expected_version": 1, "case_input": case})
        finally:
            engine.dispose()
    with ThreadPoolExecutor(2) as pool:
        a, b = list(pool.map(worker, (1, 2)))
    assert len(set(backend_pids)) == 2
    if same_key:
        assert a.status_code == b.status_code == 200, (a.text, b.text)
        assert a.json() == b.json()
    else:
        assert sorted([a.status_code, b.status_code]) == [200, 409], (a.text, b.text)
    with admin.connect() as c:
        assert c.execute(text("SELECT count(*) FROM core_commands WHERE request_id=:r"), {"r": row["request_id"]}).scalar_one() == 2
    with client(runtime) as c:
        latest = c.get(url, headers=headers(token))
        assert latest.json()["state_version"] == 2


@pytest.mark.parametrize("action", ["new_revision", "revoke", "expire"])
def test_http_delayed_provider_cannot_commit_against_newer_or_expired_state(db, action):
    admin, runtime = db
    row, token, owner, first, payload = opened(admin, runtime, ttl=.8 if action == "expire" else 590)
    entered, release = Event(), Event()
    class WaitAgent:
        def review(self, target, **kwargs):
            entered.set()
            assert release.wait(10)
            return AgentOutput("NEEDS_INPUT", proposed_question_field="source")
    def slow_factory(case_id, owner_id):
        return CoreSession(case_id, owner_id, config=RoutingConfig(ml_enabled=False), agent_port=WaitAgent())
    url = f"{PATH}/{row['request_id']}/session"
    case = _c01_case().model_dump(mode="json")
    case["sources"][0]["source"]["content"] += " Có thêm thông tin trong lần gửi này."
    def slow_http():
        with client(runtime, slow_factory) as c:
            return c.put(url, headers=headers(token, "delayed"), json={"expected_version": 1, "case_input": case})
    with ThreadPoolExecutor(1) as pool:
        future = pool.submit(slow_http)
        assert entered.wait(5)
        try:
            if action == "new_revision":
                with client(runtime) as c:
                    latest = c.post(url + "/answers", headers=headers(token, "fast"), json={
                        "expected_version": 1, "question_id": first.result.targets[0].pending_question_id, "answer_value": "UNKNOWN"})
                    assert latest.status_code == 200
            else:
                with admin.begin() as c:
                    if action == "revoke":
                        c.execute(text("UPDATE case_principals SET revoked=TRUE WHERE principal_id=:p"), {"p": owner})
                    else:
                        c.execute(text("SELECT pg_sleep(.9)"))
        finally:
            release.set()
        response = future.result(10)
        assert response.status_code == (409 if action == "new_revision" else 404), response.text
    with client(runtime) as c:
        current = c.get(url, headers=headers(token))
        if action == "new_revision":
            assert current.json() == latest.json()
        else:
            assert current.status_code == 404


def test_shared_clause_speaker_and_recipient_keep_source_evidence_separate_through_http(db):
    from eng01.application.core_scenario_session import ScenarioSession
    from tests.test_core_020_b4_b5 import _case
    admin, runtime = db
    row, token, owner = owner_case(admin)
    sources = [(sid, value, "USER_PROVIDED") for sid, value in LOCK["sources"]]
    case = _case(sources, [(f"m-{sid}",sid,LOCK["speaker"]) for sid, _ in LOCK["sources"]], case_id="shared-parties")
    url = f"{PATH}/{row['request_id']}/session"
    create = factory(ScenarioSession)
    with client(runtime, create) as c:
        start = c.post(url, headers=headers(token), json=CoreEvaluate(expected_version=0, case_input=case).model_dump(mode="json"))
        assert start.status_code == 200, start.text
        first = start.json()
    def assert_bindings():
        with admin.connect() as c:
            snapshot = c.execute(text("SELECT snapshot FROM core_sessions WHERE request_id=:r"), {"r": row["request_id"]}).scalar_one()
        state = snapshot["state"]
        assert len(state["evaluation"]["targets"]) == 2
        assert len(state["last_result"]["targets"]) == 2
        source_map = {s["source"]["source_id"]: s["source"]["content"] for s in state["last_case_input"]["sources"]}
        refs = {e["evidence_id"]: e for t in state["evaluation"]["targets"] for e in t["evidence"]}
        for target in state["evaluation"]["targets"]:
            allowed = {"a0","a1"} if "alpha" in target["target_id"].casefold() else {"b0","b1"}
            assert target["evidence"]
            assert {e["source_id"] for e in target["evidence"]} <= allowed
            for e in target["evidence"]:
                assert 0 <= e["start"] < e["end"] <= len(source_map[e["source_id"]])
        actions = [a for t in state["last_result"]["targets"] for a in t["actions"]]
        assert actions, "The fixture must exercise nonempty protection actions"
        for action in actions:
            allowed = {"a0","a1"} if "alpha" in action["target_id"].casefold() else {"b0","b1"}
            assert all(refs[eid]["source_id"] in allowed for eid in action["evidence_ids"])
        return state
    before = assert_bindings()
    with client(runtime, create) as c:
        assert c.get(url, headers=headers(token)).json() == first
        pending = next(t["pending_question_id"] for t in first["result"]["targets"] if t["pending_question_id"])
        result = c.post(url + "/answers", headers=headers(token, "answer"), json={
            "expected_version": 1, "question_id": pending, "answer_value": "UNKNOWN"})
        assert result.status_code == 200, result.text
    after = assert_bindings()
    assert after["evaluation"] == before["evaluation"]


def test_http_replay_rechecks_owner_and_expiry(db):
    admin, runtime = db
    row, token, owner = owner_case(admin, ttl=.6)
    other, wrong_token, wrong_owner = owner_case(admin)
    url = f"{PATH}/{row['request_id']}/session"
    body = CoreEvaluate(expected_version=0, case_input=_c01_case()).model_dump(mode="json")
    with client(runtime) as c:
        first = c.post(url, headers=headers(token), json=body)
        assert first.status_code == 200
        for method, suffix, values in [("GET", "", {}), ("POST", "", {"json": body})]:
            assert c.request(method, url + suffix, headers=headers(wrong_token), **values).status_code == 404
        with admin.connect() as conn:
            conn.execute(text("SELECT pg_sleep(.7)"))
        assert c.get(url, headers=headers(token)).status_code == 404
        assert c.post(url, headers=headers(token), json=body).status_code == 404
