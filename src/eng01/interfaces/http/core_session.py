"""Opt-in internal transport, owner bearer only. No caller-supplied scores/config."""
from fastapi import HTTPException

from eng01.application import CoreMissing, CoreConflict, CoreUnavailable
from eng01.contracts import CoreAnswer, CoreEvaluate, CoreReceipt, CoreTimeline, CoreFactUpdate, AgentState,CoreExplain,CoreExplanationReceipt
from .verification import Bearer, Key, authenticate_bearer


def register_core_session(app, service):
    prefix = "/internal/v1/core/cases/{request_id}/session"

    def run(action, request_id, credential, key=None, payload=None):
        token = authenticate_bearer(credential)
        try:
            if action == "TIMELINE":
                return service.timeline(request_id, token)
            if action == "FACT_READ":
                return service.facts(request_id, token)
            if action == "EXPLAIN":
                return service.explain(request_id,token,payload)
            return service.execute(action, request_id, token, key, payload)
        except CoreMissing:
            raise HTTPException(404, "CORE session unavailable") from None
        except CoreConflict:
            raise HTTPException(409, "CORE session transition conflicts with current state") from None
        except CoreUnavailable:
            raise HTTPException(503, "CORE session storage or checkpoint unavailable") from None

    @app.post(prefix, response_model=CoreReceipt, include_in_schema=False)
    def start(request_id: str, payload: CoreEvaluate, credential: Bearer, key: Key):
        if payload.expected_version != 0:
            raise HTTPException(409, "CORE session already started or invalid initial version")
        return run("EVALUATE", request_id, credential, key, payload)

    @app.get(prefix, response_model=CoreReceipt, include_in_schema=False)
    def read(request_id: str, credential: Bearer):
        return run("READ", request_id, credential)

    @app.put(prefix, response_model=CoreReceipt, include_in_schema=False)
    def update(request_id: str, payload: CoreEvaluate, credential: Bearer, key: Key):
        if payload.expected_version < 1:
            raise HTTPException(409, "An existing CORE session version is required")
        return run("EVALUATE", request_id, credential, key, payload)

    @app.post(prefix + "/answers", response_model=CoreReceipt, include_in_schema=False)
    def answer(request_id: str, payload: CoreAnswer, credential: Bearer, key: Key):
        return run("ANSWER", request_id, credential, key, payload)


    @app.get(prefix + "/timeline", response_model=CoreTimeline, include_in_schema=False)
    def timeline(request_id: str, credential: Bearer):
        return run("TIMELINE", request_id, credential)

    @app.get(prefix + "/facts", response_model=AgentState, include_in_schema=False)
    def facts(request_id: str, credential: Bearer):
        return run("FACT_READ", request_id, credential)

    @app.post(prefix + "/facts", response_model=CoreReceipt, include_in_schema=False)
    def update_facts(request_id: str, payload: CoreFactUpdate, credential: Bearer, key: Key):
        return run("FACTS", request_id, credential, key, payload)

    @app.post(prefix + "/explanation", response_model=CoreExplanationReceipt, include_in_schema=False)
    def explanation(request_id:str,payload:CoreExplain,credential:Bearer):
        return run("EXPLAIN",request_id,credential,payload=payload)
