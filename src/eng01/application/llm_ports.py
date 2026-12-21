"""LLM outbound protocol, separate from the source-locked legacy extractor ports."""
from typing import Protocol
from eng01.contracts import GroundedGenerationRequest, GenerationResponse

class LanguageModelProvider(Protocol):
    def count_tokens(self, request: GroundedGenerationRequest, *, timeout_s: float) -> int: ...
    def generate(self, request: GroundedGenerationRequest, *, idempotency_key: str, timeout_s: float) -> GenerationResponse: ...
