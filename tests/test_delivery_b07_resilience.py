"""Frozen author-defined faults. No live provider or independent quality claim."""
import copy,json
from pathlib import Path
from hashlib import sha256
from threading import Lock,Event
from concurrent.futures import ThreadPoolExecutor
import pytest
from eng01.application import ProviderGate,ResiliencePolicy,LlmExplanationService,b06_service,CoreMissing,CoreConflict,CoreUnavailable
from eng01.application.provider_execution import ProviderExecutionPool
from eng01.application.provider_resilience import GateRejection,classify_provider_failure
from eng01.application.llm_explanation import bounded
from eng01.agent import build_llm_prompt
from eng01.contracts import CoreEvaluate,CoreExplain,GenerationResponse,GroundedExplanationDraft
from tests.test_b07_grounding import request,draft,NOW
from tests.test_b07_service import Provider,Ledger,service
from tests.test_provider_resilience import Clock,KEY,ready
from tests.test_core_021_service import Store
from tests.test_core_020_b2_b3 import _c01_case
ROOT=Path(__file__).resolve().parents[1]
FIX=ROOT/'tests/fixtures/delivery_b07_resilience'
RAW=(FIX/'confirmation.json').read_text('utf8').replace('\r\n','\n')
CASES=json.loads(RAW)['cases']

def core_fixture(p=None):
    store=Store();core=b06_service(store);ledger=Ledger();provider=p or Provider()
    core.explanation_factory=lambda *args:service(provider,ledger,enabled=True)
    core.explanation_data_grant=lambda c:True
    receipt=core.execute('EVALUATE','req','token','start',CoreEvaluate(expected_version=0,case_input=_c01_case()))
    body=CoreExplain(expected_version=1,target_id=receipt.result.targets[0].target_id)
    return core,store,receipt,body

def run_case(case):
    f,n=case['family'],case['scenario']
    if f=='deadline':
        p=Provider();l=Ledger()
        if n=='normal':return 'DIRECT' if service(p,l,enabled=True).explain(request()).generation_mode=='LLM_GROUNDED' else 'FAIL'
        if n in ('count_timeout','generate_timeout'):
            def expired(*args,**kw):raise TimeoutError()
            if n=='count_timeout':p.count_tokens=expired
            else:p.generate=expired
            s=service(p,l,enabled=True);s.explain(request());return s.last_reason
        if n=='insufficient_before':
            s=service(p,l,enabled=True);s.explain(request(),timeout_s=.7)
            assert l.saved is None and p.sends==p.counts==0
            return s.last_reason
        c=Clock();calls=[]
        class L(Ledger):
            def reserve_generation(self,*a,**kw):c.advance(1.8);return super().reserve_generation(*a,**kw)
        def count(*a,**kw):p.counts+=1;c.advance(.3);return 100
        def authorize(r):
            calls.append(1)
            if len(calls)==2:c.advance(.2)
            return True
        p.count_tokens=count;s=service(p,L(),enabled=True,clock=c,authorize=authorize)
        s.explain(request());assert p.counts==1 and p.sends==0
        return s.last_reason
    if f=='breaker':
        if n=='cold_probe':
            g=ProviderGate();g.acquire(KEY);second=g.acquire(KEY)
            return second.reason if isinstance(second,GateRejection) else 'FAIL'
        g,c=ready()
        if n=='two_failures':
            for _ in range(2):g.complete(g.acquire(KEY),'TRANSIENT')
        if n=='window_reset':
            g.complete(g.acquire(KEY),'TRANSIENT');c.advance(31);g.complete(g.acquire(KEY),'TRANSIENT')
        if n in ('cooldown','probe_healthy'):
            g.complete(g.acquire(KEY),'TRANSIENT',http_status=429);c.advance(30);permit=g.acquire(KEY)
            if n=='probe_healthy':g.complete(permit,'HEALTHY')
        return g.state(KEY)
    if f=='errors':
        if n=='http503':return classify_provider_failure('HTTP_503')[0]
        g,c=ready()
        if n=='http429':g.complete(g.acquire(KEY),'TRANSIENT',http_status=429)
        elif n=='retry_long':g.complete(g.acquire(KEY),'TRANSIENT',http_status=503,retry_after_s=86401)
        else:g.complete(g.acquire(KEY),classify_provider_failure('HTTP_401' if n=='credentials' else 'TLS_ERROR')[0])
        return g.state(KEY)
    if f=='resources':
        pool=ProviderExecutionPool();release=Event();leases=[]
        try:
            if n=='close_once':
                old=pool.acquire();old.close();old.close();a=pool.acquire();b=pool.acquire()
                assert a and b and pool.acquire() is None;a.close();b.close();return 'CAPACITY_TWO'
            count=1 if n=='late_hold' else 2
            for _ in range(count):
                lease=pool.acquire();leases.append(lease)
                if n!='limit':
                    with pytest.raises(TimeoutError):lease.run(lambda:release.wait(1),.02)
                    lease.close()
            if n=='late_hold':return 'SLOT_HELD' if pool.active_leases==1 else 'FAIL'
            if n=='control_free':return 'CONTROL_AVAILABLE' if bounded(lambda:True,.1) else 'FAIL'
            return 'BUSY' if pool.acquire() is None else 'FAIL'
        finally:
            release.set()
            for lease in leases:lease.close()
            pool.shutdown()
    if f=='replay':
        p=Provider();l=Ledger();s=service(p,l,enabled=True);req=request()
        if n=='pending':
            l.saved=(req,sha256(build_llm_prompt(req).encode()).hexdigest())
            s.explain(req);return 'NO_SEND' if p.sends==p.counts==0 else 'FAIL'
        if n=='concurrent':
            class SafeLedger(Ledger):
                def __init__(self):super().__init__();self.lock=Lock()
                def reserve_generation(self,*a,**kw):
                    with self.lock:return super().reserve_generation(*a,**kw)
            l=SafeLedger();g=ProviderGate();key=(p.provider,p.model,'test');g.complete(g.acquire(key),'HEALTHY')
            with ThreadPoolExecutor(max_workers=2) as ex:
                outputs=list(ex.map(lambda _:service(p,l,enabled=True,provider_gate=g).explain(req),range(2)))
            return 'SEND_ONCE' if p.sends==p.counts==1 and any(o.generation_mode=='LLM_GROUNDED' for o in outputs) else 'FAIL'
        first=s.explain(req)
        if n=='open_cache':s.provider_gate.complete(s.provider_gate.acquire(s.provider_key),'TRANSIENT',http_status=429)
        if n=='budget_inactive':
            def unavailable(*a,**kw):raise RuntimeError('Budget disabled')
            l.reserve_generation=unavailable
        if n=='config_conflict':
            out=s.explain(req.model_copy(update={'snapshot_hash':'changed'}))
            return 'CONFLICT' if out.generation_mode=='DETERMINISTIC_FALLBACK' and p.sends==1 else 'FAIL'
        return 'DIRECT' if s.explain(req)==first and p.sends==p.counts==1 else 'FAIL'
    if f=='publish':
        p=Provider();allowed=[True];original=p.generate
        if n in ('stale','revoked'):
            def generate(*a,**kw):
                out=original(*a,**kw);allowed[0]=False;return out
            p.generate=generate
        if n=='invalid':
            data=draft(request());data['sections'][0]['claims'][0]['variant_id']='unsupported'
            p.generate=lambda *a,**kw:GenerationResponse(status='OK',draft=GroundedExplanationDraft.model_validate(data))
        if n=='risk_unchanged':
            core,store,receipt,body=core_fixture(Provider('ERROR'));core.explain('req','token',body)
            return 'CORE_UNCHANGED' if core.execute('READ','req','token')==receipt else 'FAIL'
        if n=='late':
            release=Event();pool=ProviderExecutionPool()
            def generate(*a,**kw):release.wait(1);return original(*a,**kw)
            p.generate=generate
            gate=ProviderGate(ResiliencePolicy(finalization_reserve_s=.01,count_timeout_s=.02,min_provider_window_s=.005))
            s=service(p,enabled=True,provider_gate=gate,provider_executor=pool)
            try:out=s.explain(request(),timeout_s=.06)
            finally:release.set();pool.shutdown()
        else:out=service(p,enabled=True,authorize=lambda r:allowed[0]).explain(request())
        return 'NO_PUBLISH' if out.generation_mode=='DETERMINISTIC_FALLBACK' else 'FAIL'
    if f=='endpoint':
        if n=='kn_hit':return service(enabled=True).explain(request(),kn_hit=True).generation_mode
        core,store,receipt,body=core_fixture()
        if n=='include_off':return core.explain('req','token',body.model_copy(update={'include_explanation':False})).explanation.generation_mode
        if n=='storage':
            def load(*a,**kw):raise CoreUnavailable()
            store.load=load
        try:
            core.explain('req','other' if n=='foreign' else 'token',body.model_copy(update={'expected_version':99}) if n=='stale_version' else body)
        except CoreMissing:return 'NOT_FOUND'
        except CoreConflict:return 'CONFLICT'
        except CoreUnavailable:return 'UNAVAILABLE'
        return 'FAIL'
    if f=='audit':
        if n=='open_no_reserve':
            p=Provider();l=Ledger();s=service(p,l,enabled=True)
            s.provider_gate.complete(s.provider_gate.acquire(s.provider_key),'TRANSIENT')
            s.explain(request());return 'NO_RESERVE' if l.saved is None and p.sends==p.counts==0 else 'FAIL'
        if n=='unknown_usage':
            class Capture(Ledger):
                def complete(self,i,t,status,result,usage):self.usage=usage;return super().complete(i,t,status,result,usage)
            l=Capture();service(Provider('TIMEOUT'),l,enabled=True).explain(request())
            return 'UNKNOWN' if l.usage.get('input_tokens') is None and l.usage.get('output_tokens') is None else 'FAIL'
        if n=='metadata_safe':
            out=GenerationResponse(status='ERROR',request_id='Bearer secret\nprivate@example.com',model_version='private@example.com')
            return 'REDACTED' if out.request_id is None and out.model_version is None else 'FAIL'
        if n=='reset_epoch':
            g,c=ready();old=g.acquire(KEY);g.reset(KEY);g.complete(old,'CONFIG_ERROR');return g.state(KEY)
        from eng01.infrastructure.config import Settings
        from eng01.infrastructure.fin_url_extractor import FinUrlExtractor
        return 'OFF' if not Settings(_env_file=None).llm_explanations and not any(r.enabled for r in FinUrlExtractor().readiness) else 'FAIL'
    raise AssertionError('Unmapped frozen case')

@pytest.mark.parametrize('case',CASES,ids=[c['id'] for c in CASES])
def test_frozen_resilience_case(case):
    lock=json.loads((FIX/'lock.json').read_text('utf8'))
    assert sha256(RAW.encode()).hexdigest()==lock['gold_sha256_lf']
    assert run_case(case)==case['expected']
