"""Internal admin read models and finite simulation inputs."""
from datetime import datetime
from typing import Annotated,Literal
from pydantic import Field,model_validator
from .schemas import Contract
class AdminQuery(Contract):
    section: Literal['session','ops','sessions','agentops','sources','releases','audit','feedback','catalog','policy']
    subject: Annotated[str,Field(max_length=160)] | None=None
    kind: Literal['model','evaluation','data','policy','integration','KN','PRODUCT'] | None=None
    state: Annotated[str,Field(max_length=64)] | None=None
    search: Annotated[str,Field(max_length=160)] | None=None
    offset: Annotated[int,Field(ge=0,le=100000)]=0
    as_of: datetime | None=None
    snapshot_id: str | None=None
class AdminPage(Contract):
    items: tuple[dict,...]
    total: int
    offset: int
    next_offset: int | None
    as_of: datetime
    applied_filters: dict
    summary: dict
    snapshot_id: str
class CatalogRecord(Contract):
    kind: Literal['model','evaluation','data','policy','integration']
    id: Annotated[str,Field(pattern='^[A-Za-z0-9_.:-]{1,160}$')]
    provenance: Literal['ACTUAL','SYNTHETIC']
    rights_record: Annotated[str,Field(min_length=1,max_length=2000)]
    metadata: dict
    @model_validator(mode='after')
    def bounded(self):
        import json,math
        raw=json.dumps(self.metadata,allow_nan=False)
        if len(raw)>50000:raise ValueError('Metadata too large')
        if self.kind=='policy':
            m=self.metadata
            if set(m)!={'medium','high'} or any(type(m[k]) not in (int,float) for k in m) or not 0<=m['medium']<m['high']<=100:
                raise ValueError('Finite policy thresholds required')
            if self.provenance!='SYNTHETIC':raise ValueError('Simulator policy only')
        if self.kind=='evaluation':
            if not all(k in self.metadata for k in ('split_sha256','cohort','metric_version','policy','sample_count','metrics')):
                raise ValueError('Evaluation provenance missing')
            if type(self.metadata['sample_count']) is not int or self.metadata['sample_count']<0:raise ValueError('Bad sample count')
        return self
class PolicyComparison(Contract):
    first: Annotated[str,Field(pattern='^[A-Za-z0-9_.:-]{1,160}$')]
    second: Annotated[str,Field(pattern='^[A-Za-z0-9_.:-]{1,160}$')]
    score: Annotated[float,Field(ge=0,le=100,allow_inf_nan=False)]
    idempotency_key: Annotated[str,Field(min_length=1,max_length=128)]
