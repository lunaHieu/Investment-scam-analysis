"""Ports owned by use cases; implementations are injected at composition time."""
from typing import Protocol
from dataclasses import dataclass


class DatabaseReadinessProbe(Protocol):
    def __call__(self) -> dict: ...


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
