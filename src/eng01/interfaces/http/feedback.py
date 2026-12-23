"""Feedback endpoints reuse account credentials and database authorization."""
from uuid import UUID

from fastapi import HTTPException

from eng01.application import CaseUnauthenticated, VerifyConflict, VerifyMissing, VerifyUnavailable
from eng01.contracts import FeedbackCreate, FeedbackReceipt, FeedbackResolve
from .case_access import CaseId
from .verification import Bearer, Key, authenticate_bearer


def register_feedback(app, service):
    def execute(action, auth, request_id=None, feedback_id=None, key=None, payload=None):
        credential = authenticate_bearer(auth)
        try:
            return service.feedback(action, credential, request_id, feedback_id, key, payload)
        except CaseUnauthenticated:
            raise HTTPException(401, "Account credential required", headers={"WWW-Authenticate": "Bearer"}) from None
        except VerifyMissing:
            raise HTTPException(404, "Feedback unavailable") from None
        except VerifyConflict:
            raise HTTPException(409, "Feedback revision or idempotency conflict") from None
        except VerifyUnavailable:
            raise HTTPException(503, "Feedback storage unavailable") from None

    @app.post("/api/v1/scam/cases/{request_id}/feedback", response_model=FeedbackReceipt)
    def create(request_id: CaseId, payload: FeedbackCreate, credential: Bearer, key: Key):
        return execute("CREATE", credential, request_id=request_id, key=key, payload=payload)

    @app.get("/api/v1/scam/feedback/{feedback_id}", response_model=FeedbackReceipt)
    def read(feedback_id: UUID, credential: Bearer):
        return execute("READ", credential, feedback_id=feedback_id)

    @app.post("/api/v1/scam/feedback/{feedback_id}/resolve", response_model=FeedbackReceipt)
    def resolve(feedback_id: UUID, payload: FeedbackResolve, credential: Bearer, key: Key):
        return execute("RESOLVE", credential, feedback_id=feedback_id, key=key, payload=payload)
