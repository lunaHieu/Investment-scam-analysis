"""Owner/reviewer API and PostgreSQL feedback acceptance."""
from concurrent.futures import ThreadPoolExecutor
from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from tests.test_verification_api import backend, db_test, headers, make_principal, provision, start, change
from eng01.infrastructure.config import Settings
from eng01.infrastructure.postgres import make_verification_store

pytestmark = [pytest.mark.integration, db_test]
PAYLOAD = {"input_revision": 1, "category": "MISSING_CONTEXT", "note": "Synthetic feedback"}
RESOLUTION = {"expected_revision": 1, "reason": "Synthetic reviewed source", "conclusion": "CORRECTION_NEEDED"}


def create(client, row, owner, key="feedback", payload=None):
    return client.post(f"/api/v1/scam/cases/{row['request_id']}/feedback",
                       headers=headers(owner, key), json=payload or PAYLOAD)


def assign(admin, row):
    reviewer = make_principal(admin, "CASE_REVIEWER")
    with admin.begin() as c:
        c.execute(text("INSERT INTO case_reviewers VALUES (:r,:p)"),
                  {"r": row["request_id"], "p": reviewer[0]})
    return reviewer


def resolve(client, fid, token, key="resolve", body=None):
    return client.post(f"/api/v1/scam/feedback/{fid}/resolve", headers=headers(token, key), json=body or RESOLUTION)


def test_feedback_owner_reviewer_and_immutable_scores(backend):
    admin, client = backend
    row, child = provision(admin, client)
    owner = row["owner"][1]
    sid = start(client, row, child).json()["session_id"]
    assert change(client, sid, child, "answer", 1, code="CTX_R07", answer="YES").status_code == 200
    with admin.connect() as c:
        before = c.execute(text("SELECT to_jsonb(p) FROM p1_assessments p WHERE request_id=:r"),
                           {"r": row["request_id"]}).scalar_one()
        p2 = c.execute(text("SELECT to_jsonb(p) FROM agent_context_snapshots p WHERE session_id=:s"),
                       {"s": sid}).scalar_one()
    opened = create(client, row, owner)
    assert opened.status_code == 200, opened.text
    body = opened.json()
    assert body["status"] == "OPEN" and body["revision"] == 1 and body["p1_id"] == row["p1_id"]
    fid = body["feedback_id"]
    reviewer = assign(admin, row)
    result = resolve(client, fid, reviewer[1])
    assert result.status_code == 200, result.text
    final = result.json()
    assert final["status"] == "RESOLVED" and final["revision"] == 2
    assert final["reviewer_id"] == str(reviewer[0]) and final["resolved_at"]
    assert client.get(f"/api/v1/scam/feedback/{fid}", headers=headers(owner)).json() == final
    assert create(client, row, owner).json() == body
    assert resolve(client, fid, reviewer[1]).json() == final
    assert resolve(client, fid, reviewer[1], body={**RESOLUTION,"reason":"changed"}).status_code == 409
    assert create(client, row, owner, payload={**PAYLOAD,"note":"changed"}).status_code == 409
    with admin.connect() as c:
        assert c.execute(text("SELECT to_jsonb(p) FROM p1_assessments p WHERE request_id=:r"),
                         {"r": row["request_id"]}).scalar_one() == before
        assert c.execute(text("SELECT to_jsonb(p) FROM agent_context_snapshots p WHERE session_id=:s"),
                         {"s": sid}).scalar_one() == p2


def test_feedback_permissions_and_revocation(backend):
    admin, client = backend
    row, child = provision(admin, client)
    other, _ = provision(admin, client)
    operator = make_principal(admin, "OPS_ADMIN")
    unassigned = make_principal(admin, "CASE_REVIEWER")
    fid = create(client, row, row["owner"][1]).json()["feedback_id"]
    for token in (other["owner"][1], operator[1], unassigned[1], child):
        assert create(client, row, token).status_code == (401 if token == child else 404)
        assert client.get(f"/api/v1/scam/feedback/{fid}", headers=headers(token)).status_code == (401 if token == child else 404)
        assert resolve(client, fid, token).status_code == (401 if token == child else 404)
    assert resolve(client, fid, row["owner"][1]).status_code == 404
    reviewer = assign(admin, row)
    assert client.get(f"/api/v1/scam/feedback/{fid}", headers=headers(reviewer[1])).status_code == 200
    with admin.begin() as c:
        c.execute(text("DELETE FROM case_reviewers WHERE request_id=:r"), {"r": row["request_id"]})
    assert resolve(client, fid, reviewer[1]).status_code == 404
    with admin.begin() as c:
        c.execute(text("UPDATE case_principals SET revoked=TRUE WHERE principal_id=:p"), {"p": row["owner"][0]})
    assert create(client, row, row["owner"][1]).status_code == 401


def test_feedback_concurrency_and_stale_revision(backend):
    admin, client = backend
    row, _ = provision(admin, client)
    owner = row["owner"][1]
    assert create(client, row, owner, payload={**PAYLOAD,"input_revision":2}).status_code == 409
    with ThreadPoolExecutor(2) as pool:
        responses = list(pool.map(lambda _: create(client, row, owner), range(2)))
    assert all(x.status_code == 200 for x in responses)
    assert responses[0].json() == responses[1].json()
    fid = responses[0].json()["feedback_id"]
    reviewers = [assign(admin,row), assign(admin,row)]
    assert resolve(client, fid, reviewers[0][1], body={**RESOLUTION,"expected_revision":2}).status_code == 409
    with ThreadPoolExecutor(2) as pool:
        responses = list(pool.map(lambda r: resolve(client,fid,r[1]),reviewers))
    assert sorted(x.status_code for x in responses) == [200,409]


def test_feedback_expiry_and_delete(backend):
    admin, client = backend
    row, _ = provision(admin, client, ttl=2)
    owner = row["owner"][1]
    fid = create(client,row,owner).json()["feedback_id"]
    reviewer = assign(admin,row)
    with admin.connect() as c:
        c.exec_driver_sql("SELECT pg_sleep(2)")
    assert create(client,row,owner).status_code == 404
    assert client.get(f"/api/v1/scam/feedback/{fid}",headers=headers(owner)).status_code == 404
    assert resolve(client,fid,reviewer[1]).status_code == 404
    assert client.delete(f"/api/v1/scam/cases/{row['request_id']}",headers=headers(owner)).status_code == 200
    with admin.connect() as c:
        assert not c.execute(text("SELECT 1 FROM case_feedback WHERE feedback_id=:f"),{"f":fid}).first()


def test_feedback_rollback_and_runtime_denied(backend):
    admin, client = backend
    row, _ = provision(admin,client)
    owner = row["owner"][1]
    with admin.begin() as c:
        c.exec_driver_sql("ALTER TABLE case_feedback ADD CONSTRAINT test_feedback_failure CHECK (false) NOT VALID")
    try:
        assert create(client,row,owner).status_code == 503
    finally:
        with admin.begin() as c:
            c.exec_driver_sql("ALTER TABLE case_feedback DROP CONSTRAINT test_feedback_failure")
    assert create(client,row,owner).status_code == 200
    runtime = make_verification_store(Settings()).engine
    for sql in ("SELECT * FROM case_feedback", "SELECT * FROM case_reviewers", "DELETE FROM case_feedback"):
        with pytest.raises(DBAPIError), runtime.begin() as c:
            c.exec_driver_sql(sql)
    assert create(client,row,owner,payload={**PAYLOAD,"note":" "}).status_code == 422


def test_feedback_cli_reviewer_assignment(backend, monkeypatch, capsys):
    import sys
    from sqlalchemy import create_engine
    from scripts import manage_case_access
    admin, client = backend
    row, _ = provision(admin,client)
    fid = create(client,row,row["owner"][1]).json()["feedback_id"]
    monkeypatch.setattr(manage_case_access,"settings_for",lambda _: None)
    monkeypatch.setattr(manage_case_access,"make_engine",lambda _: create_engine(admin.url.set(username="eng01_migrator")))
    monkeypatch.setattr(sys,"argv",["manage_case_access","create-principal","CASE_REVIEWER"])
    manage_case_access.main()
    principal, credential = [line.split()[-1] for line in capsys.readouterr().out.splitlines()]
    assert resolve(client,fid,credential).status_code == 404
    monkeypatch.setattr(sys,"argv",["manage_case_access","assign-reviewer",row["request_id"],principal])
    manage_case_access.main()
    assert capsys.readouterr().out.strip() == "Operation completed."
    assert resolve(client,fid,credential).status_code == 200
