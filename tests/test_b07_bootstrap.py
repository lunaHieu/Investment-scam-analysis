"""Composition requires explicit opt-in and a server-side outbound grant."""
from types import SimpleNamespace
import pytest
from eng01 import bootstrap
from tests.test_core_021_service import Store
def settings(**kw):
    return SimpleNamespace(core_sessions=True,core_reference_plan=False,agent_knowledge_preview=False,
        agent_verification=False,llm_explanations=True,**kw)
def test_optin_requires_grant_and_factory(monkeypatch):
    monkeypatch.setattr(bootstrap,"Settings",lambda:settings())
    with pytest.raises(ValueError,match="LLM"):bootstrap.create_application()
def test_optin_factory_is_composed_but_never_called_during_startup(monkeypatch):
    monkeypatch.setattr(bootstrap,"Settings",lambda:settings())
    monkeypatch.setattr(bootstrap,"make_core_session_store",lambda s:Store())
    called=[]
    def factory(*args):called.append(args);raise AssertionError()
    app=bootstrap.create_application(llm_explanation_factory=factory,llm_data_grant=lambda c:False)
    assert app and not called

def test_server_factory_shares_runtime_across_request_services():
    from eng01.application import make_llm_explanation_factory
    from tests.test_b07_service import Provider,Ledger
    def ledger_factory(*args):
        ledger=Ledger();ledger.authorized=lambda r:True;return ledger
    factory=make_llm_explanation_factory(Provider(),ledger_factory,profile_id='primary')
    try:
        a=factory('a','credential');b=factory('b','credential')
        assert a.provider_gate is b.provider_gate and a.provider_executor is b.provider_executor
        assert a.ledger is not b.ledger
    finally:factory.provider_executor.shutdown()
