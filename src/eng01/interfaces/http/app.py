"""HTTP transport only: use cases are injected by the composition root."""
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from eng01.application import AnalysisService, HealthService, ModelUnavailableError
from eng01.contracts import AnalyzeRequest, EngineResponse, Problem


def create_app(health_service: HealthService, analysis_service: AnalysisService) -> FastAPI:
    app = FastAPI(title="ENG01", version=health_service.engine_version)
    app.openapi_version = "3.1.0"

    @app.middleware("http")
    async def prevent_cache(request: Request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Request-ID"] = str(uuid4())
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_input(request: Request, exc: RequestValidationError):
        malformed = any(error["type"] == "json_invalid" for error in exc.errors())
        problem = Problem(code="INVALID_JSON" if malformed else "VALIDATION_ERROR",
                          message="Invalid JSON body." if malformed else "Invalid text/URL input or unsupported request fields.")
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

    return app
