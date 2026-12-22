"""HTTP transport only: use cases are injected by the composition root."""
from uuid import uuid4
from time import perf_counter,monotonic
import asyncio
from fastapi.concurrency import run_in_threadpool

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from eng01.application import (
    AgentKnowledgeService, AnalysisService, AnalysisUnavailableError, CaseAssessmentService, CaseAccessService, HealthService,
    KnowledgeUnavailableError, ModelUnavailableError, UnsupportedProfileError, VerificationService, CoreSessionService,
)
from eng01.application import operation_deadline
from .verification import register_verification
from .case_access import register_case_access
from .feedback import register_feedback
from .assessment import register_assessment
from .core_session import register_core_session
from .releases import register_releases
from .batch import register_batch
from .operations import register_operations

from eng01.contracts import AnalyzeRequest, EngineResponse, KnowledgeAnswer, KnowledgeQuestion, Problem,CapabilityResponse


def create_app(
    health_service: HealthService, analysis_service: AnalysisService,
    agent_knowledge_service: AgentKnowledgeService | None = None,
    verification_service: VerificationService | None = None,
    case_access_service: CaseAccessService | None = None,
    assessment_service: CaseAssessmentService | None = None,
    core_session_service: CoreSessionService | None = None,
    capability_service=None,
    release_admin_service=None,
    batch_service=None,
    operations_service=None,
    admin_workbench_service=None,
    pilot_operations_service=None,
) -> FastAPI:
    app = FastAPI(title="ENG01", version=health_service.engine_version)
    app.openapi_version = "3.1.0"
    if pilot_operations_service is not None:
        from .pilot_operations import register_pilot_operations
        register_pilot_operations(app,pilot_operations_service)
    if admin_workbench_service is not None:
        from .admin_workbench import register_admin_workbench
        register_admin_workbench(app,admin_workbench_service)
    if release_admin_service is not None:register_releases(app,release_admin_service)
    if batch_service is not None:register_batch(app,batch_service)
    if operations_service is not None:register_operations(app,operations_service)
    if capability_service is not None:
        @app.get('/api/v1/scam/capabilities',response_model=CapabilityResponse)
        def capabilities():return capability_service.execute()

    @app.middleware("http")
    async def prevent_cache(request: Request, call_next):
        trace_id=str(uuid4());started=perf_counter()
        request.state.trace_id=trace_id
        budget=3. if request.url.path.endswith('/session/explanation') else .5
        deadline=monotonic()+budget
        token=operation_deadline.set(deadline) if operations_service is not None else None
        try:
            try:response = await call_next(request)
            except Exception:
                if operations_service is None:raise
                response=JSONResponse(status_code=500,content=Problem(code='INTERNAL_ERROR',message='The request could not be completed.').model_dump())
                request.state.stop_code='INTERNAL_ERROR'
            response.headers["Cache-Control"] = "no-store"
            response.headers["X-Request-ID"] = trace_id
            if operations_service is not None:
                credential=request.headers.get('Authorization','')
                credential=credential[7:] if credential.startswith('Bearer ') else None
                metadata={'credential':credential,'trace_id':trace_id,'method':request.method,
                    'route':getattr(request.scope.get('route'),'path','UNMATCHED'),'status':response.status_code,
                    'request_id':request.path_params.get('request_id'),'duration_ms':(perf_counter()-started)*1000,
                    'stop_code':getattr(request.state,'stop_code',{400:'INVALID_REQUEST',401:'UNAUTHENTICATED',403:'FORBIDDEN',404:'NOT_FOUND',409:'CONFLICT',413:'PAYLOAD_TOO_LARGE',422:'VALIDATION_ERROR',429:'QUOTA',503:'UNAVAILABLE'}.get(response.status_code))}
                try:
                    remaining=deadline-monotonic()
                    if remaining<=0:raise TimeoutError()
                    await asyncio.wait_for(run_in_threadpool(lambda:operations_service.observe(**metadata)),timeout=remaining)
                except Exception:response.headers['X-Trace-Status']='UNAVAILABLE'
            return response
        finally:
            if token is not None:operation_deadline.reset(token)

    @app.exception_handler(RequestValidationError)
    async def invalid_input(request: Request, exc: RequestValidationError):
        malformed = any(error["type"] == "json_invalid" for error in exc.errors())
        problem = Problem(code="INVALID_JSON" if malformed else "VALIDATION_ERROR",
                          message="Invalid JSON body." if malformed else "Invalid text/URL input or unsupported request fields.")
        request.state.stop_code=problem.code
        return JSONResponse(status_code=400 if malformed else 422, content=problem.model_dump())

    @app.get("/api/v1/scam/health")
    def health():
        return health_service.execute()

    @app.post("/api/v1/scam/analyze", response_model=EngineResponse,
              responses={400: {"model": Problem}, 422: {"model": Problem}, 503: {"model": Problem}})
    def analyze(payload: AnalyzeRequest):
        try:
            return analysis_service.execute(payload)
        except ModelUnavailableError:
            return JSONResponse(status_code=503, content=Problem(
                code="MODEL_UNAVAILABLE", message="No trained and calibrated model has been installed."
            ).model_dump())
        except UnsupportedProfileError:
            return JSONResponse(status_code=422, content=Problem(
                code="UNSUPPORTED_PROFILE", message="The installed model does not support this input profile."
            ).model_dump())
        except AnalysisUnavailableError:
            return JSONResponse(status_code=503, content=Problem(
                code="ANALYSIS_UNAVAILABLE", message="Required analysis components are unavailable or returned an invalid result."
            ).model_dump())

    if agent_knowledge_service is not None:
        @app.post("/api/v1/agent/knowledge-preview", response_model=KnowledgeAnswer,
                  responses={400: {"model": Problem}, 422: {"model": Problem}, 503: {"model": Problem}})
        def knowledge_preview(payload: KnowledgeQuestion):
            try:
                return agent_knowledge_service.execute(payload)
            except KnowledgeUnavailableError:
                return JSONResponse(status_code=503, content=Problem(
                    code="KNOWLEDGE_UNAVAILABLE", message="The knowledge release could not be queried."
                ).model_dump())

    if verification_service is not None:
        register_verification(app, verification_service)

    if case_access_service is not None:
        register_case_access(app, case_access_service)
        register_feedback(app, case_access_service)

    if assessment_service is not None:
        register_assessment(app, assessment_service)

    if core_session_service is not None:
        register_core_session(app, core_session_service)

    return app
