"""Issue scoped opaque credentials after database authorization."""
from secrets import token_urlsafe

from .verification import VerifyConflict, VerifyMissing, digest


class CaseUnauthenticated(Exception):
    """No live principal matched the credential."""


class CaseAccessService:
    def __init__(self, store):
        self.store = store

    def execute(self, action, credential, request_id=None, rename=None):
        issued = token_urlsafe(32) if action == "ISSUE" else None
        result = self.store.case_access(
            credential=digest(credential), action=action, request_id=request_id,
            label=rename.label if rename else None, expected=rename.expected_revision if rename else None,
            child=digest(issued) if issued else None,
        )
        errors = {"UNAUTHENTICATED": CaseUnauthenticated, "NOT_FOUND": VerifyMissing, "CONFLICT": VerifyConflict}
        if "error" in result:
            raise errors[result["error"]]()
        if issued:
            result["token"] = issued
        return result
