"""Synthetic text only: source fidelity and URL syntax, not ML/risk evaluation."""
import unicodedata

import pytest
from pydantic import ValidationError

from eng01.contracts import AnalyzeRequest, NormalizedTextContext, Source, SourceInterval
from eng01.domain import normalize_request, normalize_text, original_span
from eng01.integrations.mfi import to_utf16_span


def text_source(value):
    return Source(source_id="text", kind="TEXT", content=value)


@pytest.mark.parametrize("raw, expected", [
    ("  Xin\tchào\r\n bạn  ", "Xin chào bạn"),
    ("\u00a0Tie\u0302\u0301ng\u2003Vie\u0323\u0302t\u00a0", "Tiếng Việt"),
    ("😀  bao lo\u0302\u0303 100%", "😀 bao lỗ 100%"),
    ("\u1100\u1161\u11a8", "각"),
    ("\u1100\u1161\u11a8\u1102\u1161", "각나"),
    ("a\u0315\u0300", "à\u0315"),
    ("a\u0327\u0301", "á\u0327"),
    ("\u0301\u0327a", "\u0327\u0301a"),
    ("\t\r\n\u2003", ""),
    ("plain", "plain"),
])
def test_normalization_counts_and_source_fidelity(raw, expected):
    result = normalize_text(text_source(raw))
    assert result.normalized_text == expected
    assert result.normalized_text == unicodedata.normalize("NFC", " ".join(raw.split()))
    assert result.word_count == len(expected.split())
    assert result.char_count == len(expected)
    assert result.source.content == raw
    assert len(result.original_intervals) == len(expected)
    for interval in result.original_intervals:
        assert 0 <= interval.start < interval.end <= len(raw)


def test_mapping_through_composition_whitespace_and_utf16():
    raw = "  😀  bao\tlo\u0302\u0303 100%  "
    context = normalize_text(text_source(raw))
    start = context.normalized_text.index("bao")
    interval = original_span(context, start, len(context.normalized_text))
    matched = raw[interval.start:interval.end]
    assert matched == "bao\tlo\u0302\u0303 100%"
    assert to_utf16_span(raw, interval.start, interval.end, matched) == (
        interval.start + 1, interval.end + 1,
    )
    space = original_span(context, 1, 2)
    assert raw[space.start:space.end] == "  "
    accent = original_span(context, context.normalized_text.index("ỗ"), context.normalized_text.index("ỗ") + 1)
    assert raw[accent.start:accent.end] == "o\u0302\u0303"


def test_reordered_or_uncomposed_marks_map_to_complete_normalization_unit():
    context = normalize_text(text_source("a\u0327\u0301 b"))
    assert context.normalized_text == "á\u0327 b"
    assert original_span(context, 0, 1) == SourceInterval(start=0, end=3)
    assert original_span(context, 1, 2) == SourceInterval(start=0, end=3)
    assert original_span(context, 3, 4) == SourceInterval(start=4, end=5)


@pytest.mark.parametrize("start,end", [(-1, 1), (0, 0), (1, 0), (0, 4), (True, 2), (0, False), (0.0, 2)])
def test_invalid_normalized_intervals_are_rejected(start, end):
    with pytest.raises(ValueError):
        original_span(normalize_text(text_source("abc")), start, end)


def test_empty_normalized_context_has_no_mappable_span():
    context = normalize_text(text_source(" \t "))
    assert context.original_intervals == ()
    with pytest.raises(ValueError):
        original_span(context, 0, 1)


@pytest.mark.parametrize("fields", [
    {"source_id": "", "kind": "TEXT", "content": "x"},
    {"source_id": "s", "kind": "TEXT", "content": ""},
    {"source_id": "s", "kind": "TEXT", "content": "x" * 10001},
    {"source_id": "s", "kind": "URL", "content": "javascript:alert(1)"},
    {"source_id": "s", "kind": "URL", "content": "https://u:p@example.org"},
    {"source_id": "s", "kind": "URL", "content": "https://example.org/" + "x" * 2048},
    {"source_id": "s", "kind": "OTHER", "content": "x"},
    {"source_id": "s", "kind": "TEXT", "content": "x", "risk_score": 0.9},
])
def test_source_contract_rejects_invalid_content(fields):
    with pytest.raises(ValidationError):
        Source(**fields)


@pytest.mark.parametrize("start,end", [(-1, 1), (0, 0), (2, 1), (False, 1), (0, 1.0)])
def test_source_interval_requires_strict_positive_interval(start, end):
    with pytest.raises(ValidationError):
        SourceInterval(start=start, end=end)


def test_context_rejects_wrong_counts_bounds_or_source():
    context = normalize_text(text_source("x"))
    data = context.model_dump()
    for changes in (
        {"char_count": 2}, {"word_count": 0}, {"char_count": True},
        {"original_intervals": []},
        {"original_intervals": [{"start": 0, "end": 2}]},
        {"source": {"source_id": "u", "kind": "URL", "content": "https://example.org"}},
        {"normalized_text": "other"},
    ):
        with pytest.raises(ValidationError):
            NormalizedTextContext(**(data | changes))
    with pytest.raises(ValidationError):
        context.source.content = "changed"
    with pytest.raises(ValueError):
        normalize_text(Source(source_id="u", kind="URL", content="https://example.org"))


@pytest.mark.parametrize("payload,profile,values", [
    ({"text": "nội dung"}, "TEXT", []),
    ({"url": "https://Example.org/P?q=X#F"}, "URL_ONLY", ["https://Example.org/P?q=X#F"]),
    ({"text": "x", "url": "https://example.org"}, "TEXT_URL", ["https://example.org"]),
    ({"text": "Xem https://example.org/a?b=1#F"}, "TEXT_URL", ["https://example.org/a?b=1#F"]),
    ({"text": "Xem (HTTPS://example.org/a)."}, "TEXT_URL", ["HTTPS://example.org/a"]),
    ({"text": '"https://example.org/a(b)"'}, "TEXT_URL", ["https://example.org/a(b)"]),
    ({"text": "URL: https://example.org/a?x=1&y=2#z!"}, "TEXT_URL", ["https://example.org/a?x=1&y=2#z"]),
    ({"text": "javascript:alert(1) ftp://example.org https://u:p@example.org https://example.org:bad"}, "TEXT", []),
    ({"text": "prefixhttps://example.org"}, "TEXT", []),
])
def test_request_profiles_and_url_syntax(payload, profile, values):
    result = normalize_request(AnalyzeRequest(**payload))
    assert result.profile == profile
    assert result.has_url is bool(values)
    assert [url.value for url in result.urls] == values
    sources = {source.source_id: source for source in result.sources}
    for url in result.urls:
        assert sources[url.source_id].content[url.start:url.end] == url.value


def test_separate_url_preserves_trailing_punctuation_and_duplicate_provenance():
    value = "https://example.org/path?Q=1!"
    result = normalize_request(AnalyzeRequest(text="😀 " + value + " " + value, url=value))
    assert [s.source_id for s in result.sources] == ["text", "url"]
    assert [u.source_id for u in result.urls] == ["text", "text", "url"]
    assert result.urls[-1].value == value
    assert result.urls[0].start != result.urls[1].start
    assert result.sources[0].content == "😀 " + value + " " + value


def test_boundaries_and_long_embedded_url_are_not_silently_truncated():
    text = "x" * 10000
    assert normalize_request(AnalyzeRequest(text=text)).text_context.char_count == 10000
    value = "https://example.org/" + "x" * (2048 - len("https://example.org/"))
    assert normalize_request(AnalyzeRequest(url=value)).urls[0].value == value
    result = normalize_request(AnalyzeRequest(text=value + "x"))
    assert not result.has_url
    assert result.profile == "TEXT"


def test_all_spans_of_small_unicode_samples_remain_in_original_source():
    for raw in (" e\u0301\t😀 a\u0327\u0301 ", "\u1100\u1161\u11a8  x", "\u0344 a\u0315\u0300"):
        context = normalize_text(text_source(raw))
        for start in range(context.char_count):
            for end in range(start + 1, context.char_count + 1):
                interval = original_span(context, start, end)
                matched = raw[interval.start:interval.end]
                assert matched
                to_utf16_span(raw, interval.start, interval.end, matched)


def test_internal_source_ids_do_not_depend_on_user_content():
    left = normalize_request(AnalyzeRequest(text="first", url="https://example.org"))
    right = normalize_request(AnalyzeRequest(text="second", url="https://other.org"))
    assert [s.source_id for s in left.sources] == [s.source_id for s in right.sources] == ["text", "url"]


def test_nfc_uses_decomposed_combining_class_for_tibetan_vowel_sign():
    # U+0F73 has combining class zero but NFD starts with combining marks.
    # A later acute can still compose with the preceding Latin starter.
    raw = "a\u0f73\u0301"
    context = normalize_text(text_source(raw))
    assert context.normalized_text == unicodedata.normalize("NFC", raw)
    assert original_span(context, 0, 1) == SourceInterval(start=0, end=len(raw))


def test_export_includes_source_context_without_changing_analyze_wire(tmp_path, monkeypatch):
    import json

    from eng01.export_contracts import main

    monkeypatch.chdir(tmp_path)
    main()
    destination = tmp_path / "contracts"
    assert (destination / "Source.schema.json").exists()
    assert (destination / "NormalizedTextContext.schema.json").exists()
    source = json.loads((destination / "Source.schema.json").read_text(encoding="utf-8"))
    assert source["additionalProperties"] is False
    wire = json.loads((destination / "openapi.json").read_text(encoding="utf-8"))
    assert "Source" not in wire["components"]["schemas"]
    assert set(wire["components"]["schemas"]["AnalyzeRequest"]["properties"]) == {
        "text", "url", "include_explanation",
    }


@pytest.mark.parametrize("value", [
    "https://exa%mple.org", "https://example.org\\bad", "https://bad|host.org",
    "https://bad^host.org", "https://-bad.org", "https://bad..org",
    "https://example.org/%GG", "https://example.org/\x7f",
    "https://[::1]example.org",
])
def test_malformed_embedded_and_separate_urls_cannot_bypass_sufficiency(value):
    with pytest.raises(ValidationError):
        AnalyzeRequest(url=value)
    with pytest.raises(ValidationError):
        Source(source_id="url", kind="URL", content=value)
    result = normalize_request(AnalyzeRequest(text=value))
    assert not result.has_url
    assert result.profile == "TEXT"


@pytest.mark.parametrize("value", [
    "https://vídụ.vn/đầu?t=%20#f", "http://localhost:8001/", "http://[::1]:8001/",
    "https://%65xample.org/P?q=1#F", "https://example.org./", "https://example.org/path(a)",
])
def test_local_url_validation_preserves_supported_original_strings(value):
    request = AnalyzeRequest(url=value)
    assert normalize_request(request).urls[0].value == value


@pytest.mark.parametrize("opening,closing", [("<", ">"), ('"', '"'), ("'", "'"), ("`", "`")])
@pytest.mark.parametrize("value", ["https://example.org/?token=x!", "https://example.org/path;a;", "https://example.org/#x,."])
def test_explicit_url_delimiters_preserve_interior_punctuation(opening, closing, value):
    text = "Xem " + opening + value + closing + "."
    result = normalize_request(AnalyzeRequest(text=text))
    assert len(result.urls) == 1
    occurrence = result.urls[0]
    assert occurrence.value == value
    assert text[occurrence.start:occurrence.end] == value
