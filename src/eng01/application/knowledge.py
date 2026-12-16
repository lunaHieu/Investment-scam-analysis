"""Agent use case for a single question against the configured KN release."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from eng01.agent import compose_knowledge_answer
from eng01.contracts import KnowledgeAnswer, KnowledgeQuestion

from .ports import KnowledgeRetriever


@dataclass(frozen=True)
class AgentKnowledgeService:
    retriever: KnowledgeRetriever

    def execute(self, request: KnowledgeQuestion) -> KnowledgeAnswer:
        as_of = request.as_of or datetime.now(timezone(timedelta(hours=7))).date()
        result = self.retriever.search(request.question, as_of)
        return compose_knowledge_answer(result.release, as_of, result.citations, result.clauses)
