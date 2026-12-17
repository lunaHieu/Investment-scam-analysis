"""Optional legal reference enrichment; deliberately NOT KnPort.verify."""
from dataclasses import replace
from eng01.contracts import CoreReferenceContext,KnowledgeQuestion
from .core_context_agent import ContextAgent,context_session
from .core_routing import CoreSession,RoutingConfig
from .core_session_service import CoreSessionService,offline_session

REFERENCE_VERSION="core-context-kn-1"
REFERENCE_RELEASE="kn-uts-vlc-v1"
REFERENCE_QUERY="Theo quy định chung, trong giao dịch từ xa có nghĩa vụ thông tin và công bố chi phí nào?"

class ReferenceContextAgent(ContextAgent):
    def __init__(self,session,knowledge):
        super().__init__(lambda:session.last_case_input)
        self.session,self.knowledge=session,knowledge

    def review(self,target,**kwargs):
        result=super().review(target,**kwargs)
        snapshot=kwargs["snapshot_hash"]
        base=dict(target_id=target.target_id,snapshot_hash=snapshot,question=REFERENCE_QUERY)
        calls=0
        if result.status=="SUFFICIENT" and not result.missing_facts:
            ref=CoreReferenceContext(status="NOT_NEEDED",**base)
        elif not ("FIN_R05" in target.matched_rules or "fee" in target.missing_facts or result.conflicts):
            ref=CoreReferenceContext(status="NOT_NEEDED",**base)
        elif self.knowledge is None:
            ref=CoreReferenceContext(status="NOT_CONFIGURED",**base)
        else:
            old=next((t.reference_context for t in self.session.last_result.targets
                if t.target_id==target.target_id),None) if self.session.last_result else None
            if (old and old.snapshot_hash==snapshot and old.question==REFERENCE_QUERY
                    and old.status in ("FOUND","PARTIAL","EMPTY") and old.release==REFERENCE_RELEASE):
                ref=old
            else:
                calls=1
                try:
                    answer=self.knowledge.execute(KnowledgeQuestion(question=REFERENCE_QUERY))
                    if answer.release!=REFERENCE_RELEASE:raise ValueError("Reference release mismatch")
                    status={"EVIDENCE_FOUND":"FOUND","PARTIAL_EVIDENCE":"PARTIAL","NO_EVIDENCE":"EMPTY"}[answer.status]
                    ref=CoreReferenceContext(status=status,as_of=answer.as_of,release=answer.release,
                        citations=answer.citations,clauses=answer.clauses,**base)
                except Exception:
                    ref=CoreReferenceContext(status="UNAVAILABLE",**base)
        return replace(result,agent_version=REFERENCE_VERSION,reference_context=ref,reference_calls=calls)

def reference_factory(knowledge):
    def create(case_id,owner_id):
        session=CoreSession(case_id,owner_id,config=RoutingConfig(ml_enabled=False,agent_version=REFERENCE_VERSION))
        session.agent_port=ReferenceContextAgent(session,knowledge)
        return session
    return create

def reference_service(store,knowledge=None):
    return CoreSessionService(store,reference_factory(knowledge),
        compatible_factories=(context_session,offline_session))
