"""Verification HTTP and PostgreSQL tests. Requires a dedicated migrated test database."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
import secrets
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError

from eng01.bootstrap import create_application
from eng01.infrastructure.postgres import make_verification_store
from eng01.infrastructure.config import Settings
from tests.db_support import request_fixture

ROUTE = "/api/v1/scam/verify"
db_test = pytest.mark.skipif(not os.getenv("ENG01_VERIFY_TEST_ADMIN_URL"), reason="Dedicated database required")


def headers(token, key="start"):
    return {"Authorization": "Bearer " + token, "Idempotency-Key": key}


def test_default_absent(monkeypatch):
    monkeypatch.setenv("ENG01_AGENT_VERIFICATION", "false")
    app = create_application()
    assert ROUTE + "/start" not in app.openapi()["paths"]
    assert "/api/v1/scam/cases/{request_id}" not in app.openapi()["paths"]
    assert "/api/v1/ops/case-access" not in app.openapi()["paths"]
    assert TestClient(app).post(ROUTE + "/start", json={"request_id": "test"}).status_code == 404
    assert Settings.model_fields["agent_verification"].default is False


@pytest.fixture
def backend(monkeypatch):
    monkeypatch.setenv("ENG01_AGENT_VERIFICATION", "true")
    admin = create_engine(os.environ["ENG01_VERIFY_TEST_ADMIN_URL"])
    with admin.connect() as c:
        assert c.exec_driver_sql("select current_database()").scalar_one().startswith("eng01_verify_test_")
    app = create_application()
    yield admin, TestClient(app)
    admin.dispose()


def provision(admin, client, n=1, *, score=.6, status="WARNING", ttl=590):
    token = secrets.token_urlsafe(32)
    with admin.begin() as c:
        row = request_fixture(c, score=score, status=status, make_session=False, ttl_seconds=ttl)
        obs = [{"source_id": row["source_id"], "code": f"CTX_R0{k}"} for k in (7, 6, 2)[:n]]
        c.execute(text("""
           INSERT INTO agent_verification_cases VALUES
           (:r,:token,1,:i,:e,:p,CAST(:obs AS jsonb),FALSE)
        """), {"r": row["request_id"], "token": sha256(token.encode()).hexdigest(), "i": uuid4(),
               "e": uuid4(), "p": uuid4(), "obs": json.dumps(obs)})
    owner = make_principal(admin)
    with admin.begin() as c:
        c.execute(text("INSERT INTO case_owners(request_id,principal_id) VALUES (:r,:p)"),
                  {"r": row["request_id"], "p": owner[0]})
    issued = client.post(f"/api/v1/scam/cases/{row['request_id']}/verification-token", headers=headers(owner[1]))
    assert issued.status_code == 200, issued.text
    row["owner"] = owner
    row["legacy_token"] = token
    return row, issued.json()["token"]


def make_principal(admin, role="OWNER"):
    principal, credential = uuid4(), secrets.token_urlsafe(32)
    with admin.begin() as c:
        c.execute(text("""INSERT INTO case_principals(principal_id,role,credential_sha256,expires_at)
                          VALUES (:p,:role,:token,clock_timestamp()+interval '1 hour')"""),
                  {"p": principal, "role": role, "token": sha256(credential.encode()).hexdigest()})
    return principal, credential


def start(client, row, token, key="start"):
    return client.post(ROUTE + "/start", json={"request_id": row["request_id"]}, headers=headers(token, key))


def change(client, session, token, key, revision, path="answer", method="POST", **payload):
    return client.request(method, f"{ROUTE}/{session}/{path}", headers=headers(token, key),
                          json={"expected_revision": revision, **payload})


@pytest.mark.integration
@db_test
@pytest.mark.parametrize("n", [1, 2, 3])
def test_complete_edit_replay_and_snapshot(backend, n):
    admin, client = backend
    row, token = provision(admin, client, n)
    opened = start(client, row, token)
    assert opened.status_code == 200, opened.text
    body = opened.json()
    sid = body["session_id"]
    assert start(client, row, token, "different-start").json() == body
    saved = []
    for index, question in enumerate(body["questions"], 1):
        call = dict(code=question["code"], answer="YES")
        res = change(client, sid, token, f"a{index}", index, **call)
        assert res.status_code == 200, res.text
        saved.append((res.json(), call))
        assert res.json()["status"] == ("COMPLETED" if index == n else "ACTIVE")
    edit = change(client, sid, token, "edit", n+1, method="PATCH", code="CTX_R07", answer="UNKNOWN")
    assert edit.status_code == 200 and edit.json()["status"] == "COMPLETED"
    assert edit.json()["context_index"] == (None, .18, .33)[n-1]
    first = saved[0][0]["facts"][0]
    revised = edit.json()["facts"][0]
    assert first["fact_id"] == revised["fact_id"] and first["source_id"] != revised["source_id"]
    assert revised["provenance"] == "user_reported"
    assert change(client, sid, token, "a1", 1, **saved[0][1]).json() == saved[0][0]
    assert change(client, sid, token, "a1", 1, code="CTX_R07", answer="NO").status_code == 409
    assert change(client, sid, token, "fourth", n+2, code="CTX_R07", answer="NO").status_code == 409
    with admin.connect() as c:
        assert c.execute(text("SELECT calibrated_risk_score FROM p1_assessments WHERE p1_id=:p"),
                         {"p": row["p1_id"]}).scalar_one() == .6
        assert c.execute(text("SELECT count(*) FROM agent_verification_events WHERE session_id=:s"),
                         {"s": sid}).scalar_one() == n+2


@pytest.mark.integration
@db_test
@pytest.mark.parametrize("after_answer", [False, True])
def test_stop_and_abstain(backend, after_answer):
    admin, client = backend
    row, token = provision(admin, client, 2, status="ABSTAINED", score=None)
    sid = start(client, row, token).json()["session_id"]
    if after_answer:
        r = change(client, sid, token, "first", 1, code="CTX_R07", answer="YES")
        assert r.json()["context_index"] is None
    r = change(client, sid, token, "stop", 1+after_answer, path="stop")
    assert r.json()["status"] == "EARLY_STOPPED"
    assert len(r.json()["facts"]) == after_answer
    assert change(client, sid, token, "edit", 2+after_answer, method="PATCH",
                  code="CTX_R07", answer="NO").status_code == 409
    with admin.connect() as c:
        assert not c.execute(text("SELECT 1 FROM agent_context_snapshots WHERE session_id=:s"),
                             {"s": sid}).first()


@pytest.mark.integration
@db_test
def test_access_and_cancellation(backend):
    admin, client = backend
    row, token = provision(admin, client)
    _, outsider = provision(admin, client)
    assert client.post(ROUTE + "/start", json={"request_id": row["request_id"]},
                       headers={"Idempotency-Key": "no-auth"}).status_code == 401
    assert start(client, row, outsider).status_code == 404
    sid = start(client, row, token).json()["session_id"]
    assert client.get(f"{ROUTE}/{sid}", headers=headers(outsider)).status_code == 404
    for path, method in [("answer", "POST"), ("answer", "PATCH"), ("stop", "POST"), ("cancel", "POST")]:
        extra = {"code": "CTX_R07", "answer": "YES"} if path == "answer" else {}
        assert change(client, sid, outsider, "foreign", 1, path=path, method=method, **extra).status_code == 404
    cancel = change(client, sid, token, "cancel", 1, path="cancel")
    assert cancel.json()["status"] == "CANCELLED" and not cancel.json()["questions"]
    assert change(client, sid, token, "cancel", 1, path="cancel").json() == cancel.json()
    assert client.get(f"{ROUTE}/{sid}", headers=headers(token)).status_code == 404
    assert start(client, row, token).status_code == 404


@pytest.mark.integration
@db_test
@pytest.mark.parametrize("invalidate", ["revision", "revoke", "expiry", "foreign_source"])
def test_invalidated_grant(backend, invalidate):
    admin, client = backend
    row, token = provision(admin, client, ttl=2 if invalidate == "expiry" else 590)
    sid = start(client, row, token).json()["session_id"]
    with admin.begin() as c:
        if invalidate == "revision":
            c.execute(text("UPDATE agent_verification_cases SET input_revision=2 WHERE request_id=:r"), {"r": row["request_id"]})
        elif invalidate == "revoke":
            c.execute(text("UPDATE agent_verification_cases SET revoked=TRUE WHERE request_id=:r"), {"r": row["request_id"]})
        elif invalidate == "expiry":
            c.exec_driver_sql("SELECT pg_sleep(2)")
        else:
            other = request_fixture(c, make_session=False)
            c.execute(text("""UPDATE agent_verification_cases SET input_revision=2,
                    observations=jsonb_set(observations,'{0,source_id}',to_jsonb(CAST(:source AS text)))
                    WHERE request_id=:r"""), {"r": row["request_id"], "source": other["source_id"]})
    assert client.get(f"{ROUTE}/{sid}", headers=headers(token)).status_code == 404
    assert change(client, sid, token, "stale", 1, code="CTX_R07", answer="YES").status_code == 404
    assert start(client, row, token).status_code == 404
    if invalidate in ("revision", "foreign_source"):
        owner = headers(row["owner"][1])
        renewed = client.post(f"/api/v1/scam/cases/{row['request_id']}/verification-token", headers=owner)
        assert renewed.status_code == 200, renewed.text
        result = start(client, row, renewed.json()["token"])
        if invalidate == "revision":
            assert result.json()["input_revision"] == 2 and result.json()["session_id"] != sid
        else:
            assert result.status_code == 404


@pytest.mark.integration
@db_test
def test_races_and_rollback(backend):
    admin, client = backend
    row, token = provision(admin, client, 2)
    with ThreadPoolExecutor(2) as pool:
        opens = list(pool.map(lambda key: start(client, row, token, key), ("a", "b")))
    assert all(x.status_code == 200 for x in opens)
    sid = opens[0].json()["session_id"]
    assert opens[1].json()["session_id"] == sid
    with ThreadPoolExecutor(2) as pool:
        outcomes = list(pool.map(lambda key: change(client, sid, token, key, 1, code="CTX_R07", answer="YES"),
                                 ("turn1", "turn2")))
    assert sorted(r.status_code for r in outcomes) == [200, 409]
    # Force a constraint failure after the event insert to check atomic rollback.
    with admin.begin() as c:
        c.exec_driver_sql("ALTER TABLE agent_context_snapshots ADD CONSTRAINT test_injected_failure CHECK (context_index <> 0.38) NOT VALID")
    try:
        res = change(client, sid, token, "rollback", 2, code="CTX_R06", answer="YES")
        assert res.status_code == 503
        assert client.get(f"{ROUTE}/{sid}", headers=headers(token)).json()["revision"] == 2
    finally:
        with admin.begin() as c:
            c.exec_driver_sql("ALTER TABLE agent_context_snapshots DROP CONSTRAINT test_injected_failure")
    with ThreadPoolExecutor(2) as pool:
        edit = pool.submit(change, client, sid, token, "edit", 2, method="PATCH", code="CTX_R07", answer="NO")
        stop = pool.submit(change, client, sid, token, "stop", 2, path="stop")
        assert sorted([edit.result().status_code, stop.result().status_code]) == [200, 409]


@pytest.mark.integration
@db_test
def test_trace_and_db_role(backend):
    admin, client = backend
    store = make_verification_store(Settings())
    before = store.metrics()
    row, token = provision(admin, client, 3)
    sid = start(client, row, token).json()["session_id"]
    for i, code in enumerate(("CTX_R07", "CTX_R06", "CTX_R02"), 1):
        for _ in range(2):
            assert change(client, sid, token, f"trace{i}", i, code=code, answer="SKIPPED").status_code == 200
    after = store.metrics()
    assert after["questions_asked"] - before["questions_asked"] == 3
    assert after["sessions"] - before["sessions"] == 1
    prior_at_limit = round((before["limit_rate"] or 0) * before["sessions"])
    assert after["limit_rate"] == (prior_at_limit + 1) / after["sessions"]
    assert after["duplicate_question_rate"] == 0 and after["actual_llm_sends"] == 0
    with pytest.raises(DBAPIError), store.engine.begin() as c:
        c.execute(text("UPDATE agent_verification_cases SET revoked=TRUE"))
    with admin.connect() as c:
        trace = c.execute(text("SELECT * FROM agent_verification_events WHERE session_id=:s"),
                          {"s": sid}).mappings().all()
        assert len(trace) == 4 and all(r["duration_us"] >= 0 for r in trace)
        assert token not in str(trace) and "Synthetic investment content" not in str(trace)


@pytest.mark.integration
@db_test
def test_wrong_scope_and_malformed_provision(backend):
    admin, client = backend
    row, token = provision(admin, client)
    with admin.begin() as c:
        c.execute(text("""UPDATE agent_verification_cases SET input_revision=2,
                          observations=jsonb_set(observations,'{0,code}','"CTX_R99"')
                          WHERE request_id=:r"""), {"r": row["request_id"]})
    assert start(client, row, token).status_code == 404
    route = f"/api/v1/scam/cases/{row['request_id']}/verification-token"
    owner = headers(row["owner"][1])
    current = client.post(route, headers=owner).json()["token"]
    assert start(client, row, current).status_code == 503
    with admin.begin() as c:
        c.execute(text("""UPDATE agent_verification_cases SET input_revision=3,
                          observations='[]' WHERE request_id=:r"""), {"r": row["request_id"]})
    current = client.post(route, headers=owner).json()["token"]
    assert start(client, row, current).status_code == 409
    with admin.connect() as c:
        assert not c.execute(text("SELECT 1 FROM agent_verification_sessions WHERE request_id=:r"),
                             {"r": row["request_id"]}).first()


@pytest.mark.integration
@db_test
def test_be08_owner_admin_and_deleted_case(backend):
    admin, client = backend
    row, token = provision(admin, client)
    other, _ = provision(admin, client)
    staff = make_principal(admin, "OPS_ADMIN")
    owner = headers(row["owner"][1])
    wrong = headers(other["owner"][1])
    operator = headers(staff[1])
    route = f"/api/v1/scam/cases/{row['request_id']}"

    assert client.get(route).status_code == 401
    assert client.get(route, headers=headers(token)).status_code == 401
    for credential in (wrong, operator):
        for verb, suffix, body in (
            ("GET", "", None), ("GET", "/export", None),
            ("PATCH", "", {"label": "foreign", "expected_revision": 1}),
            ("DELETE", "", None), ("POST", "/verification-token", None),
            ("DELETE", "/verification-token", None),
        ):
            response = client.request(verb, route + suffix, headers=credential, json=body)
            assert response.status_code == 404, (verb, suffix, response.text)
    assert client.get("/api/v1/ops/case-access", headers=owner).status_code == 404
    assert list(client.get("/api/v1/ops/case-access", headers=operator).json()) == ["owner_actions"]

    assert client.get(route, headers=owner).json()["metadata_revision"] == 1
    payload = {"label": "Synthetic owner label", "expected_revision": 1}
    renamed = client.patch(route, headers=owner, json=payload)
    assert renamed.status_code == 200 and renamed.json()["metadata_revision"] == 2
    assert client.patch(route, headers=owner, json=payload).status_code == 409
    exported = client.get(route + "/export", headers=owner).json()
    assert exported["p1"]["calibrated_risk_score"] == .6 and exported["label"] == payload["label"]
    assert "Synthetic investment content" not in str(exported)
    opened = start(client, row, token)
    assert opened.status_code == 200, opened.text
    sid = opened.json()["session_id"]
    res = change(client, sid, token, "predelete", 1, code="CTX_R07", answer="YES")
    assert res.status_code == 200, res.text
    assert client.delete(route, headers=owner).json() == {"deleted": True}
    assert client.get(route, headers=owner).status_code == 404
    assert client.get(f"{ROUTE}/{sid}", headers=headers(token)).status_code == 404
    with admin.connect() as c:
        assert not c.execute(text("SELECT 1 FROM analysis_sources WHERE request_id=:r"),
                             {"r": row["request_id"]}).first()
        assert not c.execute(text("SELECT 1 FROM agent_verification_events WHERE session_id=:s"),
                             {"s": sid}).first()
        assert not c.execute(text("SELECT 1 FROM case_verify_tokens WHERE request_id=:r"),
                             {"r": row["request_id"]}).first()
        actions = c.execute(text("SELECT action FROM case_access_audit WHERE principal_id=:p"),
                            {"p": row["owner"][0]}).scalars().all()
        assert set(actions) == {"ISSUE", "READ", "RENAME", "EXPORT", "DELETE"}


@pytest.mark.integration
@db_test
@pytest.mark.parametrize("disabled_by", ["owner_revoke", "owner_expiry", "child_expiry"])
def test_be08_rotation_expiry_and_revocation(backend, disabled_by):
    admin, client = backend
    row, first = provision(admin, client)
    auth = headers(row["owner"][1])
    route = f"/api/v1/scam/cases/{row['request_id']}/verification-token"
    assert start(client, row, row["legacy_token"]).status_code == 404
    assert start(client, row, row["owner"][1]).status_code == 404
    first_session = start(client, row, first).json()["session_id"]
    rotated = client.post(route, headers=auth)
    assert rotated.status_code == 200
    second = rotated.json()["token"]
    assert second != first and start(client, row, first).status_code == 404
    assert start(client, row, second).json()["session_id"] == first_session
    assert client.delete(route, headers=auth).json() == {"revoked": True}
    assert start(client, row, second).status_code == 404
    third = client.post(route, headers=auth).json()["token"]
    with admin.begin() as c:
        if disabled_by == "owner_revoke":
            c.execute(text("UPDATE case_principals SET revoked=TRUE WHERE principal_id=:p"), {"p": row["owner"][0]})
        elif disabled_by == "owner_expiry":
            c.execute(text("UPDATE case_principals SET expires_at=clock_timestamp() WHERE principal_id=:p"),
                      {"p": row["owner"][0]})
        else:
            c.execute(text("UPDATE case_verify_tokens SET expires_at=clock_timestamp() WHERE request_id=:r"),
                      {"r": row["request_id"]})
    assert start(client, row, third).status_code == 404
    assert client.post(route, headers=auth).status_code == (200 if disabled_by == "child_expiry" else 401)


@pytest.mark.integration
@db_test
def test_be08_runtime_cannot_read_credential_tables(backend):
    engine = make_verification_store(Settings()).engine
    for table in ("case_principals", "case_owners", "case_verify_tokens", "case_access_audit"):
        with pytest.raises(DBAPIError), engine.begin() as c:
            c.exec_driver_sql("SELECT * FROM " + table)


@pytest.mark.integration
@db_test
def test_be08_enrollment_operator_to_owner(backend, monkeypatch, capsys):
    import sys
    from scripts import manage_case_access

    admin, client = backend
    monkeypatch.setattr(manage_case_access, "settings_for", lambda _: None)
    monkeypatch.setattr(manage_case_access, "make_engine",
                        lambda _: create_engine(admin.url.set(username="eng01_migrator")))
    monkeypatch.setattr(sys, "argv", ["manage_case_access", "create-principal", "OWNER"])
    manage_case_access.main()
    principal, owner_token = [line.split()[-1] for line in capsys.readouterr().out.splitlines()]
    with admin.begin() as c:
        row = request_fixture(c, make_session=False)
        c.execute(text("""
            INSERT INTO agent_verification_cases
               (request_id,input_revision,investment_id,event_id,period_id,observations)
            VALUES (:r,1,:i,:e,:p,CAST(:observations AS jsonb))
        """), {"r": row["request_id"], "i": uuid4(), "e": uuid4(), "p": uuid4(),
               "observations": json.dumps([{"code": "CTX_R07", "source_id": row["source_id"]}])})
    case = f"/api/v1/scam/cases/{row['request_id']}"
    assert client.get(case, headers=headers(owner_token)).status_code == 404
    monkeypatch.setattr(sys, "argv", ["manage_case_access", "bind-case", row["request_id"], principal])
    manage_case_access.main()
    assert capsys.readouterr().out.strip() == "Operation completed."
    scoped = client.post(case + "/verification-token", headers=headers(owner_token))
    assert scoped.status_code == 200
    assert start(client, row, scoped.json()["token"]).status_code == 200
    monkeypatch.setattr(sys, "argv", ["manage_case_access", "revoke-principal", principal])
    manage_case_access.main()
    assert client.get(case, headers=headers(owner_token)).status_code == 401
    assert start(client, row, scoped.json()["token"]).status_code == 404


@pytest.mark.integration
@db_test
def test_be08_concurrent_token_issue_and_case_revision(backend):
    admin, client = backend
    row, original = provision(admin, client)
    route = f"/api/v1/scam/cases/{row['request_id']}"
    owner = headers(row["owner"][1])
    with ThreadPoolExecutor(2) as pool:
        minted = list(pool.map(lambda _: client.post(route + "/verification-token", headers=owner), range(2)))
    assert [r.status_code for r in minted] == [200, 200]
    assert start(client, row, original).status_code == 404
    assert sorted(start(client, row, r.json()["token"]).status_code for r in minted) == [200, 404]

    with ThreadPoolExecutor(2) as pool:
        renamed = list(pool.map(lambda label: client.patch(route, headers=owner,
                                 json={"label": label, "expected_revision": 1}), ("first", "second")))
    assert sorted(r.status_code for r in renamed) == [200, 409]
    live = client.get(route, headers=owner).json()
    assert live["metadata_revision"] == 2
    assert live == next(r.json() for r in renamed if r.status_code == 200)
