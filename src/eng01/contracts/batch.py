from typing import Annotated,Literal
from pydantic import Field,AwareDatetime
from .schemas import Contract
class BatchReceipt(Contract):
    job_id: str
    status: Literal['QUEUED','RUNNING','SUCCEEDED','PARTIAL','FAILED','CANCELLED','EXPIRED']
    replay: bool=False
class OperationsFilter(Contract):
    route: Annotated[str,Field(max_length=160,pattern=r'^[A-Za-z0-9/{}/_.:-]+$')] | None=None
    status: Annotated[int,Field(ge=100,le=599)] | None=None
    from_: AwareDatetime | None=Field(None,alias='from')
    until: AwareDatetime | None=None
