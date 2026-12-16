"""Offline V1/V2. Inputs are normalized observations, never live detector hits."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path

import pytest

from eng01.agent.questions import BANK, Observation, Scope, Snapshot, select_questions
from eng01.contracts import P1Assessment

FIX = Path(__file__).parent / "fixtures/agent_verification"
DATA = json.loads((FIX / "cases.json").read_bytes())
SCOPE = Scope(*DATA["scope"])
LICENSE = ("entity", "jurisdiction", "product_scope")


def profile(status="WARNING", score=0.6):
    return Snapshot(SCOPE, P1Assessment(
        decision_status=status, decision_reason="fixture", calibrated_risk_score=score,
        score_type=None if score is None else "calibrated_probability",
    ))


def obs(n, slots=(), **kwargs):
    return Observation(SCOPE, f"CTX_R{n:02}", DATA["source"], slots, **kwargs)


def test_locked_version_and_bank():
    assert sha256((FIX / "cases.json").read_bytes()).hexdigest() == (FIX / "cases.sha256").read_text().split()[0]
    assert len(BANK) == len({q.concept for q in BANK}) == 7
    assert [q.code for q in BANK] == [f"CTX_R0{i}" for i in (7, 6, 2, 3, 4, 1, 5)]
    for q in BANK:
        card = (FIX.parents[2] / "docs/rulebase/v0.2" / (q.code + ".md")).read_text(encoding="utf8")
        assert q.concept in card and all(slot in card for slot in q.slots)
        assert q.prompt.endswith("?")


@pytest.mark.parametrize("status,score,eligible", DATA["gates"])
def test_gates(status, score, eligible):
    plan = select_questions(profile(status, score), [obs(7)])
    assert plan.status == ("NOT_STARTED" if eligible else "NOT_APPLICABLE")
    assert bool(plan.questions) == eligible


@pytest.mark.parametrize("change", [dict(in_scope=False), dict(current=False), dict(p1=None)])
def test_unavailable(change):
    assert not select_questions(replace(profile(), **change), [obs(1)]).questions


@pytest.mark.parametrize("inputs,expected", DATA["offers"])
def test_priority_and_limit(inputs, expected):
    plan = select_questions(profile(), [obs(n) for n in inputs])
    assert [q.code for q in plan.questions] == [f"CTX_R0{i}" for i in expected]
    assert len({q.fact_id for q in plan.questions}) == len(expected)
    assert plan.version == DATA["version"]


@pytest.mark.parametrize("attr", ["investment", "event", "period", "request_id", "p1_id", "input_revision"])
def test_other_scope_never_completes_fact(attr):
    other = replace(SCOPE, **{attr: 2 if attr == "input_revision" else "other"})
    known = obs(2, ("guarantee_scope",))
    extra = replace(obs(2, ("contractual_basis",)), scope=other)
    q, = select_questions(profile(), [known, extra]).questions
    assert q.missing == ("contractual_basis",)
    assert q.prompt == "Lời hứa này có nằm ngoài hợp đồng không?"
    assert not select_questions(profile(), [known, replace(extra, scope=SCOPE)]).questions


def test_sources_conflicts_and_exclusions():
    first = obs(7, ("additional_payment",))
    copy = replace(first, source_id="copy")
    plan = select_questions(profile(), [first, copy, obs(7, ambiguous=True), obs(6, excluded=True)])
    assert not plan.questions
    assert ("CTX_R07", "AMBIGUOUS") in plan.excluded
    assert ("CTX_R06", "EXCLUDED") in plan.excluded
    q, = select_questions(profile(), [first, copy, first]).questions
    assert q.missing == ("conditional_link",)
    assert q.sources == ("message-A", "copy")
    assert not select_questions(profile(), [obs(2, excluded=True)]).questions  # profit only


def test_contradiction_keeps_both_sources():
    first = obs(4, ("deposit_request",))
    second = replace(first, source_id="other", contradicted=True)
    plan = select_questions(profile(), [first, second])
    assert not plan.questions and ("CTX_R04", "CONFLICT") in plan.excluded
    assert plan.observations == (first, second)


def test_license_prerequisites_and_already_checked():
    for key in LICENSE:
        assert not select_questions(profile(), [obs(5, tuple(x for x in LICENSE if x != key))]).questions
    assert select_questions(profile(), [obs(5, LICENSE)]).questions
    assert not select_questions(profile(), [obs(5, LICENSE + ("independent_reference", "checked_at"))]).questions


@pytest.mark.parametrize("bad", [replace(obs(1), source_id=" "), obs(1, ("not_a_slot",)), obs(9)])
def test_invalid_observation(bad):
    with pytest.raises(ValueError):
        select_questions(profile(), [bad])


def test_only_ask_missing_slot():
    for row in BANK:
        if row.code == "CTX_R05":
            continue
        for known in row.slots:
            q, = select_questions(profile(), [Observation(SCOPE, row.code, "S", (known,))]).questions
            assert q.missing == tuple(x for x in row.slots if x != known)
            assert q.prompt != row.prompt and q.prompt.endswith("?")


def test_duplicate_fact_and_completed_slots():
    with pytest.raises(ValueError):
        select_questions(profile(), [obs(7)], (BANK[0], replace(BANK[0], code="OTHER")))
    for row in BANK:
        evidence = Observation(SCOPE, row.code, "known", row.slots)
        plan = select_questions(profile(), [evidence])
        assert not plan.questions and (row.code, "KNOWN") in plan.excluded


@pytest.mark.parametrize("missing", ["independent_reference", "checked_at"])
def test_license_partial_does_not_reask_or_infer_no(missing):
    # A partially documented check should not turn into a new signal for not checking.
    known = tuple(x for x in BANK[-1].slots if x != missing)
    plan = select_questions(profile(), [obs(5, known)])
    assert not plan.questions and ("CTX_R05", "INCOMPLETE_CHECK") in plan.excluded
