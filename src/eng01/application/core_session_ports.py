"""Persistent CORE checkpoint boundary; infrastructure owns the I/O."""
from typing import Protocol


class CoreMissing(Exception):
    """No live owner grant or session data exists."""


class CoreConflict(Exception):
    """Idempotency, generation or pending-question conflict."""


class CoreUnavailable(Exception):
    """Store or checkpoint incompatible; never a default risk score."""


class CoreSessionStore(Protocol):
    def load(self, request_id: str, credential: str, key: str | None = None) -> dict: ...
    def commit(self, request_id: str, credential: str, key: str, payload_hash: str,
               expected: int, snapshot: dict, receipt: dict) -> dict: ...
