"""Timing is observational, private-data-free, and bounded by the same deadline."""
import copy,json
from threading import Event
from time import monotonic
from tests.test_b07_grounding import request
from eng01.application import ProviderGate,ResiliencePolicy
from tests.test_b07_service import Provider,Ledger,service

def test_phase_trace_attributes_count_and_generate_without_private_values():
    class Clock:
        value=0.0
        def __call__(self):return self.value
        def advance(self,seconds):self.value+=seconds
    clock=Clock()
    class MeasuredProvider(Provider):
        def count_tokens(self,*args,**kw):clock.advance(.4);return super().count_tokens(*args,**kw)
        def generate(self,*args,**kw):clock.advance(1.5);return super().generate(*args,**kw)
    s=service(MeasuredProvider(),Ledger(),enabled=True,clock=clock)
    result=s.explain(request())
    assert result.generation_mode=='LLM_GROUNDED'
    phases={r['phase']:r for r in s.last_timings}
    assert abs(phases['token_count']['elapsed_ms']-400)<.001
    assert abs(phases['generate']['elapsed_ms']-1500)<.001
    assert {'authorize_initial','reserve','count_lease','authorize_send','mark_sent','authorize_publish','validate_render','publish'}<=set(phases)
    assert phases['generate']['budget_before_ms']<phases['token_count']['budget_before_ms']
    assert not any(value in json.dumps(s.last_timings) for value in ('secret-account','private-fact','owner','case'))

def test_timeout_phase_is_retained_and_late_worker_cannot_change_trace():
    release=Event();done=Event()
    class BlockedProvider(Provider):
        def generate(self,*args,**kw):
            release.wait(2)
            try:return super().generate(*args,**kw)
            finally:done.set()
    p=BlockedProvider();ledger=Ledger();s=service(p,ledger,enabled=True,
        provider_gate=ProviderGate(ResiliencePolicy(finalization_reserve_s=.02,count_timeout_s=.05,min_provider_window_s=.01)))
    begin=monotonic()
    try:
        result=s.explain(request(),timeout_s=.15)
        assert monotonic()-begin<.8 and result.generation_mode=='DETERMINISTIC_FALLBACK'
        trace=copy.deepcopy(s.last_timings)
        assert any(r['phase']=='generate' and r['outcome']=='TIMEOUT' for r in trace)
        assert not any(r['phase']=='publish' for r in trace)
        release.set();assert done.wait(1)
        assert s.last_timings==trace
    finally:release.set()

def test_no_send_and_replay_traces_do_not_reuse_prior_generate_phase():
    s=service(enabled=True)
    assert s.explain(request()).generation_mode=='LLM_GROUNDED'
    first=copy.deepcopy(s.last_timings)
    assert any(r['phase']=='generate' for r in first)
    s.explain(request())
    assert not any(r['phase'] in ('token_count','generate') for r in s.last_timings)
    s.explain(request(),enabled=False)
    assert s.last_timings==[]
