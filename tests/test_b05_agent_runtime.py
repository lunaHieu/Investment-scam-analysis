"""B05 reference mode reports fallback accurately without reusing degraded results."""
from datetime import date
from threading import Lock
from time import monotonic

import pytest

from eng01.application import AgentKnowledgeService, TracedKnowledgeRetrieval
from eng01.application.core_reference_plan import PlannedReferenceAgent
from eng01.contracts import KnowledgeClause, RetrievalScope
from eng01.infrastructure.knowledge_embeddings import LocalBgeProvider
from tests.test_delivery_b05_queries import subject
from tests.test_delivery_b05_trace import review, setup


class RuntimeRetriever:
    def __init__(self):
        self.calls = 0

    def reference_scope(self):
        return RetrievalScope(
            corpus_release="kn-b05-block-b-v2", corpus_digest="a"*64, rights_digest="b"*64,
            policy_digest="c"*64, mode="R2", vector_release="test-vector", profile="d"*64,
        )

    def search(self, question, as_of):
        self.calls += 1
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
