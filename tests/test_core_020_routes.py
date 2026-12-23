"""Offline G01–G22. Only the RB boundary is substituted for scores outside the pilot."""
from dataclasses import replace

import pytest

from eng01.application import (
    AgentOutput, CoreSession, FusionOutput, KnOutput, MlInputCheck, MlOutput, RoutingConfig,
)
from eng01.application import core_routing
from eng01.domain import evaluate_core_case
from tests.test_core_020_b2_b3 import SpyFusionPort, SpyKnPort, SpyMlPort, _c01_case, _case
from tests.test_core_020_b4_b5 import ScriptedAgent
from tests.test_core_020_boundaries import DEMAND, answer, pair


def question(field):
    return AgentOutput("NEEDS_INPUT", proposed_question_field=field)


OK = AgentOutput("SUFFICIENT")
LOW = "Phí xử lý gói Alpha trừ thẳng vào số dư."
AMBIGUOUS = "Lệnh rút gói Alpha bị giữ vì phí xử lý."
HIGH = _c01_case()
TWO = pair(DEMAND.replace("thuế", "phí xác minh"))


def session(c, *outputs, **config):
    return CoreSession(c.case_id, "owner", config=RoutingConfig(**config),
                       ml_port=SpyMlPort(), fusion_port=SpyFusionPort(),
                       agent_port=ScriptedAgent(list(outputs) or [OK]), kn_port=SpyKnPort())


def run(s, c, **kw):
    return s.evaluate_case(c.model_copy(update={"case_id": s.case_id}), owner_id="owner", **kw)


def check(s, r, status, turns, ml, fusion, agent):
    assert (r.processing_status, r.turns_used) == (status, turns)
    assert (s.ml_port.calls, s.fusion_port.calls, s.agent_port.calls) == (ml, fusion, agent)
    assert [sum(getattr(e, k) for e in r.trace) for k in
            ("ml_calls", "fusion_calls", "agent_calls", "kn_calls")] == [ml, fusion, agent, s.kn_port.calls]
    assert sum(e.event_type == "DISPLAY" for e in r.trace) == turns
    assert sum(bool(t.pending_question_id) for t in r.targets) == int(status == "NEEDS_INPUT")
    if status in ("UNAVAILABLE", "INCONCLUSIVE", "NEEDS_INPUT"):
        assert all(t.risk_maturity != "FINAL" for t in r.targets)
    if status == "COMPLETED":
        assert all(t.risk_maturity == "FINAL" for t in r.targets)


@pytest.mark.parametrize("gid,score,status,turns,ml,agent", [
    ("G01", 19, "COMPLETED", 0, 0, 0),
    ("G02", 19, "NEEDS_INPUT", 1, 1, 1),
    ("G02b", 19, "UNAVAILABLE", 0, 0, 0),
    ("G03", None, "UNAVAILABLE", 0, 0, 0),
    ("G03b", None, "OUT_OF_SCOPE", 0, 0, 0),
    ("G04", 20, "COMPLETED", 0, 1, 1),
    ("G04b", 79, "COMPLETED", 0, 1, 1),
    ("G04c", 60, "INCONCLUSIVE", 0, 0, 1),
    ("G04d", 60, "NEEDS_INPUT", 1, 0, 1),
    ("G05", 60, "NEEDS_INPUT", 1, 1, 1),
    ("G06b", 60, "INCONCLUSIVE", 0, 1, 1),
    ("G08", 60, "UNAVAILABLE", 0, 1, 0),
    ("G08b", 60, "UNAVAILABLE", 0, 1, 0),
    ("G08c", 60, "UNAVAILABLE", 0, 0, 0),
    ("G08d", 60, "UNAVAILABLE", 0, 0, 0),
    ("G09", 80, "COMPLETED", 0, 0, 1),
    ("G09b", 85, "COMPLETED", 0, 0, 1),
    ("G09c", 95, "COMPLETED", 0, 0, 1),
    ("G11", 90, "INCONCLUSIVE", 0, 0, 1),
    ("G18", 85, "UNAVAILABLE", 0, 0, 1),
    ("G18b", 85, "UNAVAILABLE", 0, 0, 0),
    ("G22", 85, "UNAVAILABLE", 0, 0, 1),
])
def test_route(gid, score, status, turns, ml, agent, monkeypatch):
    c = {19: _case(LOW if gid == "G01" else AMBIGUOUS), 85: HIGH, 95: TWO,
         80: _c01_case(False), 90: _c01_case(False)}.get(score, _case(DEMAND))
    if score in (19, 20, 79, 80, 90):
        state = evaluate_core_case(c)
        target = replace(state.targets[0], score=score)
        monkeypatch.setattr(core_routing, "evaluate_core_case",
                            lambda *a, **kw: replace(state, case_score=score, targets=(target,)))
    output = {"G02": question("fee"), "G04d": question("recipient"), "G05": question("recipient"),
              "G18": AgentOutput("ERROR"), "G22": AgentOutput("SUFFICIENT", proposed_score=0)}.get(gid, OK)
    s = session(c, output, ml_enabled=gid not in ("G02b", "G04c", "G04d"),
                ml_config_present=gid != "G08c", kn_required=gid in ("G11", "G18b"))
    if gid in ("G05", "G06b"):
        s.fusion_port.output = FusionOutput("VALID", "HIGH" if gid == "G05" else "LOW")
    if gid in ("G08", "G08b"):
        s.ml_port.output = MlOutput("TIMEOUT") if gid == "G08" else MlOutput("VALID", "bad")
    if gid == "G08d":
        s.ml_port.check = MlInputCheck(False, internal_error=True)
    if gid in ("G11", "G18b"):
        s.kn_port.output = KnOutput("DEMO_ONLY" if gid == "G11" else "ERROR")
    r = run(s, c, extraction_error=gid == "G03", out_of_scope=gid == "G03b")
    check(s, r, status, turns, ml, 0 if gid in ("G08", "G08b") else ml, agent)
    assert r.case_score == score
    if score is None:
        assert r.case_level is None
        return
    t = r.targets[0]
    assert t.gates.P.status == ("PASS" if score in (20, 60, 79, 85, 95) else "FAIL")
    if gid in ("G04c", "G04d"):
        assert t.gates.M.reason == "DISABLED_BY_CONFIG" and t.ml_score is None
    if gid in ("G05", "G06b"):
        assert t.disagreement and t.risk_level == "MEDIUM"
    if turns:
        assert t.pending_question_field == output.proposed_question_field
    if gid in ("G04c", "G06b"):
        assert t.processing_reason == "POLICY_PENDING"


def test_G06_new_original_resolves_disagreement():
    s = session(_case(DEMAND), question("fee"))
    s.fusion_port.output = FusionOutput("VALID", "LOW")
    r = run(s, _case(DEMAND))
    assert r.targets[0].disagreement
    check(s, r, "NEEDS_INPUT", 1, 1, 1, 1)
    fixed = run(s, _case(LOW))
    check(s, fixed, "COMPLETED", 1, 1, 1, 1)
    assert fixed.targets[0].gates.L.status == "PASS" and not fixed.targets[0].actions


def test_G07_new_fact_rechecks_input():
    s = session(_case(DEMAND))
    s.ml_port.check = MlInputCheck(False, "MISSING_ACTOR", "actor")
    r = run(s, _case(DEMAND))
    check(s, r, "NEEDS_INPUT", 1, 0, 0, 0)
    s.ml_port.check = MlInputCheck(True)
    check(s, answer(s, r, "Bên mời"), "COMPLETED", 1, 1, 1, 1)


def test_G10_disputed_cancellation():
    s = session(HIGH, question("actor"), AgentOutput("CONFLICT", conflicts=("actor",)))
    r = run(s, HIGH)
    result = answer(s, r, "Tôi nghe nói đã hủy yêu cầu nộp phí.")
    check(s, result, "INCONCLUSIVE", 1, 0, 0, 2)
    assert result.targets[0].conflicts and result.case_score == 85


@pytest.mark.parametrize("gid", ["G12", "G12b", "G12c"])
def test_correction(gid):
    conflict = gid == "G12c"
    s = session(_case(DEMAND), question("fee"), AgentOutput("CONFLICT") if conflict else question("recipient"))
    r = run(s, _case(DEMAND), defer_display=gid == "G12")
    seen = int(gid != "G12")
    check(s, r, "NEEDS_INPUT" if seen else "RUNNING", seen, 1, 1, 1)
    new = run(s, _case(DEMAND.replace(" ngay", " vào tài khoản 00000001 ngay")))
    check(s, new, "INCONCLUSIVE" if conflict else "NEEDS_INPUT", seen + int(not conflict), 2, 2, 2)
    assert new.targets[0].pending_question_field == (None if conflict else "recipient")
    assert any(e.event_type == "INVALIDATE" for e in new.trace)


@pytest.mark.parametrize("gid", ["G13", "G13b"])
def test_roles_changed(gid):
    enabled = gid == "G13"
    s = session(HIGH, question("actor"), OK, ml_enabled=enabled)
    check(s, run(s, HIGH), "NEEDS_INPUT", 1, 0, 0, 1)
    r = run(s, HIGH, speaker_roles={"m1": "CLIENT"})
    check(s, r, "COMPLETED" if enabled else "INCONCLUSIVE", 1, enabled, enabled, 2)
    assert r.case_score == 60 and r.fact_version == 2


@pytest.mark.parametrize("gid", ["G14", "G18c", "G21"])
def test_late_results(gid):
    c = _case(DEMAND) if gid == "G14" else HIGH
    s = session(c, question("actor"), OK)
    first = run(s, c)
    updated = TWO if gid == "G18c" else _c01_case(False)
    r = run(s, updated)
    check(s, r, "COMPLETED", 1, int(gid == "G14"), int(gid == "G14"), 2)
    for kind in (("ML",) if gid == "G14" else ("KN", "Q")):
        stale = s.reject_stale_async_result(owner_id="owner", kind=kind, result_fact_version=first.fact_version)
        assert stale.trace[-1].step_code == "STALE_RESULT" and stale.trace[-1].event_type == f"STALE_{kind}" and s.last_result == r
    with pytest.raises(PermissionError):
        s.evaluate_case(c, owner_id="other")
    assert s.revision == r.revision


@pytest.mark.parametrize("gid", ["G15", "G16", "G17"])
def test_budget(gid):
    s = session(HIGH, question("actor"), question("time"),
                AgentOutput("CONFLICT") if gid == "G15" else question("source"),
                OK if gid == "G17" else question("recipient"))
    r = run(s, HIGH)
    s.confirm_display_retry(owner_id="owner", question_id=r.targets[0].pending_question_id)
    second = answer(s, r)
    assert answer(s, r).trace[-1].event_type == "REPLAY"
    assert answer(s, r, "different").trace[-1].event_type == "KEY_CONFLICT"
    assert answer(s, r, key="race").trace[-1].event_type == "REVISION_CONFLICT"
    third = answer(s, second, "SKIP", key="second")
    if gid == "G15":
        check(s, third, "INCONCLUSIVE", 2, 0, 0, 3)
        return
    final = answer(s, third, "Bản gốc" if gid == "G17" else "UNKNOWN", key="third")
    check(s, final, "COMPLETED" if gid == "G17" else "INCONCLUSIVE", 3, 0, 0, 4)
    assert final.fact_version == (2 if gid == "G17" else 1)
    if gid == "G16":
        assert run(s, HIGH).trace[-1].event_type == "CLOSED"
        reopened = run(s, _c01_case(False), reopen=True, reopen_authorized=True)
        check(s, reopened, "INCONCLUSIVE", 3, 0, 0, 5)


def test_G19_independent_questions():
    c = pair(DEMAND.replace("Alpha", "Beta"))
    s = session(c, question("actor"), question("recipient"), question("time"))
    first = run(s, c)
    second = answer(s, first)
    check(s, second, "NEEDS_INPUT", 2, 2, 2, 3)
    assert second.targets[1].pending_question_field == "recipient"


def test_G20_action_lifecycle():
    s = session(HIGH, *(question(k) for k in ("actor", "source", "recipient")))
    first = run(s, HIGH)
    kept = answer(s, first, "Bên mời")
    assert kept.targets[0].actions[0].lifecycle == "KEEP"
    changed = run(s, _case(DEMAND.replace("Alpha", "Alpha-01")))
    assert changed.targets[0].actions[0].lifecycle == "REPLACE"
    removed = run(s, _case(LOW.replace("Alpha", "Alpha-01")))
    assert not removed.targets[0].actions and removed.targets[0].removed_actions[-1].lifecycle == "REMOVE"
