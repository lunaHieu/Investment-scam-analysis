from threading import Event
from time import monotonic
import pytest
from eng01.application import LlmExplanationService,ProviderGate,ResiliencePolicy
from eng01.application.provider_execution import ProviderExecutionPool
from eng01.contracts import GenerationAttempt,GenerationResponse
from tests.test_b07_service import Provider,Ledger,NOW
from tests.test_b07_grounding import request
class LookupLedger(Ledger):
    def lookup_generation(self,req,h,provider,model):
        if self.saved:
            if self.saved!=(req,h):raise RuntimeError('CONFLICT')
            return GenerationAttempt(attempt_id='id',status='SUCCEEDED' if self.result else 'SENT_UNCONFIRMED',replay=True,result=self.result)
        return None
POOL=ProviderExecutionPool()
def make(p=None,l=None,g=None,**kw):
    return LlmExplanationService(p or Provider(),l or LookupLedger(),enabled=True,authorize=lambda r:True,
        now=lambda:NOW,provider_gate=g or ProviderGate(),provider_executor=POOL,provider_profile_id='test',**kw)
def test_open_gate_does_not_hide_replay_or_reserve_new_attempt():
    p=Provider();ledger=LookupLedger();s=make(p,ledger)
    first=s.explain(request());assert first.generation_mode=='LLM_GROUNDED'
    s.provider_gate.complete(s.provider_gate.acquire(s.provider_key),'TRANSIENT',http_status=429)
    assert s.explain(request())==first and p.sends==p.counts==1
    new=LookupLedger();blocked=make(p,new,s.provider_gate)
    assert blocked.explain(request()).generation_mode=='DETERMINISTIC_FALLBACK'
    assert p.sends==p.counts==1 and new.saved is None and blocked.last_reason=='BREAKER_OPEN'
def test_count_success_does_not_reset_whole_turn_failures():
    class Unavailable(Provider):
        def generate(self,*a,**kw):self.sends+=1;return GenerationResponse(status='ERROR',error_code='HTTP_503')
    g=ProviderGate();key=('GEMINI','gemini-3.5-flash-lite','test');g.complete(g.acquire(key),'HEALTHY')
    p=Unavailable();make(p,g=g).explain(request());assert g.state(key)=='CLOSED'
    make(p,g=g).explain(request());assert g.state(key)=='OPEN' and p.sends==p.counts==2
def test_insufficient_budget_before_reserve_has_zero_outbound():
    p=Provider();l=LookupLedger();s=make(p,l)
    assert s.explain(request(),timeout_s=.7).generation_mode=='DETERMINISTIC_FALLBACK'
    assert s.last_reason=='INSUFFICIENT_BUDGET' and p.sends==p.counts==0 and l.saved is None
def test_timed_out_generation_cannot_release_slot_or_close_circuit_early():
    release=Event();done=Event();pool=ProviderExecutionPool()
    class Blocked(Provider):
        def generate(self,*a,**kw):
            release.wait(2)
            try:return super().generate(*a,**kw)
            finally:done.set()
    policy=ResiliencePolicy(finalization_reserve_s=.02,count_timeout_s=.04,min_provider_window_s=.01)
    gate=ProviderGate(policy);p=Blocked()
    s=LlmExplanationService(p,LookupLedger(),enabled=True,authorize=lambda r:True,now=lambda:NOW,
        provider_gate=gate,provider_executor=pool,provider_profile_id='test')
    before=monotonic()
    try:
        out=s.explain(request(),timeout_s=.15)
        assert monotonic()-before<.5 and out.generation_mode=='DETERMINISTIC_FALLBACK'
        assert s.last_reason=='GENERATE_TIMEOUT' and pool.active_leases==1 and gate.state(s.provider_key)=='OPEN'
        release.set();assert done.wait(1)
    finally:release.set();pool.shutdown()
    assert gate.state(s.provider_key)=='OPEN' and pool.active_leases==0

def test_reserved_tail_is_available_to_authorization_and_publish_not_provider():
    class Clock:
        value=0.
        def __call__(self):return self.value
    c=Clock();authorizations=[]
    class P(Provider):
        def count_tokens(self,*a,**kw):c.value+=.1;return super().count_tokens(*a,**kw)
        def generate(self,*a,**kw):
            assert kw['timeout_s']<=2.7+.0001
            c.value+=2.65;return super().generate(*a,**kw)
    class L(LookupLedger):
        def complete(self,*a,**kw):c.value+=.1;return super().complete(*a,**kw)
    def authorize(req):
        authorizations.append(True)
        if len(authorizations)==3:c.value+=.1
        return True
    s=LlmExplanationService(P(),L(),enabled=True,authorize=authorize,now=lambda:NOW,clock=c,
        provider_gate=ProviderGate(clock=c),provider_executor=POOL,provider_profile_id='test')
    assert s.explain(request()).generation_mode=='LLM_GROUNDED' and c.value<3

@pytest.mark.parametrize('slow_phase', ['claim_count', 'mark_sent'])
def test_provider_window_is_rechecked_after_slow_durable_transition(slow_phase):
    class Clock:
        value=0.
        def __call__(self):return self.value
    c=Clock();p=Provider()
    class SlowLedger(LookupLedger):
        def claim_count(self,*args):
            if slow_phase=='claim_count':c.value=2.3
            return super().claim_count(*args)
        def mark_sent(self,*args):
            if slow_phase=='mark_sent':c.value=2.3
            return super().mark_sent(*args)
    s=make(p,SlowLedger(),clock=c)
    out=s.explain(request())
    assert out.generation_mode=='DETERMINISTIC_FALLBACK'
    assert s.last_reason=='INSUFFICIENT_BUDGET'
    assert p.sends==0 and p.counts==(0 if slow_phase=='claim_count' else 1)
    assert s.provider_gate.state(s.provider_key)=='HALF_OPEN'
