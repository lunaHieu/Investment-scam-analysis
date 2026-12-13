"""Case data boundaries with synthetic inputs; no inference or official checks."""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from eng01.contracts import (
    CaseEvent, CaseInput, CaseMessage, CaseSource, CaseTime, CaseWebSnapshot, Source,
)
from eng01.domain import normalize_text, original_span


def source(source_id="s1", text="Nội dung đầu tư", provenance="USER_PROVIDED", kind="TEXT"):
    return CaseSource(source=Source(source_id=source_id, kind=kind, content=text), provenance=provenance)


def case(**changes):
    return CaseInput(**({"case_id": "case-1", "sources": (source(),)} | changes))


def event(**changes):
    return CaseEvent(**({"event_id": "e1", "kind": "DEPOSIT_REPORTED", "source_ids": ("s1",)} | changes))


def test_single_source_case_does_not_require_messages_events_or_score():
    result = case()
    assert result.revision == 1
    assert result.schema_version == "case-input-0.1.0"
    assert result.messages == result.events == result.web_snapshots == ()
    assert not result.has_simulated_data
    assert not hasattr(result, "score")
    url_case = case(sources=(source("url", "https://example.org", kind="URL"),))
    assert url_case.sources[0].source.kind == "URL"


def test_case_sources_reuse_original_normalizer_without_merging_offsets():
    raw = " 😀  lo\u0302\u0303 100% "
    result = case(sources=(source("message-1", raw), source("message-2", "Nội dung khác")), messages=(
        CaseMessage(message_id="m1", source_id="message-1"),
        CaseMessage(message_id="m2", source_id="message-2"),
    ))
    context = normalize_text(result.sources[0].source)
    index = context.normalized_text.index("ỗ")
    interval = original_span(context, index, index + 1)
    assert context.source.source_id == "message-1"
    assert context.source.content[interval.start:interval.end] == "o\u0302\u0303"
    assert result.sources[1].source.content == "Nội dung khác"


def test_unknown_date_and_instant_are_distinct_and_order_is_preserved():
    unknown = CaseTime()
    day = CaseTime(precision="DATE", on_date="2026-12-01")
    instant = CaseTime(precision="INSTANT", at="2026-12-01T10:00:00+07:00")
    assert unknown.on_date is unknown.at is None
    assert day.on_date == date(2026, 12, 1) and day.at is None
    assert instant.on_date is None and instant.at.utcoffset().total_seconds() == 7 * 3600
    result = case(events=(event(event_id="later", occurred=CaseTime(precision="DATE", on_date="2026-12-03")),
                          event(event_id="earlier", occurred=day)))
    assert [e.event_id for e in result.events] == ["later", "earlier"]


@pytest.mark.parametrize("fields", [
    {"precision": "UNKNOWN", "on_date": "2026-12-01"},
    {"precision": "UNKNOWN", "at": "2026-12-01T10:00:00Z"},
    {"precision": "DATE"}, {"precision": "INSTANT"},
    {"precision": "DATE", "on_date": "2026-12-01", "at": "2026-12-01T10:00:00Z"},
    {"precision": "INSTANT", "at": "2026-12-01T10:00:00"},
    {"precision": "INSTANT", "at": 1700000000},
    {"precision": "INSTANT", "at": True},
    {"precision": "DATE", "on_date": 1700000000},
    {"precision": "DATE", "on_date": "2026-02-30"},
    {"precision": "DATE", "on_date": datetime(2026, 12, 1)},
])
def test_time_cannot_invent_precision_or_implicitly_parse_epoch(fields):
    with pytest.raises(ValidationError):
        CaseTime(**fields)


def test_aware_datetime_objects_are_supported():
    value = datetime(2026, 12, 1, tzinfo=timezone.utc)
    assert CaseTime(precision="INSTANT", at=value).at == value


@pytest.mark.parametrize("changes", [
    {"sources": ()}, {"case_id": " "}, {"case_id": "x" * 161},
    {"revision": 0}, {"revision": True}, {"revision": "1"},
    {"schema_version": "case-input-2.0"},
    {"sources": (source(), source())},
    {"sources": (source(provenance="REFERENCE"),)},
    {"score": 0.9}, {"verified_official": True}, {"expected_label": "HIGH_RISK"},
    {"has_simulated_data": False},
])
def test_case_rejects_invalid_identity_reference_injection_and_extra_fields(changes):
    with pytest.raises(ValidationError):
        case(**changes)


@pytest.mark.parametrize("identifier", [" ", "x" * 161, "s/1"])
def test_case_source_ids_are_bounded_without_changing_source_contract(identifier):
    with pytest.raises(ValidationError):
        source(identifier)


@pytest.mark.parametrize("changes", [
    {"messages": (CaseMessage(message_id="m1", source_id="missing"),)},
    {"events": (event(source_ids=("missing",)),)},
    {"web_snapshots": (CaseWebSnapshot(snapshot_id="w1", text_source_id="missing"),)},
    {"web_snapshots": (CaseWebSnapshot(snapshot_id="w1", text_source_id="s1", url_source_id="missing"),)},
    {"messages": (CaseMessage(message_id="same", source_id="s1"),) * 2},
    {"events": (event(), event())},
    {"messages": (CaseMessage(message_id="e1", source_id="s1"),), "events": (event(),)},
    {"events": (event(event_id="w1"),), "web_snapshots": (CaseWebSnapshot(snapshot_id="w1", text_source_id="s1"),)},
])
def test_graph_rejects_dangling_sources_and_duplicate_node_ids(changes):
    with pytest.raises(ValidationError):
        case(**changes)


@pytest.mark.parametrize("node", ["message", "text_snapshot", "url_snapshot"])
def test_references_must_match_source_kind(node):
    changes = {"sources": (source("url", "https://example.org", kind="URL"), source())}
    if node == "message":
        changes["messages"] = (CaseMessage(message_id="m1", source_id="url"),)
    elif node == "text_snapshot":
        changes["web_snapshots"] = (CaseWebSnapshot(snapshot_id="w1", text_source_id="url"),)
    else:
        changes["web_snapshots"] = (CaseWebSnapshot(snapshot_id="w1", text_source_id="s1", url_source_id="s1"),)
    with pytest.raises(ValidationError):
        case(**changes)


def test_web_text_and_declared_url_are_separate_unverified_sources():
    result = case(sources=(source(), source("url", "https://example.org", kind="URL")),
                  web_snapshots=(CaseWebSnapshot(snapshot_id="w1", text_source_id="s1", url_source_id="url"),))
    assert result.web_snapshots[0].url_source_id == "url"
    assert not result.has_simulated_data


def test_simulation_must_propagate_to_events_but_keeps_per_source_provenance():
    sources = (source(), source("mock", "Mô phỏng nạp tiền", "SIMULATED"))
    with pytest.raises(ValidationError):
        case(sources=sources, events=(event(source_ids=("s1", "mock")),))
    result = case(sources=sources, events=(event(source_ids=("s1", "mock"), provenance="SIMULATED"),))
    assert result.has_simulated_data
    assert [s.provenance for s in result.sources] == ["USER_PROVIDED", "SIMULATED"]
    assert case(events=(event(provenance="SIMULATED"),)).has_simulated_data


def test_source_simulation_is_visible_without_any_event():
    assert case(sources=(source(provenance="SIMULATED"),)).has_simulated_data


@pytest.mark.parametrize("fields", [
    {"source_ids": ()}, {"source_ids": ("s1", "s1")},
    {"source_ids": tuple(f"s{i}" for i in range(17))},
    {"provenance": "BANK_CONFIRMED"}, {"kind": "BANK_TRANSACTION_VERIFIED"},
    {"amount": "100"}, {"currency": "VND"},
    {"amount": "0", "currency": "VND"}, {"amount": "-1", "currency": "VND"},
    {"amount": "NaN", "currency": "VND"}, {"amount": "Infinity", "currency": "USD"},
    {"amount": True, "currency": "VND"},
    {"amount": "1.123456789", "currency": "USDT"},
    {"amount": "1", "currency": "vnd"},
    {"amount": "1", "currency": "V"},
])
def test_event_rejects_false_verification_bad_reference_lists_and_money(fields):
    with pytest.raises(ValidationError):
        event(**fields)


def test_amount_has_no_float_conversion_or_probability_semantics():
    result = event(amount="1234567890123456.12345678", currency="USDT")
    assert result.amount == Decimal("1234567890123456.12345678")
    assert event().amount is event().currency is None
    assert event(amount="1000000", currency="VND").provenance == "USER_REPORTED"


def test_global_text_budget_counts_sources_once_and_does_not_truncate():
    result = case(sources=(source(text="a" * 10000),), messages=(
        CaseMessage(message_id="m1", source_id="s1"), CaseMessage(message_id="m2", source_id="s1")))
    assert len(result.sources[0].source.content) == 10000
    with pytest.raises(ValidationError):
        case(sources=(source(text="a" * 6000), source("s2", "b" * 4001)))
    assert len(case(sources=(source(text="a" * 6000), source("s2", "b" * 4000))).sources) == 2


@pytest.mark.parametrize("collection", ["sources", "messages", "events", "web_snapshots", "urls"])
def test_cardinality_limits_reject_oversized_graph(collection):
    changes = {}
    if collection == "sources":
        changes["sources"] = tuple(source(f"s{i}", "x") for i in range(65))
    elif collection == "messages":
        changes["messages"] = tuple(CaseMessage(message_id=f"m{i}", source_id="s1") for i in range(51))
    elif collection == "events":
        changes["events"] = tuple(event(event_id=f"e{i}") for i in range(51))
    elif collection == "web_snapshots":
        changes["web_snapshots"] = tuple(CaseWebSnapshot(snapshot_id=f"w{i}", text_source_id="s1") for i in range(11))
    else:
        changes["sources"] = tuple(source(f"u{i}", f"https://example.org/{i}", kind="URL") for i in range(17))
    with pytest.raises(ValidationError):
        case(**changes)


def test_input_is_frozen_and_json_roundtrip_keeps_unknown_time_and_decimal():
    result = case(events=(event(amount="0.12345678", currency="BTC"),))
    assert CaseInput.model_validate_json(result.model_dump_json()) == result
    assert result.events[0].occurred.precision == "UNKNOWN"
    with pytest.raises(ValidationError):
        result.revision = 2
    with pytest.raises(ValidationError):
        result.sources[0].source.content = "changed"


@pytest.mark.parametrize("speaker", ["", "  ", "x" * 161])
def test_missing_speaker_is_distinct_from_invalid_blank_name(speaker):
    assert CaseMessage(message_id="m1", source_id="s1").speaker is None
    with pytest.raises(ValidationError):
        CaseMessage(message_id="m1", source_id="s1", speaker=speaker)


@pytest.mark.parametrize("fields", [
    {"precision": "INSTANT", "at": "1700000000"},
    {"precision": "DATE", "on_date": "2026-12-01T00:00:00Z"},
])
def test_time_strings_do_not_silently_coerce_epoch_or_drop_clock(fields):
    with pytest.raises(ValidationError):
        CaseTime(**fields)


def test_export_case_input_is_standalone_and_old_wire_does_not_accept_case(tmp_path, monkeypatch):
    import json

    from eng01.export_contracts import main
    from eng01.contracts import AnalyzeRequest

    monkeypatch.chdir(tmp_path)
    main()
    path = tmp_path / "contracts" / "CaseInput.schema.json"
    assert path.exists()
    expected = CaseInput.model_json_schema()
    expected["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    assert json.loads(path.read_text(encoding="utf-8")) == expected
    wire = json.loads((tmp_path / "contracts/openapi.json").read_text(encoding="utf-8"))
    assert "CaseInput" not in wire["components"]["schemas"]
    with pytest.raises(ValidationError):
        AnalyzeRequest(text="content", case_id="case-1")


@pytest.mark.parametrize("value", [
    "2026-12-01T10:00:00+00:00:30", "2026-12-01T10:00:00-00:01:30",
    "2026-12-01T10:00:00+00:00:00.5", "2026-12-01T10:00:00+00:00:00.9",
    datetime(2026, 12, 1, 10, tzinfo=timezone(timedelta(seconds=30))),
    datetime(2026, 12, 1, 10, tzinfo=timezone(timedelta(seconds=-90))),
])
def test_subminute_timezone_offsets_cannot_change_instants_during_json_roundtrip(value):
    with pytest.raises(ValidationError):
        CaseTime(precision="INSTANT", at=value)
