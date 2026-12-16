"""Opt-in routes. The raw bearer and idempotency key are never persisted."""
from typing import Annotated
from uuid import UUID

from fastapi import Header, HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from eng01.application import VerifyConflict, VerifyMissing, VerifyUnavailable
from eng01.contracts import VerificationAnswer, VerificationChange, VerificationReceipt, VerificationStart

Key = Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=128,
                           pattern=r"^[A-Za-z0-9_.~-]+$")]
Bearer = Annotated[HTTPAuthorizationCredentials | None, Security(HTTPBearer(auto_error=False))]


def authenticate_bearer(auth):
    token = auth.credentials if auth else ""
    if not (43 <= len(token) <= 128 and token.isascii()
            and all(c.isalnum() or c in "-_" for c in token)):
        raise HTTPException(401, "Bearer credential required", headers={"WWW-Authenticate": "Bearer"})
    return token


def register_verification(app, service):
    prefix = "/api/v1/scam/verify"

    def execute(action, identifier, auth, key=None, payload=None):
        token = authenticate_bearer(auth)
        try:
            return service.execute(action, identifier, token, key, payload)
        except VerifyMissing:
            raise HTTPException(404, "Verification resource unavailable") from None
        except VerifyConflict:
            raise HTTPException(409, "Verification transition conflicts with current state") from None
        except VerifyUnavailable:
            raise HTTPException(503, "Verification storage unavailable") from None

    @app.post(prefix + "/start", response_model=VerificationReceipt)
    def start(payload: VerificationStart, credential: Bearer, key: Key):
        return execute("START", payload.request_id, credential, key, payload)

    @app.get(prefix + "/{session_id}", response_model=VerificationReceipt)
    def read(session_id: UUID, credential: Bearer):
        return execute("READ", session_id, credential)

    @app.post(prefix + "/{session_id}/answer", response_model=VerificationReceipt)
    def answer(session_id: UUID, payload: VerificationAnswer, credential: Bearer, key: Key):
        return execute("ANSWER", session_id, credential, key, payload)

    @app.patch(prefix + "/{session_id}/answer", response_model=VerificationReceipt)
    def edit(session_id: UUID, payload: VerificationAnswer, credential: Bearer, key: Key):
        return execute("EDIT", session_id, credential, key, payload)

    @app.post(prefix + "/{session_id}/stop", response_model=VerificationReceipt)
    def stop(session_id: UUID, payload: VerificationChange, credential: Bearer, key: Key):
        return execute("STOP", session_id, credential, key, payload)

    @app.post(prefix + "/{session_id}/cancel", response_model=VerificationReceipt)
    def cancel(session_id: UUID, payload: VerificationChange, credential: Bearer, key: Key):
        return execute("CANCEL", session_id, credential, key, payload)
