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

    def feedback(self, action, credential, request_id, feedback_id, key, payload):
        result = self.store.feedback(
            credential=digest(credential), action=action, request_id=request_id, feedback_id=feedback_id,
            key=digest(key) if key else None, payload=payload.model_dump(mode="json") if payload else None,
        )
        errors = {"UNAUTHENTICATED": CaseUnauthenticated, "NOT_FOUND": VerifyMissing, "CONFLICT": VerifyConflict}
        if "error" in result:
            raise errors[result["error"]]()
        return result

    def history(self, credential, request_id=None, cursor=None, feedback_cursor=None):
        result = self.store.history(digest(credential), request_id, cursor, feedback_cursor)
        if result.get("error") == "UNAUTHENTICATED":
            raise CaseUnauthenticated()
        if result.get("error") == "NOT_FOUND":
            raise VerifyMissing()
        return result
