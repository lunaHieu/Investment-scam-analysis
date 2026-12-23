"""Internal mutation envelopes contain concurrency expectations, never an actor."""
from typing import Annotated
from pydantic import AwareDatetime,Field,field_validator,model_validator
from .schemas import Contract,validate_url
class ReleaseMutation(Contract):
    expected_revision: Annotated[int,Field(ge=0,strict=True)]
    expected_digest: Annotated[str,Field(pattern='^[a-f0-9]{64}$')] | None=None
    reason_code: Annotated[str,Field(pattern='^[A-Z0-9_]{1,64}$')]
    document: dict | None=None
class ReleaseReceipt(Contract):
    subject_id: str
    state: Annotated[str,Field(pattern='^(DRAFT|PENDING_REVIEW|APPROVED|PUBLISHED|REJECTED|REVOKED)$')]
    revision: Annotated[int,Field(ge=1)]
    digest: Annotated[str,Field(pattern='^[a-f0-9]{64}$')]
    document: dict | None=None
class KnowledgeDraftDocument(Contract):
    source_id: Annotated[str,Field(min_length=1,max_length=160)]
    title: Annotated[str,Field(min_length=1,max_length=1000)]
    text: Annotated[str,Field(min_length=1,max_length=10000)]
    source_url: Annotated[str,Field(min_length=1,max_length=2048)]
    source_locator: Annotated[str,Field(min_length=1,max_length=1000)]
    rights_record: Annotated[str,Field(min_length=1,max_length=4000)]
    @field_validator('source_url')
    @classmethod
    def official_url(cls,value):return validate_url(value)
class KnowledgeReleaseDraft(Contract):
    rights_until: AwareDatetime
    documents: Annotated[tuple[KnowledgeDraftDocument,...],Field(min_length=1,max_length=100)]
    @model_validator(mode='after')
    def unique_sources(self):
        if len({d.source_id for d in self.documents})!=len(self.documents):raise ValueError('Duplicate licensed source')
        return self
