"""B05 reference mode reports fallback accurately without reusing degraded results."""
from datetime import date
from threading import Lock
from time import monotonic

import pytest

from eng01.application import AgentKnowledgeService, KnowledgeUnavailableError, TracedKnowledgeRetrieval
from eng01.application.core_reference_plan import B05_REFERENCE_VERSION, PlannedReferenceAgent
from eng01.contracts import KnowledgeClause, RetrievalScope
from eng01.infrastructure.knowledge_embeddings import LocalBgeProvider
from tests.test_delivery_b05_queries import subject
from tests.test_delivery_b05_trace import review, setup


class RuntimeRetriever:
    def __init__(self):
        self.calls = 0
        self.deadlines = []

    def reference_scope(self):
        return RetrievalScope(
            corpus_release="kn-b05-block-b-v2", corpus_digest="a"*64, rights_digest="b"*64,
            policy_digest="c"*64, mode="R2", vector_release="test-vector", profile="d"*64,
        )

    def search(self, question, as_of, *, deadline=None):
        self.calls += 1
        self.deadlines.append(deadline)
        clause = KnowledgeClause(question=question, status="NO_CANDIDATE_RETURNED", citation_ids=())
        return TracedKnowledgeRetrieval(
            "kn-b05-block-b-v2", (), (clause,), executed_mode="R0_FTS",
            embedding_attempted=True, fallback_reason="ENCODER_UNAVAILABLE",
        )


def test_fallback_trace_uses_actual_mode_and_leaves_cache_cold():
    _, session, _ = setup()
    target = subject("FIN_R05")
    retrieval = RuntimeRetriever()
    agent = PlannedReferenceAgent(
        session, AgentKnowledgeService(retrieval), clock=lambda: date(2026, 4, 1),
    )
    a = review(agent, target).reference_context
    b = review(agent, target).reference_context
    assert a.status == b.status == "EMPTY"
    assert a.retrieval_trace.scope.mode == "R2"
    assert a.retrieval_trace.executed_mode == "R0_FTS"
    assert all(q.fallback_reason == "ENCODER_UNAVAILABLE" for q in a.retrieval_trace.queries)
    assert a.retrieval_trace.embedding_attempts == a.retrieval_trace.subqueries
    assert retrieval.calls == 2 * a.retrieval_trace.subqueries

def test_local_encoder_does_not_send_when_deadline_already_expired():
    encoder = LocalBgeProvider.__new__(LocalBgeProvider)
    encoder._lock = Lock()
    encoder._broken = False
    with pytest.raises(ValueError, match="deadline"):
        encoder._encode(["Câu hỏi thử"], 20, deadline=monotonic() - 1)
    assert encoder._lock.acquire(blocking=False)
    encoder._lock.release()


def test_opt_in_cannot_change_reference_mode_of_restored_sessions():
    from eng01.application import reference_service
    from eng01.contracts import CoreEvaluate
    from tests.test_core_021_service import Store
    from tests.test_core_024_reference import reported
    from tests.test_delivery_b05_trace import ScopedRetriever

    old_store, new_store = Store(), Store()
    lexical = AgentKnowledgeService(ScopedRetriever())
    pilot = AgentKnowledgeService(RuntimeRetriever())
    payload = CoreEvaluate(expected_version=0, case_input=reported())
    clock = lambda: date(2026, 4, 1)
    old = reference_service(old_store, lexical, planned=True)
    first = old.execute("EVALUATE", "req", "token", "command", payload)
    after_opt_in = reference_service(old_store, lexical, planned=True, planned_knowledge=pilot, planned_clock=clock)
    assert after_opt_in._restore(old_store.row).agent_port.knowledge is lexical
    assert after_opt_in.execute("READ", "req", "token") == first

    enabled = reference_service(new_store, lexical, planned=True, planned_knowledge=pilot, planned_clock=clock)
    r2 = enabled.execute("EVALUATE", "req", "token", "command", payload)
    after_opt_out = reference_service(new_store, lexical, planned=True)
    assert after_opt_out._restore(new_store.row).agent_port.knowledge is None
    assert after_opt_out.execute("READ", "req", "token") == r2
    assert after_opt_out.execute("EVALUATE", "req", "token", "command", payload) == r2


def test_local_r2_uses_one_deadline_across_queries():
    _, session, _ = setup()
    retrieval = RuntimeRetriever()
    agent = PlannedReferenceAgent(session, AgentKnowledgeService(retrieval), version=B05_REFERENCE_VERSION)
    trace = review(agent, subject("FIN_R05", "FIN_R03")).reference_context.retrieval_trace
    assert len(retrieval.deadlines) == trace.subqueries == 2
    assert retrieval.deadlines[0] == retrieval.deadlines[1] is not None


def test_failed_vector_attempt_is_counted_in_unavailable_trace():
    class FailingRetriever(RuntimeRetriever):
        def search(self, question, as_of, *, deadline=None):
            raise KnowledgeUnavailableError("Pinned index unavailable", embedding_attempted=True)

    _, session, _ = setup()
    agent = PlannedReferenceAgent(
        session, AgentKnowledgeService(FailingRetriever()), version=B05_REFERENCE_VERSION,
    )
    ref = review(agent, subject("FIN_R05")).reference_context
    assert ref.status == "UNAVAILABLE" and not ref.citations
    assert ref.retrieval_trace.embedding_attempts == ref.retrieval_trace.subqueries == 1
