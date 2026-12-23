"""Offline software evidence envelope. Never grants runtime activation."""
from typing import Annotated, Literal
from pydantic import Field
from .schemas import Contract
from .product_release import Sha256


class EvidenceFile(Contract):
    gate: str
    path: str
    sha256: Sha256


class ReleaseEvidence(Contract):
    schema_version: Literal['b11-evidence-1']
    source_commit: Annotated[str, Field(pattern=r'^[a-f0-9]{40}$')]
    profile: Literal['SOFTWARE_INTERNAL']
    policy_sha256: Sha256
    flags: dict[str, bool]
    gates: tuple[EvidenceFile, ...]
    pins: dict[str, str]
    environment: dict
    artifacts: dict[str, Sha256]
    remote_ci: Literal['CONFIGURED_NOT_RUN']
    production_eligible: Literal[False]
