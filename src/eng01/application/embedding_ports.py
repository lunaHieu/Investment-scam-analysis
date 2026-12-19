"""Encoder port for offline KN indexing; runtime provider dependencies stay outside."""
from typing import Protocol
from eng01.contracts import EmbeddingProfile,EmbeddingDocument,EmbeddingQuery

class EmbeddingProvider(Protocol):
    profile: EmbeddingProfile

    def encode_documents(self,documents:tuple[EmbeddingDocument,...])->tuple[tuple[float,...],...]: ...
    def encode_query(self,text:str)->EmbeddingQuery: ...
