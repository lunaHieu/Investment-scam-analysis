"""Isolated DB only: replay lookup never creates a lease or reservation."""
import os
import pytest
from hashlib import sha256
from sqlalchemy import text,create_engine
from alembic import command
from alembic.config import Config
from eng01.agent import build_llm_prompt
from eng01.application import LlmExplanationService,make_llm_explanation_factory
from eng01.infrastructure.config import Settings
from eng01.infrastructure.postgres import check_database
from tests.test_core_021_postgres import db
from tests.test_b07_postgres import setup
from tests.test_b07_service import Provider,runtime_kwargs
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated resilience DB only')]
def digest(req):return sha256(build_llm_prompt(req).encode()).hexdigest()
def lookup(store,req,h=None):return store.lookup_generation(req,h or digest(req),'GEMINI','gemini-3.5-flash-lite')
def counters(admin):
    with admin.connect() as c:return tuple(c.execute(text("SELECT reserved_attempts,reserved_microusd FROM llm_generation_budget")).one())
def test_missing_lookup_is_read_only_and_has_no_dispatch_token(db):
    _,_,req,store=setup(db);before=counters(db[0])
    assert lookup(store,req) is None and counters(db[0])==before
    lease=store.reserve_generation(req,digest(req),'GEMINI','gemini-3.5-flash-lite',3300)
    found=lookup(store,req)
    assert found.replay and found.attempt_id==lease.attempt_id and found.dispatch_token is None
def test_lookup_success_works_with_budget_disabled(db):
    _,_,req,store=setup(db);p=Provider()
    factory=make_llm_explanation_factory(p,lambda request_id,credential:store,profile_id='postgres-test')
    service=factory('already-bound-request','already-bound-credential')
    out=service.explain(req)
    assert out.generation_mode=='LLM_GROUNDED'
    gate=factory.provider_gate
    gate.complete(gate.acquire(service.provider_key),'TRANSIENT',http_status=429)
    before=counters(db[0])
    with db[0].begin() as c:c.execute(text('UPDATE llm_generation_budget SET active=false'))
    try:
        found=lookup(store,req)
        assert found.status=='SUCCEEDED' and found.result['generation_mode']=='LLM_GROUNDED' and found.dispatch_token is None
        assert factory('already-bound-request','already-bound-credential').explain(req)==out
        assert p.counts==p.sends==1 and counters(db[0])==before and gate.state(service.provider_key)=='OPEN'
    finally:
        with db[0].begin() as c:c.execute(text('UPDATE llm_generation_budget SET active=true'))
        factory.provider_executor.shutdown()
def test_lookup_conflict_and_foreign_scope_never_become_missing(db):
    _,_,req,store=setup(db)
    store.reserve_generation(req,digest(req),'GEMINI','gemini-3.5-flash-lite',3300)
    with pytest.raises(RuntimeError):lookup(store,req,'f'*64)
    with pytest.raises(RuntimeError):lookup(store,req.model_copy(update={'owner_id':'other'}))
def test_pending_expired_lookup_does_not_reissue_dispatch(db):
    _,_,req,store=setup(db);lease=store.reserve_generation(req,digest(req),'GEMINI','gemini-3.5-flash-lite',3300)
    assert store.claim_count(lease.attempt_id,lease.dispatch_token) and store.mark_sent(lease.attempt_id,lease.dispatch_token)
    with db[0].begin() as c:c.execute(text("UPDATE llm_generation_attempts SET deadline_at=clock_timestamp()-interval '1 second' WHERE attempt_id=CAST(:i AS uuid)"),{'i':lease.attempt_id})
    before=counters(db[0]);found=lookup(store,req)
    assert found.status=='SENT_UNCONFIRMED' and found.dispatch_token is None and counters(db[0])==before
def test_upgrade_downgrade_and_missing_function_readiness(db):
    u=db[1].url
    kwargs=dict(_env_file=None,db_host=u.host,db_port=u.port,db_name=u.database,db_user=u.username,db_password=u.password,core_sessions=True)
    assert check_database(Settings(**kwargs,llm_explanations=True))['ready']
    migration=create_engine(db[0].url.set(username='eng01_migrator'),hide_parameters=True)
    cfg=Config('alembic.ini')
    try:
        with migration.begin() as c:cfg.attributes['connection']=c;command.downgrade(cfg,'0014_llm_generation')
        assert not check_database(Settings(**kwargs,llm_explanations=True))['ready']
        # B08's composed CORE also requires its persisted runtime binding.
        assert not check_database(Settings(**kwargs,llm_explanations=False))['ready']
    finally:
        with migration.begin() as c:cfg.attributes['connection']=c;command.upgrade(cfg,'head')
        migration.dispose()
    with db[0].begin() as c:c.execute(text('ALTER FUNCTION eng01_llm_lookup(TEXT,TEXT,JSONB,TEXT,TEXT,TEXT) RENAME TO temporarily_missing_lookup'))
    try:assert not check_database(Settings(**kwargs,llm_explanations=True))['ready']
    finally:
        with db[0].begin() as c:c.execute(text('ALTER FUNCTION temporarily_missing_lookup(TEXT,TEXT,JSONB,TEXT,TEXT,TEXT) RENAME TO eng01_llm_lookup'))
