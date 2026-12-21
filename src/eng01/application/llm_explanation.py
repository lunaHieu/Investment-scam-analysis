"""Bounded one-shot orchestration; infrastructure owns provider/DB IO."""
from concurrent.futures import ThreadPoolExecutor,TimeoutError as FutureTimeout
from datetime import datetime,timezone
from hashlib import sha256
from threading import BoundedSemaphore
from time import monotonic
from eng01.contracts import Explanation,GenerationResponse
from eng01.agent import build_llm_prompt,validate_grounded_draft,render_grounded_explanation,validate_grounded_output
_POOL=ThreadPoolExecutor(max_workers=2,thread_name_prefix="eng01-llm")
_SLOTS=BoundedSemaphore(2)
def fallback(mode="DETERMINISTIC_FALLBACK"):
    return Explanation(generation_mode=mode,suspected_pattern=None if mode=="SKIPPED" else
        "Chưa có diễn giải LLM được chấp nhận cho lượt này.",
        verification_checklist=() if mode=="SKIPPED" else ("Giữ nguyên kết quả CORE và kiểm tra thông tin qua kênh độc lập.",))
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
    def __init__(self,provider,ledger,*,enabled=False,authorize=None,now=None,clock=monotonic):
        self.provider,self.ledger=provider,ledger
        self.enabled=enabled;self.authorize=authorize or (lambda request:False)
        self.now=now or (lambda:datetime.now(timezone.utc));self.clock=clock
        self.last_reason="NOT_RUN"
    def explain(self,request,*,enabled=True,include_explanation=True,caller_mode="WORKBENCH",
                decision_status=None,processing_status="COMPLETED",risk_maturity="FINAL",kn_hit=False):
        start=self.clock();deadline=start+3.0
        def remaining():
            value=deadline-self.clock()
            if value<=0:raise TimeoutError("Explanation deadline")
            return value
        def finish(status,result,usage=None):
            return self.ledger.complete(attempt.attempt_id,attempt.dispatch_token,status,
                result.model_dump(mode="json"),usage or {})
        if not include_explanation:
            self.last_reason="EXPLANATION_DISABLED";return fallback("SKIPPED")
        if kn_hit:
            self.last_reason="KN_CACHE_HIT";return fallback("KN_CACHE_HIT")
        if (not self.enabled or not enabled or caller_mode not in ("WORKBENCH","BENCHMARK")
            or decision_status=="ABSTAINED" or processing_status!="COMPLETED" or risk_maturity!="FINAL"):
            self.last_reason="INELIGIBLE";return fallback()
        attempt=None;sent=False
        try:
            if not self.authorize(request) or self.now()>=request.valid_until:
                self.last_reason="SCOPE_OR_RIGHTS_DENIED";return fallback()
            prompt=build_llm_prompt(request)
            digest=sha256(prompt.encode()).hexdigest()
            attempt=self.ledger.reserve_generation(request,digest,self.provider.provider,self.provider.model,
                                                   self.provider.reserve_microusd)
            if attempt.replay:
                self.last_reason="REPLAY"
                if attempt.result is not None:return Explanation.model_validate(attempt.result)
                return fallback()
            if not attempt.dispatch_token:raise ValueError("Reservation lease missing")
            if not self.ledger.claim_count(attempt.attempt_id,attempt.dispatch_token):raise ValueError("Token count lease lost")
            tokens=bounded(lambda:self.provider.count_tokens(request,timeout_s=remaining()),remaining())
            if type(tokens) is not int or not 0<tokens<=6000:raise ValueError("Input cap or counter invalid")
            if not self.authorize(request) or self.now()>=request.valid_until:raise ValueError("Scope revoked")
            remaining()
            if not self.ledger.mark_sent(attempt.attempt_id,attempt.dispatch_token):raise ValueError("Dispatch lease lost")
            sent=True
            response=bounded(lambda:self.provider.generate(request,idempotency_key=attempt.attempt_id,timeout_s=remaining()),remaining())
            if not isinstance(response,GenerationResponse) or response.status!="OK" or response.draft is None:
                raise ValueError("Provider response not accepted")
            if not self.authorize(request) or self.now()>=request.valid_until:raise ValueError("Stale or revoked")
            remaining()
            out=render_grounded_explanation(validate_grounded_draft(response.draft,request,now=self.now()),request)
            validate_grounded_output(out,request)
            usage=response.model_dump(exclude={"draft"})
            if not finish("SUCCEEDED",out,usage):raise ValueError("Publish scope/CAS lost")
            self.last_reason="LLM_GROUNDED"
            return out
        except Exception as exc:
            self.last_reason="TIMEOUT" if isinstance(exc,TimeoutError) else "GENERATION_REJECTED"
            out=fallback()
            if attempt and not attempt.replay and attempt.dispatch_token:
                try:finish("SENT_UNCONFIRMED" if sent else "FAILED",out)
                except Exception:pass
            return out
