"""Immutable original-source and normalization DTOs; no I/O or scoring."""
import unicodedata
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from .schemas import Contract, validate_url


class Source(Contract):
    source_id: Annotated[str, Field(min_length=1)]
    kind: Literal["TEXT", "URL"]
    content: Annotated[str, Field(min_length=1, max_length=10000)]

    @model_validator(mode="after")
    def valid_content(self) -> Self:
        if self.kind == "URL":
            validate_url(self.content)
        return self


class SourceInterval(Contract):
    start: Annotated[int, Field(ge=0, strict=True)]
    end: Annotated[int, Field(ge=1, strict=True)]

    @model_validator(mode="after")
    def positive_interval(self) -> Self:
        if self.end <= self.start:
            raise ValueError("A source interval must have positive length")
        return self


class NormalizedTextContext(Contract):
    source: Source
    normalized_text: str
    original_intervals: tuple[SourceInterval, ...]
    word_count: Annotated[int, Field(ge=0, strict=True)]
    char_count: Annotated[int, Field(ge=0, strict=True)]

    @model_validator(mode="after")
    def consistent_context(self) -> Self:
        if self.source.kind != "TEXT":
            raise ValueError("Normalized text requires a TEXT source")
        expected = unicodedata.normalize("NFC", " ".join(self.source.content.split()))
        if self.normalized_text != expected:
            raise ValueError("Normalized text must match NFC and whitespace normalization")
        if self.char_count != len(self.normalized_text) or self.word_count != len(self.normalized_text.split()):
            raise ValueError("Normalized text counts disagree")
        if len(self.original_intervals) != self.char_count:
            raise ValueError("Each normalized code point requires one source interval")
        if any(interval.end > len(self.source.content) for interval in self.original_intervals):
            raise ValueError("A source interval exceeds the original source")
        return self
