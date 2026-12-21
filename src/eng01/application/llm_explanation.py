"""Bounded one-shot orchestration; infrastructure owns provider/DB IO."""
from concurrent.futures import ThreadPoolExecutor,TimeoutError as FutureTimeout
from datetime import datetime,timezone,timedelta
from hashlib import sha256
from threading import BoundedSemaphore
from time import monotonic
from eng01.contracts import Explanation,GenerationResponse
from eng01.agent import build_llm_prompt,validate_grounded_draft,render_grounded_explanation,validate_grounded_output
from .llm_ports import LanguageModelProvider,ProviderCallFailure
from .provider_resilience import GateRejection,classify_provider_failure
import re
_POOL=ThreadPoolExecutor(max_workers=2,thread_name_prefix="eng01-llm")
_SLOTS=BoundedSemaphore(2)

class _InsufficientProviderWindow(Exception):pass
def fallback(mode="DETERMINISTIC_FALLBACK"):
    return Explanation(generation_mode=mode,suspected_pattern=None if mode=="SKIPPED" else
        "Phần diễn giải bổ sung hiện chưa sẵn sàng.",
        verification_checklist=() if mode=="SKIPPED" else ("Bạn vẫn có thể xem kết quả và bằng chứng đã có.",))
def bounded(call,seconds):
    if seconds<=0 or not _SLOTS.acquire(blocking=False):raise TimeoutError("No execution budget")
    try:future=_POOL.submit(call)
    except Exception:
        _SLOTS.release();raise
    future.add_done_callback(lambda f:_SLOTS.release())
    try:return future.result(timeout=seconds)
    except FutureTimeout:
        future.cancel()
        raise TimeoutError("Caller deadline; provider may still run") from None
class LlmExplanationService:
    def __init__(self,provider:LanguageModelProvider,ledger,*,enabled=False,authorize=None,now=None,clock=monotonic,
                 provider_gate=None,provider_executor=None,provider_profile_id=None):
        if enabled and (provider_gate is None or provider_executor is None or not isinstance(provider_profile_id,str)
                        or not re.fullmatch(r'[A-Za-z0-9_-]{1,40}',provider_profile_id)):
            raise ValueError('Enabled LLM requires shared gate, executor and server profile alias')
        self.provider,self.ledger=provider,ledger
        self.provider_gate,self.provider_executor=provider_gate,provider_executor
        self.provider_key=(provider.provider,provider.model,provider_profile_id)
        self.enabled=enabled;self.authorize=authorize or (lambda request:False)
        self.now=now or (lambda:datetime.now(timezone.utc));self.clock=clock
        self.last_reason="NOT_RUN"
        self.last_timings=[]
    def explain(self,request,*,enabled=True,include_explanation=True,caller_mode="WORKBENCH",
                decision_status=None,processing_status="COMPLETED",risk_maturity="FINAL",kn_hit=False,timeout_s=3.0):
        trace=[];self.last_timings=trace
        if not 0<timeout_s<=3:
            self.last_reason="TIMEOUT";return fallback()
        start=self.clock();deadline=start+timeout_s
        deadline_at=self.now()+timedelta(seconds=timeout_s)
        tail=self.provider_gate.policy.finalization_reserve_s if self.provider_gate else .2
        phase_name=None;io_started=set()
        def remaining(final=False):
            value=deadline-self.clock()-(0 if final else tail)
            if value<=0:raise TimeoutError("Explanation deadline")
            return value
        def timed(phase,call,*,io=True,provider_io=False,cap=None,final=False):
            nonlocal phase_name
            phase_name=phase;began=self.clock();budget=max(0,deadline-began-(0 if final else tail));outcome='OK'
            try:
                seconds=remaining(final)
                if cap is not None:seconds=min(seconds,cap)
                if provider_io:
                    def dispatch():
                        available=remaining(final)
                        if available<self.provider_gate.policy.min_provider_window_s:
                            raise _InsufficientProviderWindow()
                        actual=min(seconds,available)
                        io_started.add(phase)
                        return call(actual)
                    return execution.run(dispatch,seconds)
                return bounded(call,seconds) if io else call()
            except TimeoutError:
                outcome='TIMEOUT' if budget>0 else 'DEADLINE_EXHAUSTED';raise
            except Exception:
                outcome='ERROR';raise
            finally:
                ended=self.clock()
                trace.append({'phase':phase,'start_ms':(began-start)*1000,'elapsed_ms':max(0,ended-began)*1000,
                    'budget_before_ms':budget*1000,'budget_after_ms':max(0,deadline-ended)*1000,'outcome':outcome})
        def finish(status,result,usage=None):
            return timed('publish' if status=='SUCCEEDED' else 'fallback_publish',
                lambda:self.ledger.complete(attempt.attempt_id,attempt.dispatch_token,status,
                result.model_dump(mode="json"),usage or {}),final=True)
        if not include_explanation:
            self.last_reason="EXPLANATION_DISABLED";return fallback("SKIPPED")
        if kn_hit:
            self.last_reason="KN_CACHE_HIT";return fallback("KN_CACHE_HIT")
        if (not self.enabled or not enabled or caller_mode not in ("WORKBENCH","BENCHMARK")
            or decision_status=="ABSTAINED" or processing_status!="COMPLETED" or risk_maturity!="FINAL"):
            self.last_reason="INELIGIBLE";return fallback()
        attempt=None;sent=False;response=None;usage={};permit=None;execution=None
        observation='NOT_STARTED';http_status=None;retry_after=None
        def replay(item):
            self.last_reason='REPLAY'
            return Explanation.model_validate(item.result) if item.result is not None else fallback()
        def enough_window():
            if remaining()<self.provider_gate.policy.min_provider_window_s:
                self.last_reason='INSUFFICIENT_BUDGET';return False
            return True
        try:
            if not timed('authorize_initial',lambda:self.authorize(request)) or self.now()>=request.valid_until:
                self.last_reason="SCOPE_OR_RIGHTS_DENIED";return fallback()
            digest=timed('prompt_hash',lambda:sha256(build_llm_prompt(request).encode()).hexdigest(),io=False)
            existing=timed('lookup',lambda:self.ledger.lookup_generation(request,digest,self.provider.provider,self.provider.model))
            if existing is not None:return replay(existing)
            if not enough_window():return fallback()
            admitted=self.provider_gate.acquire(self.provider_key)
            if isinstance(admitted,GateRejection):
                self.last_reason='CONFIG_BLOCKED' if admitted.reason=='CONFIG_BLOCKED' else 'BREAKER_OPEN'
                return fallback()
            permit=admitted;execution=self.provider_executor.acquire()
            if execution is None:self.last_reason='PROVIDER_BUSY';return fallback()
            attempt=timed('reserve',lambda:self.ledger.reserve_generation(request,digest,self.provider.provider,self.provider.model,
                                                   self.provider.reserve_microusd,deadline_at=deadline_at))
            if attempt.replay:return replay(attempt)
            if not attempt.dispatch_token:raise ValueError("Reservation lease missing")
            if not enough_window():
                finish('FAILED',fallback());return fallback()
            if not timed('count_lease',lambda:self.ledger.claim_count(attempt.attempt_id,attempt.dispatch_token)):raise ValueError("Token count lease lost")
            observation='NEUTRAL'
            tokens=timed('token_count',lambda seconds:self.provider.count_tokens(request,timeout_s=seconds),
                provider_io=True,cap=self.provider_gate.policy.count_timeout_s)
            if type(tokens) is not int or tokens<=0:raise ProviderCallFailure('INVALID_RESPONSE')
            if tokens>6000:raise ProviderCallFailure('INPUT_LIMIT')
            if not timed('authorize_send',lambda:self.authorize(request)) or self.now()>=request.valid_until:raise ValueError("Scope revoked")
            if not enough_window():
                finish('FAILED',fallback());return fallback()
            if not timed('mark_sent',lambda:self.ledger.mark_sent(attempt.attempt_id,attempt.dispatch_token)):raise ValueError("Dispatch lease lost")
            sent=True
            response=timed('generate',lambda seconds:self.provider.generate(request,idempotency_key=attempt.attempt_id,timeout_s=seconds),provider_io=True)
            if isinstance(response,GenerationResponse):usage=response.model_dump(exclude={"draft"})
            if not isinstance(response,GenerationResponse):raise ProviderCallFailure('INVALID_RESPONSE')
            if response.status=='REFUSED':
                observation='HEALTHY';self.last_reason='PROVIDER_REFUSED'
                finish('FAILED',fallback(),usage);return fallback()
            if response.status!='OK' or response.draft is None:
                raise ProviderCallFailure('NETWORK_TIMEOUT' if response.status=='TIMEOUT' else response.error_code or 'INVALID_RESPONSE',retry_after_s=response.retry_after_s)
            observation='HEALTHY'
            if not timed('authorize_publish',lambda:self.authorize(request),final=True) or self.now()>=request.valid_until:raise ValueError("Stale or revoked")
            remaining(final=True)
            def validate():
                out=render_grounded_explanation(validate_grounded_draft(response.draft,request,now=self.now()),request)
                return validate_grounded_output(out,request)
            try:out=timed('validate_render',validate,io=False,final=True)
            except ValueError:observation='CONFIG_ERROR';raise
            if not finish("SUCCEEDED",out,usage):raise ValueError("Publish scope/CAS lost")
            remaining(final=True)
            self.last_reason="LLM_GROUNDED"
            return out
        except Exception as exc:
            failed_phase=phase_name
            if isinstance(exc,_InsufficientProviderWindow):
                self.last_reason='INSUFFICIENT_BUDGET'
            elif isinstance(exc,ProviderCallFailure):
                observation,http_status=classify_provider_failure(exc.public_code);retry_after=exc.retry_after_s
                self.last_reason='INPUT_LIMIT' if exc.public_code=='INPUT_LIMIT' else 'PROVIDER_ERROR'
                usage=usage or {'status':'ERROR','error_code':exc.public_code,'retry_after_s':retry_after}
            elif isinstance(exc,TimeoutError):
                self.last_reason={'token_count':'COUNT_TIMEOUT','generate':'GENERATE_TIMEOUT'}.get(failed_phase,'TIMEOUT')
                if failed_phase in io_started:observation='TRANSIENT'
            else:self.last_reason='GENERATION_REJECTED'
            out=fallback()
            if attempt and not attempt.replay and attempt.dispatch_token:
                try:finish("SENT_UNCONFIRMED" if sent and response is None else "FAILED",out,usage)
                except Exception:pass
            return out
        finally:
            if execution is not None:execution.close()
            if permit is not None:self.provider_gate.complete(permit,observation,http_status=http_status,retry_after_s=retry_after)

def make_llm_explanation_factory(provider,ledger_factory,*,profile_id):
    """One server composition owns gate/capacity; each request owns its ledger."""
    from .provider_resilience import ProviderGate
    from .provider_execution import ProviderExecutionPool
    gate=ProviderGate();executor=ProviderExecutionPool()
    def factory(request_id,credential):
        ledger=ledger_factory(request_id,credential)
        return LlmExplanationService(provider,ledger,enabled=True,authorize=ledger.authorized,
            provider_gate=gate,provider_executor=executor,provider_profile_id=profile_id)
    factory.provider_gate=gate;factory.provider_executor=executor
    return factory
