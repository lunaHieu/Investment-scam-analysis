"""Agent use case for a single question against the configured KN release."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from time import perf_counter

from eng01.agent import compose_knowledge_answer
from eng01.contracts import CandidateTrace, KnowledgeAnswer, KnowledgeQuestion

from .ports import KnowledgeRetrieval, KnowledgeRetriever, KnowledgeUnavailableError


class KnowledgeEmbeddingAttemptError(KnowledgeUnavailableError):
    """The retrieval failed after invoking the encoder."""


@dataclass(frozen=True)
class TracedKnowledgeRetrieval(KnowledgeRetrieval):
    candidates: tuple[CandidateTrace, ...] = ()
    executed_mode: str | None = None
    embedding_attempted: bool = False
    fallback_reason: str | None = None


@dataclass(frozen=True)
class KnowledgeExecution:
    answer: KnowledgeAnswer
    elapsed_ms: int
    candidates: tuple[CandidateTrace, ...] = ()
    executed_mode: str | None = None
    embedding_attempted: bool = False
    fallback_reason: str | None = None


@dataclass(frozen=True)
class AgentKnowledgeService:
    retriever: KnowledgeRetriever

    def execute(self, request: KnowledgeQuestion) -> KnowledgeAnswer:
        return self.execute_with_trace(request).answer

    def execute_with_trace(self, request: KnowledgeQuestion, *, deadline=None) -> KnowledgeExecution:
        start = perf_counter()
        as_of = request.as_of or datetime.now(timezone(timedelta(hours=7))).date()
        if deadline is None:
            result = self.retriever.search(request.question, as_of)
        else:
            result = self.retriever.search(request.question, as_of, deadline=deadline)
        answer = compose_knowledge_answer(result.release, as_of, result.citations, result.clauses)
        elapsed = round((perf_counter() - start) * 1000)
        if isinstance(result, TracedKnowledgeRetrieval):
            return KnowledgeExecution(answer, elapsed, result.candidates, result.executed_mode,
                                      result.embedding_attempted, result.fallback_reason)
        return KnowledgeExecution(answer, elapsed)
