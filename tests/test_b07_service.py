"""LLM orchestration reserves before outbound; fallback never changes CORE."""
import pytest
import eng01.application as app
from eng01.contracts import GenerationResponse,GroundedExplanationDraft,GenerationAttempt
from tests.test_b07_grounding import request,draft,NOW
from eng01.application.provider_execution import ProviderExecutionPool
from eng01.application.provider_resilience import ProviderGate
TEST_PROVIDER_POOL=ProviderExecutionPool()
def runtime_kwargs(**kw):
    return dict(provider_gate=kw.get('provider_gate') or ProviderGate(clock=kw.get('clock',__import__('time').monotonic)),
        provider_executor=kw.get('provider_executor') or TEST_PROVIDER_POOL,provider_profile_id=kw.get('provider_profile_id','test'))
class Provider:
    provider="GEMINI";model="gemini-3.5-flash-lite";reserve_microusd=3300
    def __init__(self,status="OK"):self.counts=0;self.sends=0;self.status=status
    def count_tokens(self,req,*,timeout_s):self.counts+=1;return 100
    def generate(self,req,*,idempotency_key,timeout_s):
        self.sends+=1
        return GenerationResponse(status=self.status,draft=GroundedExplanationDraft.model_validate(draft(req)) if self.status=="OK" else None)
class Ledger:
    def __init__(self):self.saved=None;self.result=None;self.sent=0
    def reserve_generation(self,request,prompt_hash,provider,model,reserve_microusd,**kw):
        if self.saved:
            return GenerationAttempt(attempt_id="id",status="SUCCEEDED" if self.result else "SENT_UNCONFIRMED",replay=True,result=self.result)
        self.saved=(request,prompt_hash)
        return GenerationAttempt(attempt_id="id",dispatch_token="lease",status="RESERVED")
    def claim_count(self,attempt_id,dispatch_token):return True
    def mark_sent(self,attempt_id,dispatch_token):self.sent+=1;return self.sent==1
    def complete(self,attempt_id,dispatch_token,status,result,usage):
        self.result=result;return True
    def lookup_generation(self,req,h,provider,model):
        if self.saved:
            if self.saved!=(req,h):raise RuntimeError('CONFLICT')
            return GenerationAttempt(attempt_id='id',status='SUCCEEDED' if self.result else 'SENT_UNCONFIRMED',replay=True,result=self.result)
        return None
def service(provider=None,ledger=None,**kw):
    assert hasattr(app,"LlmExplanationService"),"B07 orchestration missing"
    kw.setdefault("authorize",lambda request:True)
    for key,value in runtime_kwargs(**kw).items():kw.setdefault(key,value)
    return app.LlmExplanationService(provider or Provider(),ledger or Ledger(),now=lambda:NOW,**kw)
@pytest.mark.parametrize("flag,value",[("enabled",False),("include_explanation",False),("caller_mode","MFI"),
    ("decision_status","ABSTAINED"),("processing_status","INCONCLUSIVE"),("risk_maturity","PROVISIONAL"),("kn_hit",True)])
def test_zero_send_branches(flag,value):
    p=Provider();s=service(provider=p,enabled=True)
    out=s.explain(request(),**{flag:value})
    assert out.generation_mode!="LLM_GROUNDED" and p.sends==p.counts==0
def test_success_and_replay_do_not_regenerate():
    p=Provider();l=Ledger();s=service(p,l,enabled=True)
    out=s.explain(request());assert out.generation_mode=="LLM_GROUNDED"
    assert s.explain(request())==out and p.sends==1 and p.counts==1 and l.sent==1
@pytest.mark.parametrize("status",["REFUSED","ERROR","TIMEOUT"])
def test_provider_failure_has_no_repair_or_second_provider(status):
    p=Provider(status);s=service(provider=p,enabled=True)
    out=s.explain(request())
    assert out.generation_mode=="DETERMINISTIC_FALLBACK" and p.sends==1
def test_expired_or_revoked_zero_io():
    p=Provider();s=service(provider=p,enabled=True,authorize=lambda r:False)
    assert s.explain(request()).generation_mode=="DETERMINISTIC_FALLBACK" and not p.counts
def test_invalid_draft_does_not_publish():
    p=Provider()
    p.generate=lambda req,**kw:GenerationResponse(status="OK",draft=None)
    assert service(provider=p,enabled=True).explain(request()).generation_mode=="DETERMINISTIC_FALLBACK"
