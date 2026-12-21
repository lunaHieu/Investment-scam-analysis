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
