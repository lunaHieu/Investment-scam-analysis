"""Typed closed-content generation; private scope never belongs in provider payload."""
from datetime import datetime
from typing import Annotated,Literal
from pydantic import Field,model_validator,field_validator
import re
from .schemas import Contract,Explanation
Id=Annotated[str,Field(min_length=1,max_length=160)]
Section=Literal["suspected_pattern","extracted_evidences","regulatory_comparison","verification_checklist"]
class AllowedClaim(Contract):
    claim_id:Id
    section:Section
    target_alias:Literal["T1"]="T1"
    support_ids:tuple[Id,...]
    variants:tuple[tuple[Id,Annotated[str,Field(min_length=1,max_length=1000)]],...]
    required:bool=True
class GroundedGenerationRequest(Contract):
    owner_id:Id
    case_id:Id
    origin_turn_id:Id
    target_id:Id
    snapshot_hash:Id
    revision:Annotated[int,Field(strict=True,ge=1)]
    fact_ids:Annotated[tuple[Id,...],Field(min_length=1,max_length=32)]
    rule_ids:Annotated[tuple[Id,...],Field(min_length=1,max_length=38)]
    authorized:Literal[True]
    synthetic:Literal[True]
    data_right:Literal["LLM_OUTBOUND_ALLOWED"]
    valid_until:datetime
    claims:Annotated[tuple[AllowedClaim,...],Field(min_length=4,max_length=16)]
    prompt_version:Literal["b07-prompt-1"]="b07-prompt-1"
    @model_validator(mode="after")
    def aware(self):
        if self.valid_until.utcoffset() is None:raise ValueError("Timezone required")
        return self
class ClaimSelection(Contract):
    claim_id:Id
    variant_id:Id
    support_ids:tuple[Id,...]
class DraftSection(Contract):
    section:Section
    claims:Annotated[tuple[ClaimSelection,...],Field(max_length=16)]
class GroundedExplanationDraft(Contract):
    sections:Annotated[tuple[DraftSection,...],Field(min_length=4,max_length=4)]
class GenerationResponse(Contract):
    status:Literal["OK","REFUSED","ERROR","TIMEOUT"]
    error_code:Annotated[str,Field(pattern=r"^(HTTP_[45][0-9]{2}(_(SCHEMA|THINKING|KEY|BILLING|QUOTA))?|TRANSPORT_FAILURE|NETWORK_TIMEOUT|NETWORK_UNAVAILABLE|TLS_ERROR|INVALID_RESPONSE|INPUT_LIMIT|RETRY_AFTER_TOO_LONG|HTTP_REDIRECT)$")]|None=None
    retry_after_s:Annotated[float,Field(strict=True,ge=0,le=86400,allow_inf_nan=False)]|None=None
    draft:GroundedExplanationDraft|None=None
    request_id:str|None=None
    model_version:str|None=None
    input_tokens:Annotated[int,Field(strict=True,ge=0)]|None=None
    output_tokens:Annotated[int,Field(strict=True,ge=0)]|None=None
    @field_validator("request_id","model_version",mode="before")
    @classmethod
    def safe_metadata(cls,value):
        # Provider labels are untrusted trace fields, never arbitrary response/header text.
        if value is None:return None
        return value if isinstance(value,str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,159}",value) else None
class GenerationAttempt(Contract):
    attempt_id:Id
    dispatch_token:Id|None=None
    status:Literal["RESERVED","SENT","SUCCEEDED","FAILED","SENT_UNCONFIRMED"]
    replay:bool=False
    result:dict|None=None

class CoreExplain(Contract):
    expected_version:Annotated[int,Field(strict=True,ge=1)]
    target_id:Id
    include_explanation:bool=True

class CoreExplanationReceipt(Contract):
    request_id:Id
    target_id:Id
    state_version:Annotated[int,Field(strict=True,ge=1)]
    revision:Annotated[int,Field(strict=True,ge=1)]
    snapshot_hash:Id
    explanation:Explanation
