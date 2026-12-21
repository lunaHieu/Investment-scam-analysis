from typing import Annotated,Literal
from uuid import UUID
from pydantic import Field,AwareDatetime
from .schemas import Contract
from .shadow_routing import ProcessingStatus,RiskMaturity,RiskLevel
class BatchReceipt(Contract):
    job_id: str
    status: Literal['QUEUED','RUNNING','SUCCEEDED','PARTIAL','FAILED','CANCELLED','EXPIRED']
    replay: bool=False
class OperationsFilter(Contract):
    trace_id: UUID | None=None
    route: Annotated[str,Field(max_length=160,pattern=r'^[A-Za-z0-9/{}/_.:-]+$')] | None=None
    status: Annotated[int,Field(ge=100,le=599)] | None=None
    from_: AwareDatetime | None=Field(None,alias='from')
    until: AwareDatetime | None=None
class BatchTargetSummary(Contract):
    target_id: str
    risk_level: RiskLevel | None
    processing_status: ProcessingStatus
    risk_maturity: RiskMaturity
class BatchRowResult(Contract):
    request_id: str
    intake_state: Literal['CONTEXT_REVIEW_REQUIRED','MODEL_UNAVAILABLE','ABSTAINED']
    release_id: str
    assessment_id: str | None=None
    targets: tuple[BatchTargetSummary,...]=()
class BatchRowReceipt(Contract):
    row_id: str
    status: Literal['QUEUED','RUNNING','COMPLETED','INVALID','UNAVAILABLE','FAILED','CANCELLED','EXPIRED']
    error_code: Literal['VALIDATION_ERROR','COMPONENT_UNAVAILABLE','PROCESSING_UNAVAILABLE','RELEASE_UNAVAILABLE'] | None=None
    result: BatchRowResult | None=None
class BatchDetail(Contract):
    job_id: str
    status: Literal['QUEUED','RUNNING','SUCCEEDED','PARTIAL','FAILED','CANCELLED','EXPIRED']
    rows: tuple[BatchRowReceipt,...]
    binding: dict
class BatchListItem(Contract):
    job_id: str
    status: Literal['QUEUED','RUNNING','SUCCEEDED','PARTIAL','FAILED','CANCELLED','EXPIRED']
    created_at: AwareDatetime
    expires_at: AwareDatetime
class BatchList(Contract):
    jobs: tuple[BatchListItem,...]
class OperationSpan(Contract):
    trace_id: str
    method: Literal['GET','POST','PATCH','DELETE','PUT','OTHER']
    route: str
    status: Annotated[int,Field(ge=100,le=599)]
    duration_ms: Annotated[float,Field(ge=0,allow_inf_nan=False)]
    created_at: AwareDatetime
    release_id: str | None=None
    snapshot_hash: str | None=None
    state_version: int | None=None
    stop_code: str | None=None
    phase: Literal['HTTP_HANDLER']
class OperationsPage(Contract):
    total: Annotated[int,Field(ge=0)]
    errors: Annotated[int,Field(ge=0)]
    error_rate: Annotated[float,Field(ge=0,le=1,allow_inf_nan=False)] | None
    mean_duration_ms: Annotated[float,Field(ge=0,allow_inf_nan=False)] | None
    items: tuple[OperationSpan,...]
    truncated: bool
