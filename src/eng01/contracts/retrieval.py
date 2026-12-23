"""Bounded metadata for a general reference lookup."""
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from .schemas import Contract, Version

Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
RetrievalMode = Literal["R0_FUSION", "R0_FTS", "R1", "R2", "R3"]
Reason = Literal[
    "QUERY_UNRESOLVED", "NOT_NEEDED", "NOT_CONFIGURED", "NO_CANDIDATE",
    "PARTIAL_SUPPORT", "RETRIEVAL_UNAVAILABLE", "SCOPE_CHANGED", "STALE_SNAPSHOT",
]


class RetrievalScope(Contract):
    corpus_release: Literal["kn-uts-vlc-v1", "kn-b05-block-b-v2"]
    corpus_digest: Digest
    rights_digest: Digest
    policy_digest: Digest
    mode: RetrievalMode
    vector_release: Version | None = None
    profile: Version | None = None

    @model_validator(mode="after")
    def coherent(self) -> Self:
        dense = self.mode in {"R1", "R2", "R3"}
        if dense != bool(self.vector_release) or dense != bool(self.profile):
            raise ValueError("Inconsistent vector scope")
        return self


class CandidateTrace(Contract):
    chunk_id: Annotated[str, Field(pattern=r"^[a-z0-9_-]{1,80}$")]
    rank: Annotated[int, Field(ge=1, le=5)]
    score: Annotated[float, Field(allow_inf_nan=False)]
    disposition: Literal["RETURNED", "NOT_RETURNED"]


class QueryTrace(Contract):
    executed_mode: RetrievalMode | None = Field(default=None, exclude_if=lambda value: value is None)
    fallback_reason: Literal["ENCODER_UNAVAILABLE"] | None = Field(default=None, exclude_if=lambda value: value is None)
    status: Literal["EVIDENCE_FOUND", "PARTIAL_EVIDENCE", "NO_EVIDENCE"]
    candidates: Annotated[tuple[CandidateTrace, ...], Field(max_length=5)] = ()
    returned_ids: Annotated[tuple[Annotated[str, Field(pattern=r"^[a-z0-9_-]{1,80}$")], ...],
                            Field(max_length=3)]


class RetrievalTrace(Contract):
    query_plan_version: Literal["reference-plan-v1"] = "reference-plan-v1"
    scope: RetrievalScope | None = None
    executed_mode: RetrievalMode | None = None
    planned_queries: Annotated[int, Field(strict=True, ge=0, le=3)] = 0
    logical_calls: Literal[0, 1] = 0
    subqueries: Annotated[int, Field(strict=True, ge=0, le=3)] = 0
    embedding_attempts: Annotated[int, Field(strict=True, ge=0, le=3)] = 0
    cache_hit: bool = False
    queries: Annotated[tuple[QueryTrace, ...], Field(max_length=3)] = ()
    elapsed_ms: Annotated[int, Field(ge=0)]
    reason: Reason | None = None
    unresolved_intents: Annotated[tuple[Annotated[str, Field(pattern=r"^[A-Z_]{1,40}$")], ...],
                                  Field(max_length=40)] = ()

    @model_validator(mode="after")
    def coherent(self) -> Self:
        if not self.embedding_attempts <= self.subqueries <= self.planned_queries:
            raise ValueError("Invalid lookup counts")
        if self.logical_calls != int(bool(self.subqueries)) or (self.cache_hit and self.subqueries):
            raise ValueError("Invalid logical lookup")
        if bool(self.subqueries) != bool(self.executed_mode):
            raise ValueError("Missing executed mode")
        if self.executed_mode and (not self.scope or self.scope.mode != self.executed_mode):
            if not (self.scope and self.scope.mode == "R2" and self.executed_mode == "R0_FTS"
                    and len(self.queries) == self.subqueries
                    and all(q.executed_mode == "R0_FTS" and q.fallback_reason for q in self.queries)):
                raise ValueError("Executed mode disagrees with scope")
        if len(self.queries) > (self.planned_queries if self.cache_hit else self.subqueries):
            raise ValueError("Too many query results")
        if self.scope and self.scope.mode in {"R0_FTS", "R0_FUSION"} and self.embedding_attempts:
            raise ValueError("Lexical retrieval cannot embed")
        return self
