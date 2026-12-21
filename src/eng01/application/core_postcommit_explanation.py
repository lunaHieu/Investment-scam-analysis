"""Read committed CORE state before generating supplementary explanation."""
from datetime import datetime,timezone
from time import monotonic
from eng01.agent import build_generation_request
from eng01.contracts import CoreExplanationReceipt
from .llm_explanation import fallback,bounded
from .core_session_ports import CoreConflict,CoreMissing
from .operation_budget import operation_deadline
def explain_committed(service,request_id,credential,payload):
    deadline=min(monotonic()+3,operation_deadline.get() or float('inf'))
    row=bounded(lambda:service.store.load(request_id,credential),max(0,deadline-monotonic()-.2))
    if not row["snapshot"]:raise CoreMissing()
    if row["state_version"]!=payload.expected_version:raise CoreConflict()
    session=service._restore(row)
    target=next((t for t in session.last_result.targets if t.target_id==payload.target_id),None)
    if target is None:raise CoreConflict()
    mode="SKIPPED" if not payload.include_explanation else "DETERMINISTIC_FALLBACK"
    output=fallback(mode)
    ref=target.reference_context
    if ref and ref.status=="FOUND":
        output=fallback("KN_CACHE_HIT") if payload.include_explanation else output
    elif (payload.include_explanation and target.processing_status=="COMPLETED" and target.risk_maturity=="FINAL"
          and getattr(service,"explanation_factory",None) is not None):
        evaluation=next((t for t in session._evaluation.targets if t.target_id==target.target_id),None)
        if evaluation is not None and evaluation.evidence:
            try:
                grant=bounded(lambda:getattr(service,"explanation_data_grant",lambda case:False)(session.last_case_input),
                              max(0,deadline-monotonic()-.2))
                if grant is not True:raise ValueError("No outbound grant")
                runtime=bounded(lambda:service.explanation_factory(request_id,credential),max(0,deadline-monotonic()-.2))
                request=build_generation_request(owner_id=session.owner_id,case_id=session.case_id,
                    origin_turn_id=f"assessment-{session.assessment_counter}",target_id=target.target_id,
                    revision=session.revision,snapshot_hash=session.last_result.snapshot_hash,
                    fact_ids=tuple(dict.fromkeys(e.evidence_id for e in evaluation.evidence)),rule_ids=target.matched_rules,
                    authorized=True,synthetic=True,now=runtime.now())
                output=runtime.explain(request,timeout_s=max(0,deadline-monotonic()))
            except (ValueError,RuntimeError,TimeoutError):pass
    return CoreExplanationReceipt(request_id=request_id,target_id=target.target_id,
        state_version=row["state_version"],revision=session.revision,snapshot_hash=session.last_result.snapshot_hash,
        explanation=output)
