"""Owner intake persistence and explicit Gate 1 capability states."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from tests.test_verification_api import backend, db_test, make_principal, headers, provision
from eng01.application import AnalysisService, CaseAssessmentService, CaseAccessService, HealthService
from eng01.application.ports import ExtractionResult
from eng01.infrastructure.postgres import make_verification_store
from eng01.infrastructure.config import Settings
from eng01.interfaces.http import create_app

pytestmark=[pytest.mark.integration, db_test]
PATH="/api/v1/scam/case-assessments"


def create(client,token,body,key="intake"):
    return client.post(PATH,headers=headers(token,key),json=body)


def test_intake_validation_and_capability_states(backend):
    admin,client=backend
    _,token=make_principal(admin)
    for payload in ({},{"text":" "},{"url":"file:///private"},{"text":"x"*10001},{"text":"hi","parent_request_id":"x"}):
        assert create(client,token,payload).status_code==422
    a=create(client,token,{"text":"xin chào"})
    assert a.status_code==200,a.text
    body=a.json()
    assert body["extractor_version"]=="eng01-fin-url-extractor-1.0"
    assert len(body["rule_coverage"])==9
    assert all(not row["enabled"] and not row["policy_eligible"] for row in body["rule_coverage"])
    assert body["state"]=="CONTEXT_REVIEW_REQUIRED" and body["gate1"]=="UNDETERMINED" and body["result"] is None
    b=create(client,token,{"text":"Mở https://example.org/x nhé"},key="url")
    assert b.status_code==200,b.text
    assert b.json()["state"]=="MODEL_UNAVAILABLE" and b.json()["has_url"]
    assert b.json()["gate1"]=="PASSED_INPUT_SIZE"
    read=client.get(PATH+"/"+body["request_id"],headers=headers(token))
    assert read.status_code==200,read.text
    assert read.json()["sources"]==[{"source_id":"text","kind":"TEXT","content":"xin chào"}]
    assert create(client,token,{"text":"xin chào"}).json()==body
    assert create(client,token,{"text":"changed"}).status_code==409
    with admin.connect() as c:
        assert not c.execute(text("SELECT 1 FROM p1_assessments WHERE request_id=:r"),{"r":body["request_id"]}).first()
        assert not c.execute(text("SELECT 1 FROM model_predictions WHERE request_id=:r"),{"r":body["request_id"]}).first()


def test_new_input_keeps_parent_and_scoped_lineage(backend):
    admin,client=backend
    row,_=provision(admin,client)
    token=row["owner"][1]
    with admin.connect() as c:
        before=c.execute(text("SELECT to_jsonb(p) FROM p1_assessments p WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()
    payload={"text":"Nội dung mới a\u0301 😀","parent_request_id":row["request_id"],"expected_input_revision":1}
    result=create(client,token,payload)
    assert result.status_code==200,result.text
    new=result.json()
    assert new["request_id"]!=row["request_id"] and new["input_revision"]==2 and new["parent_request_id"]==row["request_id"]
    other=make_principal(admin)[1]
    assert create(client,other,payload).status_code==404
    assert client.get(PATH+"/"+new["request_id"],headers=headers(other)).status_code==404
    assert create(client,token,{**payload,"expected_input_revision":2},key="stale").status_code==409
    detail=client.get(PATH+"/"+new["request_id"],headers=headers(token)).json()
    assert detail["sources"][0]["content"]==payload["text"]
    history=client.get("/api/v1/scam/cases",headers=headers(token)).json()["items"]
    item=next(x for x in history if x["request_id"]==new["request_id"])
    assert item["input_revision"]==2 and item["assessment_state"]==new["state"]
    with admin.connect() as c:
        assert c.execute(text("SELECT to_jsonb(p) FROM p1_assessments p WHERE request_id=:r"),
                         {"r":row["request_id"]}).scalar_one()==before


def test_intake_concurrency_and_rollback(backend):
    admin,client=backend
    _,token=make_principal(admin)
    payload={"text":"hello"}
    with ThreadPoolExecutor(2) as pool:
        results=list(pool.map(lambda _:create(client,token,payload),range(2)))
    assert all(r.status_code==200 for r in results),[r.text for r in results]
    assert results[0].json()==results[1].json()
    with admin.begin() as c:
        c.exec_driver_sql("ALTER TABLE case_assessments ADD CONSTRAINT test_intake_failure CHECK(false) NOT VALID")
    try:
        assert create(client,token,payload,key="rollback").status_code==503
    finally:
        with admin.begin() as c:
            c.exec_driver_sql("ALTER TABLE case_assessments DROP CONSTRAINT test_intake_failure")
    with admin.connect() as c:
        assert c.execute(text("SELECT count(*) FROM case_owners WHERE principal_id=(SELECT principal_id FROM case_principals WHERE credential_sha256=encode(sha256(convert_to(:t,'UTF8')),'hex'))"),
                         {"t":token}).scalar_one()==1


def test_certified_gate1_abstained_and_expiry(backend):
    admin,_=backend
    class CompleteExtractor:
        def extract(self,normalized):
            return ExtractionResult("fixture-complete-only",(),True)
    store=make_verification_store(Settings())
    analysis=AnalysisService(extractor=CompleteExtractor())
    client=TestClient(create_app(HealthService(lambda:{"ready":True},"fixture"),analysis,
        case_access_service=CaseAccessService(store),assessment_service=CaseAssessmentService(store,analysis)))
    _,token=make_principal(admin)
    result=create(client,token,{"text":"xin chào"})
    assert result.status_code==200,result.text
    body=result.json()
    assert body["state"]=="ABSTAINED" and body["gate1"]=="INSUFFICIENT_CONTEXT"
    assert body["result"]["p1_assessment"]["calibrated_risk_score"] is None
    with admin.connect() as c:
        assert c.execute(text("SELECT decision_status FROM p1_assessments WHERE request_id=:r"),
                         {"r":body["request_id"]}).scalar_one()=="ABSTAINED"
    # Revoke account: replay and source reads must both lose access.
    with admin.begin() as c:
        c.execute(text("UPDATE case_principals SET revoked=TRUE WHERE credential_sha256=encode(sha256(convert_to(:t,'UTF8')),'hex')"),{"t":token})
    assert create(client,token,{"text":"xin chào"}).status_code==401
    assert client.get(PATH+"/"+body["request_id"],headers=headers(token)).status_code==401


def test_intake_roles_and_runtime_permissions(backend):
    admin,client=backend
    for role in ("OPS_ADMIN","CASE_REVIEWER"):
        _,token=make_principal(admin,role)
        assert create(client,token,{"text":"hello"}).status_code==401
    runtime=make_verification_store(Settings()).engine
    for sql in ("SELECT * FROM case_assessments","DELETE FROM case_assessments"):
        with pytest.raises(DBAPIError),runtime.begin() as c:c.exec_driver_sql(sql)


def test_assessment_expiry_and_retry_without_reanalysis(backend):
    admin,_=backend
    class CountingExtractor:
        calls=0
        def extract(self,normalized):
            self.calls+=1
            return ExtractionResult("fixture-complete-only",(),True)
    extractor=CountingExtractor()
    store=make_verification_store(Settings())
    analysis=AnalysisService(extractor=extractor)
    client=TestClient(create_app(HealthService(lambda:{"ready":True},"fixture"),analysis,
        assessment_service=CaseAssessmentService(store,analysis)))
    _,token=make_principal(admin)
    with admin.begin() as c:
        c.exec_driver_sql("ALTER TABLE analysis_requests ALTER COLUMN expires_at SET DEFAULT (now()+interval '2 seconds')")
    try:
        response=create(client,token,{"text":"hello"})
        assert response.status_code==200,response.text
    finally:
        with admin.begin() as c:
            c.exec_driver_sql("ALTER TABLE analysis_requests ALTER COLUMN expires_at SET DEFAULT (now()+interval '10 minutes')")
    rid=response.json()["request_id"]
    assert create(client,token,{"text":"hello"}).json()==response.json()
    assert extractor.calls==1
    with admin.connect() as c:c.exec_driver_sql("SELECT pg_sleep(2)")
    assert client.get(PATH+"/"+rid,headers=headers(token)).status_code==404
    assert create(client,token,{"text":"hello"}).status_code==404
    assert extractor.calls==1
