"""Wire contracts for the opt-in Agent knowledge preview."""
from datetime import date
from typing import Annotated, Literal

from pydantic import StringConstraints

from .schemas import Contract


class KnowledgeQuestion(Contract):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
    as_of: date | None = None


class KnowledgeCitation(Contract):
    chunk_id: str
    instrument: str
    instrument_number: str
    article: str
    official_url: str
    effective_from: date
    summary: str


class KnowledgeClause(Contract):
    question: str
    status: Literal["CANDIDATE_RETURNED", "PARTIAL_MATCH", "NO_CANDIDATE_RETURNED"]
    citation_ids: tuple[str, ...]
    reason: str | None = None


class KnowledgeAnswer(Contract):
    release: str
    as_of: date
    status: Literal["EVIDENCE_FOUND", "PARTIAL_EVIDENCE", "NO_EVIDENCE"]
    answer: str
    citations: tuple[KnowledgeCitation, ...]
    clauses: tuple[KnowledgeClause, ...]
