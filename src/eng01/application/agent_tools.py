"""Read-only bounded dispatch; receipts are scoped, not verification verdicts."""
from time import monotonic
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from threading import BoundedSemaphore
from eng01.contracts import ToolCallReceipt, ToolCallRequest, ToolResult
_TOOLS={"READ_CASE_EVIDENCE":"USER_PROVIDED","LOOKUP_KN_REFERENCE":"REFERENCE","VERIFY_CASE_FACT":"UNVERIFIED"}
_WORKERS=ThreadPoolExecutor(max_workers=4,thread_name_prefix="eng01-read-tool")
_SLOTS=BoundedSemaphore(4)
class AgentToolRegistry:
    def __init__(self,handlers,*,binding,authorize,clock=monotonic,receipts=()):
        self.handlers=dict(handlers)
        self.binding,self.authorize,self.clock=binding,authorize,clock
        self.receipts={r.request.call_id:r for r in receipts}
        self.physical_calls=0
    def execute(self,request:ToolCallRequest,owner_id:str)->ToolCallReceipt:
        request=ToolCallRequest.model_validate(request.model_dump())
        start=self.clock()
        started=[0]
        def receipt(status,**data):
            return ToolCallReceipt(request=request,status=status,elapsed_ms=max(0,int((self.clock()-start)*1000)),
                adapter_calls_started=started[0],completion="UNKNOWN" if status=="TIMEOUT" and started[0] else "COMPLETED",**data)
        def allowed():
            return (request.tool in _TOOLS and self.authorize(owner_id,request)
                and self.binding()==(owner_id,request.case_id,request.target_id,request.revision,request.snapshot_hash))
        if not allowed():return receipt("DENIED")
        old=self.receipts.get(request.call_id)
        if old:
            return old if old.request==request else receipt("CONFLICT")
        handler=self.handlers.get(request.tool)
        if handler is None:
            out=receipt("NOT_CONFIGURED")
        else:
            try:
                if not _SLOTS.acquire(blocking=False):raise TimeoutError("Tool workers busy")
                def invoke():
                    started[0]=1
                    self.physical_calls+=1
                    return handler(request)
                try:
                    future=_WORKERS.submit(invoke)
                except Exception:
                    _SLOTS.release()
                    raise
                future.add_done_callback(lambda f:_SLOTS.release())
                try:
                    value=future.result(timeout=request.deadline_ms/1000)
                except FutureTimeout:
                    future.cancel()  # Running read-only IO may continue; result is discarded.
                    raise TimeoutError("Caller deadline") from None
                if not isinstance(value,ToolResult):raise ValueError("Invalid tool result")
                if not allowed():
                    out=receipt("STALE" if self.authorize(owner_id,request) else "DENIED")
                elif (self.clock()-start)*1000>=request.deadline_ms:
                    out=receipt("TIMEOUT")
                else:
                    if request.tool=="LOOKUP_KN_REFERENCE":
                        if value.evidence_ids:raise ValueError("Reference is not case evidence")
                        ref=value.reference_context
                        if ref and (ref.target_id,ref.snapshot_hash)!=(request.target_id,request.snapshot_hash):
                            raise ValueError("Foreign reference")
                    elif value.reference_context is not None:
                        raise ValueError("Wrong result kind")
                    out=receipt("OK",provenance="REFERENCE" if request.tool=="LOOKUP_KN_REFERENCE" else "UNVERIFIED",evidence_ids=value.evidence_ids,
                                reference_context=value.reference_context)
            except TimeoutError:
                out=receipt("TIMEOUT")
            except Exception:
                out=receipt("ERROR")
        self.receipts[request.call_id]=out
        return out
