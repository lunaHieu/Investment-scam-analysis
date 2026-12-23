"""An unstamped development composition is not a ProductReleaseManifest."""
import json
from hashlib import sha256
from typing import Annotated,Literal
from pydantic import Field
from .schemas import Contract
from .product_release import ComponentPin,CapabilityState
class CapabilityResponse(Contract):
    release_id: str
    scope: Literal['SOFTWARE_INTERNAL','EXPERIMENTAL_PILOT','PRODUCTION']
    capabilities: tuple[CapabilityState,...]
class RuntimeDescriptor(Contract):
    release_id: str
    scope: Literal['SOFTWARE_INTERNAL']='SOFTWARE_INTERNAL'
    policy_version: str='b08-development-1'
    components: tuple[ComponentPin,...]
    build_commit: Annotated[str,Field(pattern='^[a-f0-9]{40}$')] | None=None
    def review_digest(self):return sha256(json.dumps(self.model_dump(mode='json'),sort_keys=True,separators=(',',':')).encode()).hexdigest()
