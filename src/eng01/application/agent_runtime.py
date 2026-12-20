"""Opt-in B06 context runtime. CORE remains the sole decision authority."""
from dataclasses import replace
from datetime import datetime,timezone
from hashlib import sha256
from eng01.contracts import AgentState,AgentFactUpdate,ToolCallRequest,ToolResult
from eng01.agent import CONTEXT_POLICY_VERSION,reduce_agent_state,select_context_need
from .core_context_agent import context_session
from .core_routing import AgentOutput,CoreSession,RoutingConfig,_with_answer
from .core_session_service import CoreSessionService,offline_session
from .core_session_ports import CoreConflict
from .agent_tools import AgentToolRegistry
VERSION="b06-agent-1"

def _now():return datetime.now(timezone.utc)

def current_projection_input(session,case):
    active={f.fact_id for f in session.agent_state.active_facts(now=_now())}
    expired={f.projection_source_id for f in session.agent_state.facts if f.fact_id not in active and f.projection_source_id}
    if not expired:return case
    return type(case).model_validate({**case.model_dump(),
        "sources":tuple(s for s in case.sources if s.source.source_id not in expired),
        "messages":tuple(m for m in case.messages if m.source_id not in expired)})

def remember_answer(session,target_id,field,value,source_id):
    folded=value.strip().casefold()
    action="UNKNOWN" if folded in {"unknown","không biết"} else "SKIPPED" if folded in {"skip","bỏ qua"} else "ASSERT"
    update=AgentFactUpdate(target_id=target_id,field=field,action=action,
        value=value if action=="ASSERT" else None,source_ids=(source_id,) if source_id else ())
    state=reduce_agent_state(session.agent_state,(update,),now=_now()).state
    fact=state.facts[-1].model_copy(update={"origin":"ANSWER","projection_source_id":source_id})
    session.agent_state=state.model_copy(update={"facts":(*state.facts[:-1],fact)})

class RuntimeContextAgent:
    def __init__(self,session,knowledge=None):
        self.session,self.knowledge=session,knowledge
    def review(self,target,**kwargs):
        s=self.session
        if s.last_case_input is None or s.agent_state is None:
            return AgentOutput("ERROR",error_code="B06_INPUT_MISSING",agent_version=VERSION)
        now=_now()
        facts=[f for f in s.agent_state.active_facts(now=now) if f.target_id==target.target_id]
        def text(f):
            if f.answer_status!="SUPPLIED":return f.answer_status
            return ("Có" if f.value else "Không") if type(f.value) is bool else f.value
        target=replace(target,reported_answers=tuple((f.field,text(f)) for f in facts))
        review=select_context_need(target,state=s.agent_state,case=s.last_case_input,
            asked_fields=kwargs["asked_fields"],turns_remaining=kwargs["turns_remaining"],now=now)
        snap=kwargs["snapshot_hash"]
        binding=lambda:(s.owner_id,s.case_id,target.target_id,s.revision,snap)
        def authorize(owner,req):
            return owner==s.owner_id and req.case_id==s.case_id and req.target_id in {t.target_id for t in s._evaluation.targets}
        handlers={"READ_CASE_EVIDENCE":lambda request:ToolResult(evidence_ids=tuple(e.evidence_id for e in target.evidence))}
        if self.knowledge is not None:
            from .core_reference_plan import PlannedReferenceAgent,B05_REFERENCE_VERSION
            reference=PlannedReferenceAgent(s,self.knowledge,version=B05_REFERENCE_VERSION)
            handlers["LOOKUP_KN_REFERENCE"]=lambda req:ToolResult(reference_context=reference.review(target,**kwargs).reference_context)
        registry=AgentToolRegistry(handlers,binding=binding,authorize=authorize,receipts=s.agent_receipts)
        reasons=list(review.reasons);ref=None;calls=0
        for name in ("READ_CASE_EVIDENCE","LOOKUP_KN_REFERENCE"):
            if name=="LOOKUP_KN_REFERENCE" and not (review.missing or review.conflicts):continue
            call_id=sha256(f"{s.case_id}:{s.revision}:{target.target_id}:{name}:{snap}".encode()).hexdigest()[:32]
            receipt=registry.execute(ToolCallRequest(call_id=call_id,tool=name,case_id=s.case_id,target_id=target.target_id,
                revision=s.revision,snapshot_hash=snap,deadline_ms=5000,purpose="CONTEXT"),s.owner_id)
            reasons.append(f"TOOL:{name}:{receipt.status}")
            if name=="LOOKUP_KN_REFERENCE" and receipt.status=="OK":
                ref=receipt.reference_context
                calls=int(ref is not None and ref.retrieval_trace is not None and ref.retrieval_trace.logical_calls>0)
        s.agent_receipts=tuple(registry.receipts.values())
        return AgentOutput("SUFFICIENT" if review.status=="INSUFFICIENT" else review.status,
            proposed_question_field=review.field,proposed_question_prompt=review.prompt,
            missing_facts=review.missing,conflicts=review.conflicts,context_reasons=tuple(reasons),
            evidence_ids=tuple(e.evidence_id for e in target.evidence),agent_version=VERSION,
            reference_context=ref,reference_calls=calls)

def b06_session(case_id,owner_id,*,knowledge=None):
    s=CoreSession(case_id,owner_id,config=RoutingConfig(config_version="b06-runtime-1",
        ml_enabled=False,agent_version=VERSION))
    s.agent_state=AgentState(owner_id=owner_id,case_id=case_id)
    s.agent_port=RuntimeContextAgent(s,knowledge)
    return s

def b06_service(store,*,knowledge=None):
    from .core_reference_agent import reference_factory,planned_reference_factory
    from .core_reference_plan import B05_REFERENCE_VERSION
    def factory(case_id,owner_id):return b06_session(case_id,owner_id,knowledge=knowledge)
    return CoreSessionService(store,factory,compatible_factories=(context_session,offline_session,
        reference_factory(None),planned_reference_factory(None),
        planned_reference_factory(None,version=B05_REFERENCE_VERSION)))

def update_session_facts(session,operations):
    s=session
    if s.agent_state is None or s.last_case_input is None or s._evaluation is None:
        raise CoreConflict()
    targets={t.target_id for t in s._evaluation.targets}
    sources={v.source.source_id for v in s.last_case_input.sources}
    if any(u.target_id not in targets or not set(u.source_ids)<=sources for u in operations):
        raise CoreConflict()
    try:
        delta=reduce_agent_state(s.agent_state,operations,now=_now())
    except ValueError as exc:
        raise CoreConflict() from exc
    # Only generated answer sources may be removed; original user evidence is immutable.
    now=_now()
    active_ids={f.fact_id for f in delta.state.active_facts(now=now)}
    removed={f.projection_source_id for f in s.agent_state.facts
             if f.fact_id not in active_ids and f.projection_source_id}
    data=s.last_case_input.model_dump()
    data["sources"]=tuple(v for v in s.last_case_input.sources if v.source.source_id not in removed)
    data["messages"]=tuple(m for m in s.last_case_input.messages if m.source_id not in removed)
    case=type(s.last_case_input).model_validate(data)
    hints={k:v for k,v in s.message_target_hints.items() if k in {m.message_id for m in case.messages}}
    facts=[]
    for f in delta.state.facts:
        if f.revision==delta.state.version and f.fact_id in active_ids and f.answer_status=="SUPPLIED":
            value=("Có" if f.value else "Không") if type(f.value) is bool else f.value
            case,mid=_with_answer(case,value,s.fact_version+1)
            sid=case.messages[-1].source_id
            hints[mid]=f.target_id
            f=f.model_copy(update={"origin":"ANSWER","projection_source_id":sid})
        facts.append(f)
    affected={u.target_id for u in operations}
    check=s._evaluate_domain(case,speaker_roles=s.last_speaker_roles,message_target_hints=hints)
    if (tuple(t for t in check.targets if t.target_id not in affected)
            !=tuple(t for t in s._evaluation.targets if t.target_id not in affected)):
        raise CoreConflict()
    # Pure fact edits change the assessment identity even when text did not change.
    s.agent_state=delta.state.model_copy(update={"facts":tuple(facts)})
    s.message_target_hints=hints
    s.agent_receipts=()
    s.last_input_hash=None
    s._answers.clear()
    s.session_closed=False
    s._agent_fact_transition=True
    try:
        result=s.evaluate_case(case,owner_id=s.owner_id,speaker_roles=s.last_speaker_roles,
                               reopen=True,reopen_authorized=True)
    finally:
        s._agent_fact_transition=False
    s._append_trace(assessment_id=result.assessment_id,target_id="CASE",snapshot_hash=result.snapshot_hash,
        step_code="06",event_type="FACT_UPDATE",reason="FACTS_UPDATED:"+str(len(operations)),
        versions=result.trace[-1].component_versions if result.trace else None)
    result=result.model_copy(update={"trace":tuple(s.trace)})
    s.last_result=result
    return result
