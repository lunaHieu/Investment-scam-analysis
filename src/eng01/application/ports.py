"""Ports owned by use cases; implementations are injected at composition time."""
from typing import Protocol
from dataclasses import dataclass
from datetime import date

from eng01.contracts import KnowledgeCitation, KnowledgeClause, ModelManifest, RuleMatch
from eng01.domain import NormalizedInput


class AnalysisUnavailableError(RuntimeError):
    """Extraction or inference did not produce a publishable result."""


class UnsupportedProfileError(RuntimeError):
    """The installed model does not support the normalized input profile."""


@dataclass(frozen=True)
class ExtractionResult:
    rulebase_version: str
    matches: tuple[RuleMatch, ...]
    complete: bool
    coverage: tuple = ()
    observations: tuple = ()
    urls: tuple = ()
    scope_assessments: tuple = ()


class RuleExtractor(Protocol):
    def extract(self, normalized: NormalizedInput) -> ExtractionResult: ...


class CalibratedInference(Protocol):
    @property
    def manifest(self) -> ModelManifest:
        """Immutable manifest of the validated artifact pinned for this call."""
        ...

    def predict(self, normalized: NormalizedInput) -> float: ...


class DatabaseReadinessProbe(Protocol):
    def __call__(self) -> dict: ...


class KnowledgeUnavailableError(RuntimeError):
    """The pinned release or its retrieval connection is unavailable."""

    def __init__(self, *args, embedding_attempted=False):
        super().__init__(*args)
        self.embedding_attempted = embedding_attempted


@dataclass(frozen=True)
class KnowledgeRetrieval:
    release: str
    citations: tuple[KnowledgeCitation, ...]
    clauses: tuple[KnowledgeClause, ...]


class KnowledgeRetriever(Protocol):
    def search(self, question: str, as_of: date) -> KnowledgeRetrieval: ...


class VerificationConflict(RuntimeError):
    pass


class IdempotencyConflict(VerificationConflict):
    pass


@dataclass(frozen=True)
class SessionReceipt:
    session_id: str
    revision: int
    kb_version: str
    replayed: bool


@dataclass(frozen=True)
class TurnReceipt:
    turn_id: str
    session_id: str
    turn_index: int
    session_revision: int
    answer_code: str
    replayed: bool
