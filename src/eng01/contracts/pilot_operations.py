"""Internal rehearsal commands carry metadata only."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class PilotControl(BaseModel):
    model_config=ConfigDict(extra='forbid',frozen=True)
    action: Literal['PAUSE','RESUME']
    expected_epoch: int=Field(ge=0)
    reason_code: str=Field(pattern=r'^[A-Z][A-Z0-9_]{0,63}$')
    lease_seconds: int=Field(default=1800,ge=1,le=1800)

class PilotIncident(BaseModel):
    model_config=ConfigDict(extra='forbid',frozen=True)
    reason_code: str=Field(pattern=r'^[A-Z][A-Z0-9_]{0,63}$')
    expected_revision: int=Field(default=0,ge=0)
    state: Literal['OPEN','CONTAINED','RESOLVED']='OPEN'
    evidence_ref: str|None=Field(None,pattern=r'^[a-f0-9]{64}$')
    next_block: Literal['B01','B02','B03','B04','B05','B06','B07','B08','B09','B10']|None=None
