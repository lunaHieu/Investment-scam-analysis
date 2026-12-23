"""Structured LLM explanation never becomes CORE decision input."""
from eng01.application import b06_session
import eng01.application as app
from tests.test_b07_service import Provider,Ledger,service
from tests.test_core_020_b2_b3 import _c01_case
def test_core_adapter_returns_four_fields_and_preserves_score():
    assert hasattr(app,"CoreLlmExplanationPort"),"B07 CORE adapter missing"
    s=b06_session("c-c01","owner");p=Provider();ledger=Ledger()
    s.explanation_port=app.CoreLlmExplanationPort(service(p,ledger,enabled=True),s,data_grant=lambda c:True)
    r=s.evaluate_case(_c01_case(),owner_id="owner");t=r.targets[0]
    assert t.rb_score==85 and t.risk_level=="HIGH" and t.processing_status=="COMPLETED"
    assert t.explanation and not t.explanation_fallback_used and p.sends==1
def test_no_data_consent_uses_template_no_sends():
    assert hasattr(app,"CoreLlmExplanationPort")
    s=b06_session("c-c01","owner");p=Provider()
    s.explanation_port=app.CoreLlmExplanationPort(service(provider=p,enabled=True),s,data_grant=lambda c:False)
    r=s.evaluate_case(_c01_case(),owner_id="owner")
    assert r.targets[0].explanation_fallback_used and p.sends==p.counts==0
