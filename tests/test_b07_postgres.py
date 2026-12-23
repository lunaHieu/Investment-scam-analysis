"""B07 at-most-one dispatch/budget on isolated PostgreSQL, fake providers only."""
import os,copy
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from hashlib import sha256
import pytest
from sqlalchemy import text,create_engine
from sqlalchemy.exc import DBAPIError
import eng01.infrastructure as infra
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from eng01.application import b06_service,LlmExplanationService
from eng01.agent import build_generation_request
from eng01.contracts import CoreEvaluate
from tests.test_core_021_postgres import db,owner_case
from tests.test_core_020_b2_b3 import _c01_case
from tests.test_b07_service import Provider,runtime_kwargs
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),reason="Dedicated B07 DB")]
def setup(db):
    assert hasattr(infra,"PostgresGenerationStore"),"B07 attempt store missing"
    admin,runtime=db;row,token,owner=owner_case(admin)
    first=b06_service(PostgresCoreSessionStore(runtime)).execute("EVALUATE",row["request_id"],token,"start",
        CoreEvaluate(expected_version=0,case_input=_c01_case()))
    with admin.begin() as conn:
        conn.execute(text("UPDATE llm_generation_budget SET active=true WHERE budget_id='b07-approved-20261221'"))
        snap=conn.execute(text("SELECT snapshot FROM core_sessions WHERE request_id=:r"),{"r":row["request_id"]}).scalar_one()
    target=snap["state"]["evaluation"]["targets"][0]
    req=build_generation_request(owner_id=owner,case_id=first.result.case_id,origin_turn_id=first.result.assessment_id,
        target_id=target["target_id"],revision=first.result.revision,snapshot_hash=first.result.snapshot_hash,
        fact_ids=tuple(e["evidence_id"] for e in target["evidence"]),rule_ids=tuple(target["matched_rules"]),
        synthetic=True,now=datetime.now(timezone.utc))
    store=infra.PostgresGenerationStore(runtime,row["request_id"],sha256(token.encode()).hexdigest())
    return row,token,req,store
def test_success_replay_and_no_direct_table_access(db):
    row,token,req,store=setup(db);p=Provider()
    service=LlmExplanationService(p,store,enabled=True,authorize=store.authorized,**runtime_kwargs())
    a=service.explain(req);b=service.explain(req)
    assert a==b and a.generation_mode=="LLM_GROUNDED" and p.sends==p.counts==1
    with db[1].begin() as conn:
        with pytest.raises(DBAPIError):conn.execute(text("SELECT * FROM llm_generation_attempts"))
def test_concurrent_origin_reserves_only_one_send(db):
    row,token,req,store=setup(db);barrier=Barrier(2);p=Provider()
    def worker(i):
        engine=create_engine(db[1].url,hide_parameters=True)
        try:
            ledger=infra.PostgresGenerationStore(engine,row["request_id"],sha256(token.encode()).hexdigest())
            s=LlmExplanationService(p,ledger,enabled=True,authorize=ledger.authorized,**runtime_kwargs())
            barrier.wait(5);return s.explain(req)
        finally:engine.dispose()
    with ThreadPoolExecutor(max_workers=2) as ex:out=list(ex.map(worker,(0,1)))
    assert p.sends==p.counts==1 and any(x.generation_mode=="LLM_GROUNDED" for x in out)
def test_crash_after_sent_or_changed_prompt_never_retries(db):
    _,_,req,store=setup(db)
    from eng01.agent import build_llm_prompt
    h=sha256(build_llm_prompt(req).encode()).hexdigest()
    attempt=store.reserve_generation(req,h,"GEMINI","gemini-3.5-flash-lite",3300)
    assert store.claim_count(attempt.attempt_id,attempt.dispatch_token)
    assert store.mark_sent(attempt.attempt_id,attempt.dispatch_token)
    p=Provider();s=LlmExplanationService(p,store,enabled=True,authorize=store.authorized,**runtime_kwargs())
    assert s.explain(req).generation_mode=="DETERMINISTIC_FALLBACK" and p.counts==p.sends==0
    with pytest.raises(Exception):store.reserve_generation(req,"f"*64,"GEMINI","gemini-3.5-flash-lite",3300)
def test_revoked_owner_or_disabled_budget_zero_calls(db):
    row,token,req,store=setup(db);p=Provider()
    with db[0].begin() as conn:conn.execute(text("UPDATE llm_generation_budget SET active=false"))
    try:
        out=LlmExplanationService(p,store,enabled=True,authorize=store.authorized,**runtime_kwargs()).explain(req)
        assert out.generation_mode=="DETERMINISTIC_FALLBACK" and p.counts==0
    finally:
        with db[0].begin() as conn:conn.execute(text("UPDATE llm_generation_budget SET active=true"))
    with db[0].begin() as conn:conn.execute(text("UPDATE case_principals SET revoked=true WHERE principal_id=CAST(:o AS uuid)"),{"o":req.owner_id})
    assert not store.authorized(req)
def test_stale_or_cross_scope_does_not_reserve(db):
    _,_,req,store=setup(db)
    for change in ({"revision":req.revision+1},{"snapshot_hash":"other"},{"owner_id":"other"},{"target_id":"other"},{"fact_ids":("other",)}):
        p=Provider()
        out=LlmExplanationService(p,store,enabled=True,authorize=store.authorized,**runtime_kwargs()).explain(req.model_copy(update=change))
        assert out.generation_mode=="DETERMINISTIC_FALLBACK" and p.counts==p.sends==0

def test_postcommit_http_with_real_ledger_replays_without_mutating_core(db):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from eng01.interfaces.http.core_session import register_core_session
    row,token,_,_=setup(db);p=Provider()
    core=b06_service(PostgresCoreSessionStore(db[1]))
    def factory(request_id,credential):
        ledger=infra.PostgresGenerationStore(db[1],request_id,credential)
        return LlmExplanationService(p,ledger,enabled=True,authorize=ledger.authorized,**runtime_kwargs())
    core.explanation_factory=factory;core.explanation_data_grant=lambda case:True
    app=FastAPI();register_core_session(app,core);client=TestClient(app)
    url=f'/internal/v1/core/cases/{row["request_id"]}/session'
    headers={"Authorization":f"Bearer {token}"}
    original=client.get(url,headers=headers).json()
    body={"expected_version":original["state_version"],"target_id":original["result"]["targets"][0]["target_id"]}
    first=client.post(url+"/explanation",json=body,headers=headers)
    assert first.status_code==200 and first.json()["explanation"]["generation_mode"]=="LLM_GROUNDED"
    assert client.post(url+"/explanation",json=body,headers=headers).json()==first.json()
    assert p.sends==p.counts==1 and client.get(url,headers=headers).json()==original
    assert client.post(url+"/explanation",json={**body,"expected_version":999},headers=headers).status_code==409
    assert client.post(url+"/explanation",json=body,headers={"Authorization":"Bearer invalid"}).status_code==401

@pytest.mark.parametrize("resource",["case_principals","analysis_sources","core_sessions"])
def test_scope_lock_serializes_publish_with_revocation_or_core_change(db,resource):
    row,token,req,_=setup(db)
    queries={
        "case_principals":("UPDATE case_principals SET revoked=true WHERE principal_id=CAST(:key AS uuid)",req.owner_id),
        "analysis_sources":("UPDATE analysis_sources SET purged_at=clock_timestamp() WHERE request_id=:key",row["request_id"]),
        "core_sessions":("UPDATE core_sessions SET state_version=state_version+1 WHERE request_id=:key",row["request_id"])}
    # Scope validation and publish run in one transaction; no external I/O in this interval.
    with db[1].begin() as publishing:
        assert publishing.execute(text("SELECT public.eng01_llm_scope(:credential,:request,CAST(:scope AS jsonb))"),
            {"credential":sha256(token.encode()).hexdigest(),"request":row["request_id"],"scope":req.model_dump_json()}).scalar_one()
        with db[0].connect() as concurrent:
            concurrent.exec_driver_sql("SET LOCAL lock_timeout='100ms'")
            sql,key=queries[resource]
            with pytest.raises(DBAPIError) as blocked:
                concurrent.execute(text(sql),{"key":key})
            assert blocked.value.orig.sqlstate=="55P03"
            concurrent.rollback()
