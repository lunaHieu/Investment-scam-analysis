"""HTTP/SQLAlchemy/psycopg/real PostgreSQL parity with a pinned scenario factory."""
import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from eng01.application import scenario_service,make_scenario_session,ScenarioMockBinding
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from tests.test_core_021_postgres import db,owner_case,headers,PATH
from tests.test_core_021_http_confirmation import app_for
from tests.delivery_b02_scenarios import scenario,SCENARIOS
from tests.test_core_024_postgres import retriever
from eng01.application import AgentKnowledgeService

pytestmark=[pytest.mark.integration,pytest.mark.skipif(
    not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),reason="Dedicated CORE PostgreSQL runner required")]


def composed(runtime,owner,case,kw,knowledge=None):
    bindings=()
    if kw.get("transaction_json"):
        bindings=(ScenarioMockBinding(case.case_id,owner,kw["transaction_json"],kw["transaction_links"]),)
    return scenario_service(PostgresCoreSessionStore(runtime),release=kw["release"],
        extension_json=kw["extension_json"],bindings=bindings,knowledge=knowledge)


def business(result):
    return (result.case_score,result.case_level,result.processing_status,tuple(
        (t.target_id,t.rb_score,t.rb_level,t.risk_level,t.risk_maturity,t.processing_status,
         t.matched_rules,t.matched_combinations,t.missing_facts,t.ml_status,
         t.gates.model_dump(mode="json")) for t in result.targets),
        tuple(f.model_dump(mode="json") for f in result.scenario_context.findings))


@pytest.mark.parametrize("code",[f"C{i:02}" for i in range(1,11)])
@pytest.mark.parametrize("kind",["positive","exclusion","missing"])
def test_b02_runtime_and_offline_scenario_results_match_pg(db,code,kind):
    admin,runtime=db
    row,token,owner=owner_case(admin)
    _,foreign_token,_=owner_case(admin)
    case,kw=scenario(code,kind,owner)
    offline=make_scenario_session(case.case_id,owner,**kw).evaluate_case(case,owner_id=owner)
    service=composed(runtime,owner,case,kw)
    url=f"{PATH}/{row['request_id']}/session"
    with TestClient(app_for(service)) as client:
        first=client.post(url,headers=headers(token),json={"expected_version":0,"case_input":case.model_dump(mode="json")})
        assert first.status_code==200,first.text
        body=first.json()
        from eng01.contracts import CoreReceipt
        actual=CoreReceipt.model_validate(body)
        assert business(actual.result)==business(offline)
        if kind=="positive":
            assert actual.result.case_score==SCENARIOS[code]["expected_score"]
            assert code in {c for t in actual.result.targets for c in t.matched_combinations}
        timeline=client.get(url+"/timeline",headers=headers(token))
        assert timeline.status_code==200,timeline.text
        assert timeline.json()["receipt"]==body
        assert client.get(url,headers=headers("short-invalid-token")).status_code==401
        assert client.get(url,headers=headers(foreign_token)).status_code==404
    # Brand new service reconstructs the factory; READ/replay don't evaluate providers.
    resumed=composed(runtime,owner,case,kw)
    with TestClient(app_for(resumed)) as client:
        assert client.get(url,headers=headers(token)).json()==body
        assert client.post(url,headers=headers(token),json={"expected_version":0,"case_input":case.model_dump(mode="json")}).json()==body
    with admin.connect() as conn:
        assert conn.execute(text("SELECT count(*) FROM core_commands WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()==1
        saved=conn.execute(text("SELECT snapshot FROM core_sessions WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()
        assert saved["context"]["kind"]=="ScenarioSession"
        assert saved["context"]["config"]["ml_enabled"] is False


def test_b02_real_kn_remains_reference_only_across_restart_and_answer(db):
    from tests.test_core_024_reference import reported
    from tests.test_delivery_b02 import release
    admin,runtime=db;row,token,owner=owner_case(admin)
    case=reported();kw={"release":release(),"extension_json":"{}"}
    service=composed(runtime,owner,case,kw,AgentKnowledgeService(retriever(runtime)))
    url=f"{PATH}/{row['request_id']}/session"
    with TestClient(app_for(service)) as c:
        response=c.post(url,headers=headers(token),json={"expected_version":0,"case_input":case.model_dump(mode="json")})
        assert response.status_code==200,response.text
        body=response.json();target=body["result"]["targets"][0]
        assert target["reference_context"]["status"]=="FOUND"
        assert target["reference_context"]["verification_status"]=="NOT_CASE_VERIFICATION"
        assert target["pending_question_field"]=="source"
    class NoLookupOnRead:
        def execute(self,*a):raise AssertionError("READ must not query")
    resumed=composed(runtime,owner,case,kw,NoLookupOnRead())
    with TestClient(app_for(resumed)) as c:
        assert c.get(url,headers=headers(token)).json()==body
        answer={"expected_version":1,"question_id":target["pending_question_id"],"answer_value":"UNKNOWN"}
        answered=c.post(url+"/answers",headers=headers(token,"answer"),json=answer)
        assert answered.status_code==200,answered.text
        assert answered.json()["result"]["turns_used"]<=3
        assert answered.json()["result"]["scenario_context"]["snapshot_hash"]==answered.json()["result"]["snapshot_hash"]
        assert c.post(url+"/answers",headers=headers(token,"answer"),json=answer).json()==answered.json()
