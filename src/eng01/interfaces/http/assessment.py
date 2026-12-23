"""Owned intake endpoints, versioned separately from the analysis response."""
from fastapi import HTTPException
from eng01.application import (
    AnalysisUnavailableError, CaseUnauthenticated, VerifyConflict, VerifyMissing, VerifyUnavailable,
)
from eng01.contracts import AssessmentCreate, AssessmentDetail, IntakeAssessment
from .case_access import CaseId
from .verification import Bearer, Key, authenticate_bearer


def register_assessment(app, service):
    def execute(work):
        try:
            return work()
        except CaseUnauthenticated:
            raise HTTPException(401, "Account credential required") from None
        except VerifyMissing:
            raise HTTPException(404, "Assessment unavailable") from None
        except VerifyConflict:
            raise HTTPException(409, "Assessment revision or idempotency conflict") from None
        except (VerifyUnavailable, AnalysisUnavailableError):
            raise HTTPException(503, "Assessment service unavailable") from None

    @app.post("/api/v1/scam/case-assessments", response_model=IntakeAssessment)
    def create(payload: AssessmentCreate, credential: Bearer, key: Key):
        token = authenticate_bearer(credential)
        return execute(lambda: service.execute(token, payload, key))

    @app.get("/api/v1/scam/case-assessments/{request_id}", response_model=AssessmentDetail)
    def read(request_id: CaseId, credential: Bearer):
        token = authenticate_bearer(credential)
        return execute(lambda: service.read(token, request_id))
