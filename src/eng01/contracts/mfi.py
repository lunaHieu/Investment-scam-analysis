"""ENG-01 subset of the pinned MFI receiver; no Agent metadata on its wire."""
from typing import Annotated,Literal
from pydantic import Field,model_validator
from .schemas import Contract
Text=Annotated[str,Field(min_length=1,max_length=1000)]
class MfiTextLocator(Contract):
    start_char: Annotated[int,Field(ge=0,strict=True)]
    end_char: Annotated[int,Field(ge=1,strict=True)]
    @model_validator(mode='after')
    def ordered(self):
        if self.end_char<=self.start_char:raise ValueError('Invalid locator')
        return self
class MfiEvidence(Contract):
    evidence_id: Text
    source_id: Text
    label: Text
    detail: Text
    loc: MfiTextLocator
class MfiAttribution(Contract):
    attribution_id: Text
    evidence_ids: tuple[Text,...]
    method: Text
    label: Text
    value_label: Text
    limitation: Text
class AnalysisChannel(Contract):
    engine: Literal['ENG-01']='ENG-01'
    status: Literal['COMPLETED','DEGRADED','ABSTAINED','UNAVAILABLE','ERROR','NOT_SUBMITTED','OUT_OF_SCOPE']
    mode: Literal['TEXT','URL_CONTEXT'] | None=None
    priority: Literal['LOW','MEDIUM','HIGH'] | None=None
    score_type: Literal['calibrated_probability'] | None=None
    score: Annotated[float,Field(ge=0,le=1,allow_inf_nan=False)] | None=None
    threshold: None=None
    model_version: Text | None=None
    audio: None=None
    forgery_category: None=None
    latency_ms: Annotated[int,Field(ge=0,strict=True)] | None=None
    reason: Text
    warnings: tuple[Text,...]=()
    evidence: tuple[MfiEvidence,...]=()
    attributions: tuple[MfiAttribution,...]=()
    @model_validator(mode='after')
    def semantic_state(self):
        if self.status in ('COMPLETED','DEGRADED'):
            if self.mode is None or self.priority is None or self.score_type is None or self.score is None or self.model_version is None:raise ValueError('Released channel lacks calibrated data')
        elif any(v is not None for v in (self.priority,self.score_type,self.score)) or self.evidence or self.attributions:raise ValueError('Nonreleased channel cannot contain a score or evidence')
        return self
