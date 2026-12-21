"""LLM outbound protocol, separate from the source-locked legacy extractor ports."""
from typing import Protocol
from eng01.contracts import GroundedGenerationRequest, GenerationResponse

class ProviderCallFailure(RuntimeError):
    """Safe machine code only; never an upstream body, URL or credential."""
    def __init__(self,code,*,retry_after_s=None):
        self.public_code=code;self.retry_after_s=retry_after_s
        super().__init__(code)

class LanguageModelProvider(Protocol):
    def count_tokens(self, request: GroundedGenerationRequest, *, timeout_s: float) -> int: ...
    def generate(self, request: GroundedGenerationRequest, *, idempotency_key: str, timeout_s: float) -> GenerationResponse: ...
