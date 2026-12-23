"""Concrete in-process AgentPort. No scripted decisions or external providers."""
from eng01.agent import CORE_CONTEXT_VERSION, review_core_context
from .core_routing import AgentOutput,CoreSession,RoutingConfig
from .core_session_service import CoreSessionService,offline_session

class ContextAgent:
    def __init__(self,case_input):
        self.case_input=case_input

    def review(self,target,*,provisional_level,fusion_output,kn_output,
               asked_fields,turns_remaining,snapshot_hash):
        case=self.case_input()
        if case is None:
            return AgentOutput("ERROR",error_code="CONTEXT_INPUT_MISSING",agent_version=CORE_CONTEXT_VERSION)
        result=review_core_context(target,case=case,asked_fields=asked_fields,turns_remaining=turns_remaining)
        # INSUFFICIENT is not a transport error: let CORE's missing-data gate stop.
        status="SUFFICIENT" if result.status=="INSUFFICIENT" else result.status
        return AgentOutput(status,proposed_question_field=result.field,proposed_question_prompt=result.prompt,
            missing_facts=result.missing,conflicts=result.conflicts,
            evidence_ids=tuple(e.evidence_id for e in target.evidence),
            agent_version=CORE_CONTEXT_VERSION,context_reasons=result.reasons)

def context_session(case_id,owner_id):
    session=CoreSession(case_id,owner_id,
        config=RoutingConfig(ml_enabled=False,agent_version=CORE_CONTEXT_VERSION))
    session.agent_port=ContextAgent(lambda:session.last_case_input)
    return session

def runtime_core_service(store):
    # Old sessions retain their pinned absent-Agent semantics. Unknown configs fail.
    return CoreSessionService(store,context_session,compatible_factories=(offline_session,))
