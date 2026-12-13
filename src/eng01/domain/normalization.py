"""Local input normalization with conservative original-source provenance."""
import re
import unicodedata
from collections.abc import Iterator
from dataclasses import dataclass

from eng01.contracts import (
    AnalyzeRequest, NormalizedTextContext, Profile, Source, SourceInterval, validate_url,
)


@dataclass(frozen=True)
class UrlOccurrence:
    source_id: str
    value: str
    start: int
    end: int


@dataclass(frozen=True)
class NormalizedInput:
    sources: tuple[Source, ...]
    text_context: NormalizedTextContext | None
    urls: tuple[UrlOccurrence, ...]
    profile: Profile

    @property
    def has_url(self) -> bool:
        return bool(self.urls)


def _nfc_units(raw: str) -> Iterator[tuple[str, SourceInterval]]:
    """Yield normalized units and their enclosing original code-point interval.

    Combining marks stay with their starter. Zero-combining-class characters
    that interact under NFC (including Hangul Jamo) must stay together too.
    """
    start = 0
    characters: list[str] = []
    for index, character in enumerate(raw):
        first_decomposed = unicodedata.normalize("NFD", character)[0]
        if characters and unicodedata.combining(first_decomposed) == 0:
            current = "".join(characters)
            separate = unicodedata.normalize("NFC", current) + unicodedata.normalize("NFC", character)
            if unicodedata.normalize("NFC", current + character) == separate:
                yield unicodedata.normalize("NFC", current), SourceInterval(start=start, end=index)
                start = index
                characters = []
        characters.append(character)
    if characters:
        yield unicodedata.normalize("NFC", "".join(characters)), SourceInterval(start=start, end=len(raw))


def normalize_text(source: Source) -> NormalizedTextContext:
    if source.kind != "TEXT":
        raise ValueError("Text normalization requires a TEXT source")
    output: list[str] = []
    intervals: list[SourceInterval] = []
    pending_space: SourceInterval | None = None
    for unit, interval in _nfc_units(source.content):
        for character in unit:
            if character.isspace():
                pending_space = SourceInterval(
                    start=min(pending_space.start, interval.start) if pending_space else interval.start,
                    end=max(pending_space.end, interval.end) if pending_space else interval.end,
                )
                continue
            if pending_space is not None:
                if output:
                    output.append(" ")
                    intervals.append(pending_space)
                pending_space = None
            output.append(character)
            intervals.append(interval)
    normalized = "".join(output)
    return NormalizedTextContext(
        source=source, normalized_text=normalized, original_intervals=tuple(intervals),
        word_count=len(normalized.split()), char_count=len(normalized),
    )


def original_span(context: NormalizedTextContext, start: int, end: int) -> SourceInterval:
    if type(start) is not int or type(end) is not int or not 0 <= start < end <= context.char_count:
        raise ValueError("Invalid normalized-text interval")
    intervals = context.original_intervals[start:end]
    return SourceInterval(start=min(i.start for i in intervals), end=max(i.end for i in intervals))


_URL_TOKEN = re.compile(r'''(?<!\w)https?://[^\s<>"'`]+''', re.IGNORECASE)
_CLOSING_PAIRS = {")": "(", "]": "[", "}": "{"}
_DELIMITERS = {"<": ">", '"': '"', "'": "'", "`": "`"}


def _text_urls(source: Source) -> tuple[UrlOccurrence, ...]:
    occurrences = []
    for match in _URL_TOKEN.finditer(source.content):
        value = match.group()
        # Never accept an over-limit URL by trimming it down to the limit.
        if len(value) > 2048:
            continue
        opening = source.content[match.start() - 1] if match.start() else ""
        closing = source.content[match.end()] if match.end() < len(source.content) else ""
        delimited = opening in _DELIMITERS and closing == _DELIMITERS[opening]
        while value and not delimited:
            last = value[-1]
            if last in ".,;!":
                value = value[:-1]
            elif last in _CLOSING_PAIRS and value.count(last) > value.count(_CLOSING_PAIRS[last]):
                value = value[:-1]
            else:
                break
        try:
            validate_url(value)
        except ValueError:
            continue
        occurrences.append(UrlOccurrence(source.source_id, value, match.start(), match.start() + len(value)))
    return tuple(occurrences)


def normalize_request(request: AnalyzeRequest) -> NormalizedInput:
    sources = []
    urls = []
    context = None
    if request.text is not None:
        source = Source(source_id="text", kind="TEXT", content=request.text)
        sources.append(source)
        context = normalize_text(source)
        urls.extend(_text_urls(source))
    if request.url is not None:
        source = Source(source_id="url", kind="URL", content=request.url)
        sources.append(source)
        urls.append(UrlOccurrence(source.source_id, source.content, 0, len(source.content)))
    profile: Profile = "URL_ONLY" if context is None else "TEXT_URL" if urls else "TEXT"
    return NormalizedInput(tuple(sources), context, tuple(urls), profile)
