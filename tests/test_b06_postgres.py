"""Real isolated PostgreSQL/HTTP B06 acceptance; never the user's database."""
import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text,create_engine
from eng01.application import b06_service,CoreSessionService,CoreConflict,CoreMissing
from eng01.contracts import CoreEvaluate
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from tests.test_core_021_postgres import db,owner_case,headers,PATH
from tests.test_core_021_http_confirmation import app_for
from tests.test_core_020_b2_b3 import _c01_case
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),reason="Dedicated B06 DB")]
def opened(db):
    admin,runtime=db;row,token,owner=owner_case(admin)
    svc=b06_service(PostgresCoreSessionStore(runtime))
    first=svc.execute("EVALUATE",row["request_id"],token,"start",CoreEvaluate(expected_version=0,case_input=_c01_case()))
    return row,token,first
def payload(first):
    return {"expected_version":first.state_version,"operations":[{"action":"ASSERT",
            "target_id":first.result.targets[0].target_id,"field":"fee","value":False}]}
def test_facts_http_roundtrip_replay_and_ownership(db):
    row,token,first=opened(db);admin,runtime=db
    other,wrong,_=owner_case(admin)
    url=f"{PATH}/{row['request_id']}/session"
    with TestClient(app_for(b06_service(PostgresCoreSessionStore(runtime)))) as c:
        r=c.post(url+"/facts",headers=headers(token,"fact"),json=payload(first))
        assert r.status_code==200,r.text
        assert r.json()["result"]["targets"][0]["risk_level"]=="HIGH"
        assert c.post(url+"/facts",headers=headers(token,"fact"),json=payload(first)).json()==r.json()
        assert c.get(url+"/facts",headers=headers(wrong)).status_code==404
        assert c.get(url+"/facts",headers=headers(token)).json()["facts"][0]["value"] is False
        assert c.post(url+"/facts",headers=headers(token,"stale"),json=payload(first)).status_code==409
    with admin.connect() as conn:
        snap=conn.execute(text("SELECT snapshot FROM core_sessions WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()
        assert snap["schema"]==1 and snap["context"]["config"]["ml_enabled"] is False
@pytest.mark.parametrize("same_key",[True,False])
def test_concurrent_fact_commands_one_cas_winner(db,same_key):
    row,token,first=opened(db);_,runtime=db;barrier=Barrier(2)
    def worker(i):
        engine=create_engine(runtime.url,hide_parameters=True);base=PostgresCoreSessionStore(engine)
        class Sync:
            def load(self,*a,**kw):
                value=base.load(*a,**kw);barrier.wait(10);return value
            def commit(self,*a,**kw):return base.commit(*a,**kw)
        try:
            with TestClient(app_for(b06_service(Sync()))) as c:
                return c.post(f"{PATH}/{row['request_id']}/session/facts",
                    headers=headers(token,"same" if same_key else f"key-{i}"),json=payload(first))
        finally:engine.dispose()
    with ThreadPoolExecutor(max_workers=2) as ex:results=list(ex.map(worker,(0,1)))
    assert sorted(r.status_code for r in results)==([200,200] if same_key else [200,409])
    if same_key:assert results[0].json()==results[1].json()
    facts=b06_service(PostgresCoreSessionStore(runtime)).facts(row["request_id"],token)
    assert len(facts.facts)==1
def test_expired_owner_cannot_replay_facts(db):
    row,token,first=opened(db);admin,runtime=db
    url=f"{PATH}/{row['request_id']}/session"
    with TestClient(app_for(b06_service(PostgresCoreSessionStore(runtime)))) as c:
        assert c.post(url+"/facts",headers=headers(token,"f"),json=payload(first)).status_code==200
        with admin.begin() as conn:
            conn.execute(text("UPDATE case_principals SET expires_at=clock_timestamp()-interval '1 second' WHERE principal_id=(SELECT principal_id FROM case_owners WHERE request_id=:r)"),{"r":row["request_id"]})
        assert c.get(url+"/facts",headers=headers(token)).status_code==404
        assert c.post(url+"/facts",headers=headers(token,"f"),json=payload(first)).status_code==404
def test_legacy_pinned_agent_remains_legacy(db):
    from eng01.application.core_reference_agent import reference_factory
    admin,runtime=db;row,token,owner=owner_case(admin)
    store=PostgresCoreSessionStore(runtime)
    old=CoreSessionService(store,reference_factory(None)).execute("EVALUATE",row["request_id"],token,"s",
        CoreEvaluate(expected_version=0,case_input=_c01_case()))
    assert b06_service(store).execute("READ",row["request_id"],token)==old
    with pytest.raises(CoreConflict):b06_service(store).facts(row["request_id"],token)
