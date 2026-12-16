"""V1/V3 contrast pairs and revision replay against a locked oracle."""
from dataclasses import replace
import json
from pathlib import Path

import pytest

from eng01.agent.context import Answer, reduce_session
from eng01.agent.questions import Observation, Scope, Snapshot, select_questions
from eng01.contracts import P1Assessment

DATA = json.loads((Path(__file__).parent / "fixtures/agent_verification/cases.json").read_bytes())
SCOPE = Scope(*DATA["scope"])


def start(codes, status="WARNING", score=0.6):
    p1 = P1Assessment(decision_status=status, decision_reason="fixture",
                      score_type=None if score is None else "calibrated_probability",
                      calibrated_risk_score=score)
    return select_questions(Snapshot(SCOPE, p1), [
        Observation(SCOPE, code, DATA["source"],
                    ("entity", "jurisdiction", "product_scope") if code == "CTX_R05" else ())
        for code in codes
    ])


def event(code, answer, i=1):
    return Answer(SCOPE, code, answer, f"turn-{i}")


@pytest.mark.parametrize("code,answer,expected", [
    (code, answer, expected) for code, row in DATA["expected"].items()
    for answer, expected in zip(DATA["answers"], row, strict=True)
])
def test_matrix(code, answer, expected):
    plan = start([code])
    state = reduce_session(plan, [event(code, answer)])
    assert state.context_index == expected
    assert state.status == "COMPLETED" and state.revision == 2
    fact, = state.facts
    assert fact.fact_id == plan.questions[0].fact_id
    assert (fact.source_id, fact.provenance, fact.verification_status) == ("turn-1", "user_reported", "UNVERIFIED")
    assert fact.answer == answer and fact.code == code
    assert fact.points == round(100 * (expected or 0))


@pytest.mark.parametrize("status,score", [("SAFE", 0.40), ("WARNING", 0.60)])
@pytest.mark.parametrize("name,codes,steps", DATA["histories"])
def test_replay(name, codes, steps, status, score):
    plan = start([f"CTX_R0{n}" for n in codes], status, score)
    original = plan.snapshot.p1.model_dump()
    events = []
    assert reduce_session(plan, []).context_index is None
    for i, (n, answer, expected) in enumerate(steps, 1):
        events.append(event(f"CTX_R0{n}", answer, i))
        state = reduce_session(plan, events)
        assert state.context_index == expected, (name, i)
        assert state.revision == i + 1
        assert len(state.facts) == len({e.code for e in events})
        assert state.status == ("COMPLETED" if len(state.facts) == len(codes) else "ACTIVE")
        assert state == reduce_session(plan, events)
        assert plan.snapshot.p1.model_dump() == original


@pytest.mark.parametrize("score", [None, 0.5])
def test_abstained(score):
    plan = start(["CTX_R07"], "ABSTAINED", score)
    state = reduce_session(plan, [event("CTX_R07", "YES")])
    assert state.context_index is None and state.facts[0].points == 0


def test_partial_fact_and_conflict():
    base = start(["CTX_R02"])
    partial = replace(base.observations[0], slots=("guarantee_scope",))
    plan = select_questions(base.snapshot, [partial, partial])
    answer = event("CTX_R02", "YES")
    assert reduce_session(plan, [answer]).context_index == 0.15
    conflicting = replace(answer, contradicted=True)
    result = reduce_session(plan, [answer, replace(conflicting, source_id="edit")])
    assert result.context_index is None and result.facts[0].contradicted


def test_replay_is_not_an_edit_and_cannot_reuse_source():
    plan = start(["CTX_R07", "CTX_R06"])
    first = event("CTX_R07", "YES")
    edit = event("CTX_R07", "NO", 2)
    assert reduce_session(plan, [first, edit, first]) == reduce_session(plan, [first, edit])
    with pytest.raises(ValueError):
        reduce_session(plan, [first, replace(first, code="CTX_R06")])


@pytest.mark.parametrize("bad", [
    event("CTX_R06", "YES"), event("CTX_R07", "MAYBE"),
    replace(event("CTX_R07", "NO"), scope=replace(SCOPE, input_revision=2)),
    replace(event("CTX_R07", "YES"), source_id=""),
])
def test_reject_unpinned_event(bad):
    with pytest.raises(ValueError):
        reduce_session(start(["CTX_R07"]), [bad])


def test_all_answer_combinations_against_locked_values():
    from itertools import combinations, product

    matrix = DATA["expected"]
    checked = 0
    for size in (1, 2, 3):
        for codes in combinations(matrix, size):
            plan = start(codes)
            assert {q.code for q in plan.questions} == set(codes)
            for values in product(range(4), repeat=size):
                choices = dict(zip(codes, values, strict=True))
                answers = [event(q.code, DATA["answers"][choices[q.code]], i)
                           for i, q in enumerate(plan.questions)]
                expected = [matrix[code][value] for code, value in choices.items()]
                points = [round(x * 100) for x in expected if x is not None]
                state = reduce_session(plan, answers)
                assert state.context_index == (sum(points) / 100 if points else None), choices
                assert state.status == "COMPLETED"
                checked += 1
    assert checked == 2604


def test_active_edit_and_invalid_order():
    plan = start(["CTX_R02", "CTX_R07"])
    with pytest.raises(ValueError):
        reduce_session(plan, [event("CTX_R02", "YES")])
    active = reduce_session(plan, [event("CTX_R07", "YES"), event("CTX_R07", "UNKNOWN", 2)])
    assert active.status == "ACTIVE" and active.revision == 3 and active.context_index is None


def test_session_pins_bank_even_if_next_release_changes():
    from eng01.agent.questions import BANK

    first = start(["CTX_R07"])
    later = select_questions(first.snapshot, first.observations, (replace(BANK[0], points=1),))
    assert later.questions[0].points == 1
    assert reduce_session(first, [event("CTX_R07", "YES")]).context_index == 0.20


def test_source_reused_as_reply_is_not_new_evidence():
    plan = start(["CTX_R07"])
    with pytest.raises(ValueError):
        reduce_session(plan, [replace(event("CTX_R07", "YES"), source_id=DATA["source"])])
