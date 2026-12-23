"""Actual context Agent + PostgreSQL/HTTP: no scripted Agent replies."""
import os
import copy
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from eng01.application import runtime_core_service,CoreSessionService
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from tests.test_core_021_postgres import db,owner_case,headers,PATH
from tests.test_core_021_http_confirmation import app_for
from tests.test_core_020_b2_b3 import _case,_c01_case
from tests.test_core_023_context import case_with,POS,NEG

pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),reason="Dedicated CORE PostgreSQL runner")]

def service(runtime):return runtime_core_service(PostgresCoreSessionStore(runtime))
def test_real_context_question_answer_restart_trace_and_replay(db):
    admin,runtime=db
    row,token,owner=owner_case(admin)
    url=f"{PATH}/{row['request_id']}/session"
    case=_case("Lệnh rút vốn gói Alpha-01 bị giữ. Phải nộp thêm phí mở khóa từ ngoài số dư ngay hôm nay mới được rút.",provenance="USER_REPORTED")
    with TestClient(app_for(service(runtime))) as c:
        first=c.post(url,headers=headers(token,"start"),json={"expected_version":0,"case_input":case.model_dump(mode="json")})
        assert first.status_code==200,first.text
        first=first.json();target=first["result"]["targets"][0]
        assert target["pending_question_field"]=="source" and target["ml_score"] is None
        answer={"expected_version":1,"question_id":target["pending_question_id"],"answer_value":"Có"}
    with TestClient(app_for(service(runtime))) as c:
        second=c.post(url+"/answers",headers=headers(token,"answer"),json=answer)
        assert second.status_code==200,second.text
        result=second.json()
        assert result["result"]["targets"][0]["processing_status"]=="INCONCLUSIVE"
        assert result["result"]["targets"][0]["risk_maturity"]=="PROVISIONAL"
        assert result["result"]["turns_used"]==1
        assert c.post(url+"/answers",headers=headers(token,"answer"),json=answer).json()==result
        timeline=c.get(url+"/timeline",headers=headers(token)).json()
        assert timeline["receipt"]==result
        trace=timeline["receipt"]["result"]["trace"]
        reasons=[e["reason"] for e in trace if e["event_type"]=="CONTEXT_REVIEW"]
        assert any(r.startswith("ANSWER:source:POSITIVE:") for r in reasons)
        assert "SELF_DECLARED_UNVERIFIED" in reasons
        assert all(e["snapshot_hash"] and e["target_id"] for e in trace)
        assert all(e["ml_calls"]==e["fusion_calls"]==0 for e in trace)
        assert c.post(url+"/answers",headers=headers(token,"stale"),json=answer).status_code==409
    with admin.connect() as conn:
        assert conn.execute(text("SELECT count(*) FROM core_commands WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()==2
        snapshot=conn.execute(text("SELECT snapshot FROM core_sessions WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()
        assert snapshot["context"]["config"]["agent_version"]=="core-context-1"
        assert snapshot["context"]["config"]["ml_enabled"] is False

def test_two_targets_conflict_is_local_even_with_shared_parties(db):
    from eng01.contracts import CaseInput,CaseSource,Source,CaseMessage
    admin,runtime=db
    row,token,owner=owner_case(admin);other,wrong,other_owner=owner_case(admin)
    c=case_with(POS,NEG)
    beta=_c01_case()
    beta_sources=tuple(CaseSource(source=Source(source_id="b"+s.source.source_id,kind="TEXT",content=s.source.content.replace("Alpha-01","Beta-02")),provenance=s.provenance) for s in beta.sources)
    beta_messages=tuple(CaseMessage(message_id="b"+m.message_id,source_id="b"+m.source_id,speaker=m.speaker) for m in beta.messages)
    case=CaseInput(case_id=c.case_id,sources=c.sources+beta_sources,messages=c.messages+beta_messages)
    url=f"{PATH}/{row['request_id']}/session"
    with TestClient(app_for(service(runtime))) as client:
        first=client.post(url,headers=headers(token,"start"),json={"expected_version":0,"case_input":case.model_dump(mode="json")})
        assert first.status_code==200,first.text
        targets={t["target_id"]:t for t in first.json()["result"]["targets"]}
        a=next(t for n,t in targets.items() if "Alpha" in n)
        b=next(t for n,t in targets.items() if "Beta" in n)
        assert a["conflicts"] and a["pending_question_field"]=="fee"
        assert not b["conflicts"] and b["processing_status"]=="COMPLETED"
        assert client.get(url+"/timeline",headers=headers(wrong)).status_code==404
        assert client.get(url+"/timeline").status_code==401
        trace=first.json()["result"]["trace"]
        assert all(e["target_id"]==a["target_id"] for e in trace if e["reason"].startswith(("DECLARED:","CONTRADICTORY_DECLARATIONS:")))

def test_legacy_checkpoint_remains_readable_without_version_upgrade(db):
    from eng01.contracts import CoreEvaluate
    admin,runtime=db;row,token,owner=owner_case(admin)
    store=PostgresCoreSessionStore(runtime)
    old=CoreSessionService(store).execute("EVALUATE",row["request_id"],token,"start",CoreEvaluate(expected_version=0,case_input=_c01_case()))
    assert old.result.targets[0].processing_reason=="AGENT_UNAVAILABLE"
    assert service(runtime).execute("READ",row["request_id"],token)==old

def test_expired_context_session_does_not_replay_or_expose_trace(db):
    admin,runtime=db;row,token,owner=owner_case(admin,ttl=.4)
    url=f"{PATH}/{row['request_id']}/session"
    body={"expected_version":0,"case_input":case_with(POS,NEG).model_dump(mode="json")}
    with TestClient(app_for(service(runtime))) as c:
        assert c.post(url,headers=headers(token,"start"),json=body).status_code==200
        with admin.connect() as conn:conn.execute(text("SELECT pg_sleep(.5)"))
        for method,suffix,kwargs in [("GET","/timeline",{}),("POST","",{"json":body})]:
            response=c.request(method,url+suffix,headers=headers(token,"start"),**kwargs)
            assert response.status_code==404 and "Alpha" not in response.text
