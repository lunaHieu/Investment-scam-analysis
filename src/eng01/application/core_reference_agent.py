"""Optional legal reference enrichment; deliberately NOT KnPort.verify."""
from dataclasses import replace
from datetime import datetime,timedelta,timezone
from eng01.contracts import CoreReferenceContext,KnowledgeQuestion
from .core_context_agent import ContextAgent,context_session
from .core_routing import CoreSession,RoutingConfig
from .core_reference_plan import B05_REFERENCE_VERSION, PLANNED_REFERENCE_VERSION, PlannedReferenceAgent
from .core_session_service import CoreSessionService,offline_session

REFERENCE_VERSION="core-context-kn-1"
REFERENCE_RELEASE="kn-uts-vlc-v1"
REFERENCE_QUERY="Theo quy định chung, trong giao dịch từ xa có nghĩa vụ thông tin và công bố chi phí nào?"

class ReferenceContextAgent(ContextAgent):
    def __init__(self,session,knowledge):
        super().__init__(lambda:session.last_case_input)
        self.session,self.knowledge=session,knowledge
        self.lookup_cache=None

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
            if self.lookup_cache and self.lookup_cache.snapshot_hash==snapshot:
                ref=self.lookup_cache.model_copy(update={"target_id":target.target_id})
            elif (old and old.snapshot_hash==snapshot and old.question==REFERENCE_QUERY
                    and old.status in ("FOUND","PARTIAL","EMPTY") and old.release==REFERENCE_RELEASE):
                ref=old
            else:
                calls=1
                try:
                    as_of=datetime.now(timezone(timedelta(hours=7))).date()
                    answer=self.knowledge.execute(KnowledgeQuestion(question=REFERENCE_QUERY,as_of=as_of))
                    if answer.release!=REFERENCE_RELEASE or answer.as_of!=as_of:
                        raise ValueError("Reference release/date mismatch")
                    status={"EVIDENCE_FOUND":"FOUND","PARTIAL_EVIDENCE":"PARTIAL","NO_EVIDENCE":"EMPTY"}[answer.status]
                    ref=CoreReferenceContext(status=status,as_of=answer.as_of,release=answer.release,
                        citations=answer.citations,clauses=answer.clauses,**base)
                except Exception:
                    ref=CoreReferenceContext(status="UNAVAILABLE",**base)
        if ref.status in ("FOUND","PARTIAL","EMPTY","UNAVAILABLE"):
            self.lookup_cache=ref
        return replace(result,agent_version=REFERENCE_VERSION,reference_context=ref,reference_calls=calls)

def reference_factory(knowledge):
    def create(case_id,owner_id):
        session=CoreSession(case_id,owner_id,config=RoutingConfig(ml_enabled=False,agent_version=REFERENCE_VERSION))
        session.agent_port=ReferenceContextAgent(session,knowledge)
        return session
    return create

def planned_reference_factory(knowledge, *, clock=None, version=PLANNED_REFERENCE_VERSION):
    def create(case_id, owner_id):
        session = CoreSession(case_id, owner_id, config=RoutingConfig(
            ml_enabled=False, agent_version=version))
        options = {"clock": clock} if clock is not None else {}
        session.agent_port = PlannedReferenceAgent(session, knowledge, version=version, **options)
        return session
    return create


def reference_service(store, knowledge=None, *, planned=False, planned_knowledge=None, planned_clock=None):
    legacy = reference_factory(knowledge)
    lexical = planned_reference_factory(knowledge if planned else None)
    # An offline restore keeps the R2 version and historical receipt, without enabling new lookups.
    inactive_b05 = planned_reference_factory(None, version=B05_REFERENCE_VERSION)
    if planned and planned_knowledge is not None:
        pilot = planned_reference_factory(planned_knowledge, clock=planned_clock, version=B05_REFERENCE_VERSION)
        return CoreSessionService(store, pilot,
            compatible_factories=(lexical, legacy, context_session, offline_session))
    if planned:
        return CoreSessionService(store, lexical,
            compatible_factories=(legacy, inactive_b05, context_session, offline_session))
    return CoreSessionService(store, legacy,
        compatible_factories=(lexical, inactive_b05, context_session, offline_session))
