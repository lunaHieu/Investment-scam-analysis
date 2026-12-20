"""Structured requirements used by the offline reference pipeline."""
from dataclasses import dataclass
from datetime import date
from typing import Literal


@dataclass(frozen=True)
class ReferenceRequirement:
    requirement_id: str
    text: str
    source_start: int
    source_end: int
    context: str
    subject: str | None
    as_of: date
    evidence_kind: Literal["LEGAL_RULE", "CASE_RECORD", "PRODUCT_TERMS", "OUT_OF_SCOPE", "UNRESOLVED"]
    aspects: frozenset[str]
    missing: tuple[str, ...]
    conditions: tuple[str, ...] = ()


@dataclass(frozen=True)
class RequirementSupport:
    requirement: ReferenceRequirement
    citation_ids: tuple[str, ...]
    reason: str | None
