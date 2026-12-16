"""Account bearer routes. Ownership is decided on the server for every request."""
from typing import Annotated

from fastapi import HTTPException, Path

from eng01.application import CaseUnauthenticated, VerifyConflict, VerifyMissing, VerifyUnavailable
from eng01.contracts import (
    CaseDeletion, CaseExport, CaseOperations, CaseRename, CaseVerificationToken, OwnedCase, TokenRevocation,
)
from .verification import Bearer, authenticate_bearer

CaseId = Annotated[str, Path(min_length=1, max_length=160, pattern=r"^[A-Za-z0-9_-]+$")]


def register_case_access(app, service):
    cases = "/api/v1/scam/cases/{request_id}"

    def execute(action, credential, request_id=None, payload=None):
        token = authenticate_bearer(credential)
        try:
            return service.execute(action, token, request_id, payload)
        except CaseUnauthenticated:
            raise HTTPException(401, "Account credential required", headers={"WWW-Authenticate": "Bearer"}) from None
        except VerifyMissing:
            raise HTTPException(404, "Case resource unavailable") from None
        except VerifyConflict:
            raise HTTPException(409, "Case revision conflict") from None
        except VerifyUnavailable:
            raise HTTPException(503, "Case storage unavailable") from None

    @app.get(cases, response_model=OwnedCase)
    def read(request_id: CaseId, credential: Bearer):
        return execute("READ", credential, request_id)

    @app.patch(cases, response_model=OwnedCase)
    def rename(request_id: CaseId, payload: CaseRename, credential: Bearer):
        return execute("RENAME", credential, request_id, payload)

    @app.delete(cases, response_model=CaseDeletion)
    def delete(request_id: CaseId, credential: Bearer):
        return execute("DELETE", credential, request_id)

    @app.get(cases + "/export", response_model=CaseExport)
    def export(request_id: CaseId, credential: Bearer):
        return execute("EXPORT", credential, request_id)

    @app.post(cases + "/verification-token", response_model=CaseVerificationToken)
    def issue(request_id: CaseId, credential: Bearer):
        return execute("ISSUE", credential, request_id)

    @app.delete(cases + "/verification-token", response_model=TokenRevocation)
    def revoke(request_id: CaseId, credential: Bearer):
        return execute("REVOKE", credential, request_id)

    @app.get("/api/v1/ops/case-access", response_model=CaseOperations)
    def ops_summary(credential: Bearer):
        return execute("OPS", credential)
