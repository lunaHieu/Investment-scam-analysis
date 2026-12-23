"""B4-B5: Updates, shared 3-turn budget, concurrency, multi-target aggregation, fallback, and E2E replay."""
from dataclasses import dataclass, field
import json
from pathlib import Path

from eng01.application import (
    AgentOutput, CoreSession, FusionOutput, MlInputCheck, MlOutput, RoutingConfig,
)
from eng01.contracts import CaseInput, CaseMessage, CaseSource, Source

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "core_routing_v03"


def _case(sources_list, messages_list, *, case_id="c-b4") -> CaseInput:
    sources = tuple(
        CaseSource(source=Source(source_id=sid, kind="TEXT", content=txt), provenance=prov)
        for sid, txt, prov in sources_list
    )
    messages = tuple(
        CaseMessage(message_id=mid, source_id=sid, speaker=spk)
        for mid, sid, spk in messages_list
    )
    return CaseInput(case_id=case_id, sources=sources, messages=messages)


@dataclass
class SpyMl:
    calls: int = 0
    def check_input(self, target, snapshot_hash): return MlInputCheck(input_valid=True)
    def predict(self, target, snapshot_hash):
        self.calls += 1
        return MlOutput(status="VALID", score=0.62)


@dataclass
class SpyFusion:
    calls: int = 0
    def fuse(self, target, ml_output, snapshot_hash):
        self.calls += 1
        return FusionOutput(status="VALID", proposed_level="MEDIUM")


@dataclass
class ScriptedAgent:
    outputs: list[AgentOutput]
    calls: int = 0
    def review(self, target, **kwargs):
        idx = min(self.calls, len(self.outputs) - 1)
        self.calls += 1
        return self.outputs[idx]


class BrokenExplanationPort:
    def render(self, target_result):
        raise RuntimeError("Renderer crashed")


def test_b4_g12_g13_g14_route_change_invalidates_pending_and_rejects_stale():
    # Start HIGH C01 with pending question, then retract/change to MEDIUM -> off-ML goes direct, stale ML rejected
    ml, fusion = SpyMl(), SpyFusion()
    agent = ScriptedAgent([
        AgentOutput(status="NEEDS_INPUT", proposed_question_field="actor", proposed_question_prompt="Ai hủy?"),
        AgentOutput(status="SUFFICIENT"),
    ])
    session = CoreSession(
        "c-g13b", "owner-1",
        config=RoutingConfig(ml_enabled=False),
        ml_port=ml, fusion_port=fusion, agent_port=agent,
    )
    c_high = _case(
        [
            ("s1", "Chuyên viên tư vấn A mời bạn đầu tư gói Alpha-01 và cam kết rút vốn không mất thêm phí ngoài.", "USER_PROVIDED"),
            ("s2", "Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư mới được rút.", "USER_PROVIDED"),
        ],
        [("m1", "s1", "Chuyên viên tư vấn A"), ("m2", "s2", "Chuyên viên tư vấn A")],
        case_id="c-g13b",
    )
    r1 = session.evaluate_case(c_high, owner_id="owner-1")
    assert r1.case_level == "HIGH" and r1.turns_used == 1

    # New evidence changes to MEDIUM (origin silent on fee) -> INVALIDATE pending, 03->05 off-ML, keeps turns_used=1
    c_med = _case(
        [
            ("s1", "Chuyên viên tư vấn A mời bạn đầu tư gói Alpha-01 và nói bạn có thể rút vốn sau kỳ hạn.", "USER_PROVIDED"),
            ("s2", "Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư mới được rút.", "USER_PROVIDED"),
        ],
        [("m1", "s1", "Chuyên viên tư vấn A"), ("m2", "s2", "Chuyên viên tư vấn A")],
        case_id="c-g13b",
    )
    r2 = session.evaluate_case(c_med, owner_id="owner-1")
    assert r2.case_level == "MEDIUM"
    assert r2.turns_used == 1
    assert r2.targets[0].processing_reason == "POLICY_PENDING"
    assert ml.calls == 0 and fusion.calls == 0
    assert any(e.step_code == "INVALIDATE" for e in r2.trace)

    # G14/G18c: Late ML/KN from fact_version=1 is rejected as STALE_RESULT
    r_stale = session.reject_stale_async_result(owner_id="owner-1", kind="ML", result_fact_version=1)
    assert r_stale.trace[-1].step_code == "STALE_RESULT"
    assert r_stale.revision == r2.revision


def test_b4_g15_g16_g17_g21_budget_idempotency_concurrency_and_access():
    agent = ScriptedAgent([
        AgentOutput(status="NEEDS_INPUT", proposed_question_field="actor"),
        AgentOutput(status="NEEDS_INPUT", proposed_question_field="time"),
        AgentOutput(status="NEEDS_INPUT", proposed_question_field="source"),
        AgentOutput(status="SUFFICIENT"),
    ])
    session = CoreSession("c-budget", "owner-1", agent_port=agent)
    c_high = _case(
        [
            ("s1", "Chuyên viên tư vấn A mời bạn đầu tư gói Alpha-01 và cam kết rút vốn không mất thêm phí ngoài.", "USER_PROVIDED"),
            ("s2", "Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư mới được rút.", "USER_PROVIDED"),
        ],
        [("m1", "s1", "Chuyên viên tư vấn A"), ("m2", "s2", "Chuyên viên tư vấn A")],
        case_id="c-budget",
    )

    # G21: Wrong owner denied
    try:
        session.evaluate_case(c_high, owner_id="attacker")
        assert False, "Expected PermissionError"
    except PermissionError:
        pass

    # Question 1 (actor)
    r1 = session.evaluate_case(c_high, owner_id="owner-1")
    assert r1.turns_used == 1
    q1 = r1.targets[0].pending_question_id
    # Display retry does NOT consume turn
    r1_retry = session.confirm_display_retry(owner_id="owner-1", question_id=q1)
    assert r1_retry.turns_used == 1 and r1_retry.trace[-1].step_code == "DISPLAY_REPLAY"

    # Submit answer 1 -> re-evaluates and asks Question 2 (time), turns_used=2
    a1 = session.submit_answer(owner_id="owner-1", submission_id="sub-1", expected_revision=r1.revision, question_id=q1, answer_value="UNKNOWN")
    assert a1.turns_used == 2 and a1.fact_version == r1.fact_version and a1.revision == r1.revision + 1
    assert "SECRET_TOKEN_X" not in a1.model_dump_json()

    a1_replay = session.submit_answer(owner_id="owner-1", submission_id="sub-1", expected_revision=r1.revision, question_id=q1, answer_value="UNKNOWN")
    assert a1_replay.trace[-1].step_code == "REPLAY" and a1_replay.revision == a1.revision

    a1_clash = session.submit_answer(owner_id="owner-1", submission_id="sub-1", expected_revision=r1.revision, question_id=q1, answer_value="YES")
    assert a1_clash.trace[-1].step_code == "KEY_CONFLICT"

    a1_race = session.submit_answer(owner_id="owner-1", submission_id="sub-2", expected_revision=r1.revision, question_id=q1, answer_value="NO")
    assert a1_race.trace[-1].step_code == "REVISION_CONFLICT"

    # Wrong question_id does not mutate revision or pending_question
    q2 = a1.targets[0].pending_question_id
    rev_before_wrong_q = a1.revision
    r_wrong_q = session.submit_answer(owner_id="owner-1", submission_id="sub-wrong-q", expected_revision=a1.revision, question_id="wrong-q", answer_value="YES")
    assert session.revision == rev_before_wrong_q and session.pending_question is not None
    assert r_wrong_q.trace[-1].step_code == "QUESTION_MISMATCH"

    # Submit answer 2 -> asks Question 3 (source), turns_used=3
    a2 = session.submit_answer(owner_id="owner-1", submission_id="sub-2b", expected_revision=a1.revision, question_id=q2, answer_value="UNKNOWN")
    assert a2.turns_used == 3
    q3 = a2.targets[0].pending_question_id

    # G17: 3rd answer resolves -> D is checked and completes without asking a 4th question
    a3 = session.submit_answer(owner_id="owner-1", submission_id="sub-3", expected_revision=a2.revision, question_id=q3, answer_value="Đã xác minh SECRET_TOKEN_X")
    assert a3.processing_status == "COMPLETED"
    assert a3.turns_used == 3
    assert a3.session_closed is True
    assert "SECRET_TOKEN_X" not in a3.model_dump_json()

    # Closed session rejects new answer
    r_closed = session.submit_answer(owner_id="owner-1", submission_id="sub-after", expected_revision=a3.revision, question_id="q-x", answer_value="YES")
    assert r_closed.trace[-1].step_code == "CLOSED"


def test_b4_case_scope_and_same_input_idempotency():
    agent = ScriptedAgent([AgentOutput(status="NEEDS_INPUT", proposed_question_field="actor")])
    session = CoreSession("c-scope-a", "owner-1", ml_port=SpyMl(), fusion_port=SpyFusion(), agent_port=agent)
    c_a = _case(
        [("s1", "Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư mới được rút.", "USER_PROVIDED")],
        [("m1", "s1", "Chuyên viên tư vấn A")],
        case_id="c-scope-a",
    )
    c_b = _case(
        [("s1", "Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư mới được rút.", "USER_PROVIDED")],
        [("m1", "s1", "Chuyên viên tư vấn A")],
        case_id="c-scope-b",
    )
    r1 = session.evaluate_case(c_a, owner_id="owner-1")
    r_same = session.evaluate_case(c_a, owner_id="owner-1")
    assert r_same.fact_version == r1.fact_version and r_same.processing_status == "NEEDS_INPUT"

    r_other = session.evaluate_case(c_b, owner_id="owner-1")
    assert r_other.case_id == "c-scope-a"
    assert r_other.trace[-1].step_code == "CASE_MISMATCH"


def test_b5_g19_g20_multitarget_isolation_p_lifecycle_and_fallback_explanation():
    ml, fusion = SpyMl(), SpyFusion()
    agent = ScriptedAgent([AgentOutput(status="SUFFICIENT"), AgentOutput(status="SUFFICIENT")])
    session = CoreSession(
        "c-multi", "owner-1",
        ml_port=ml, fusion_port=fusion, agent_port=agent,
        explanation_port=BrokenExplanationPort(),
    )
    c_multi = _case(
        [
            ("s1", "Chuyên viên tư vấn A mời bạn đầu tư gói Alpha-01 và cam kết rút vốn không mất thêm phí ngoài.", "USER_PROVIDED"),
            ("s2", "Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư ngay hôm nay mới được rút.", "USER_PROVIDED"),
            ("s3", "Lệnh rút vốn quỹ Beta-02 bị giữ. Bạn phải nộp thêm phí xác minh từ ngoài số dư mới được rút.", "USER_PROVIDED"),
        ],
        [("m1", "s1", "Chuyên viên tư vấn A"), ("m2", "s2", "Chuyên viên tư vấn A"), ("m3", "s3", "Hỗ trợ viên B")],
        case_id="c-multi",
    )
    res = session.evaluate_case(c_multi, owner_id="owner-1")
    assert res.processing_status == "COMPLETED"
    assert res.case_score == 85 and res.case_level == "HIGH"
    assert len(res.targets) == 2
    # Target B (MEDIUM) still ran ML even though Target A was HIGH!
    assert ml.calls == 1 and fusion.calls == 1 and agent.calls == 2
    t_alpha = next(t for t in res.targets if "Alpha-01" in t.target_id)
    assert t_alpha.gates.P.status == "PASS"
    assert t_alpha.explanation_fallback_used is True
    assert "[Dự phòng]" in t_alpha.explanation

    # G20: Valid retraction removes P recommendation
    c_retract = _case(
        [
            ("s1", "Chuyên viên tư vấn A mời bạn đầu tư gói Alpha-01 và cam kết rút vốn không mất thêm phí ngoài.", "USER_PROVIDED"),
            ("s2", "Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư ngay hôm nay mới được rút.", "USER_PROVIDED"),
            ("s4", "Chuyên viên tư vấn A xin rút lại yêu cầu nộp phí mở khóa cho gói Alpha-01 vừa nêu, bạn rút vốn bình thường không cần nộp phí.", "USER_PROVIDED"),
        ],
        [("m1", "s1", "Chuyên viên tư vấn A"), ("m2", "s2", "Chuyên viên tư vấn A"), ("m4", "s4", "Chuyên viên tư vấn A")],
        case_id="c-multi",
    )
    res_retract = session.evaluate_case(c_retract, owner_id="owner-1", reopen=True, reopen_authorized=True)
    t_alpha_2 = next(t for t in res_retract.targets if "Alpha-01" in t.target_id)
    assert t_alpha_2.gates.P.status == "FAIL"
    assert t_alpha_2.actions == ()
    assert len(t_alpha_2.removed_actions) == 1
    assert t_alpha_2.removed_actions[0].lifecycle == "REMOVE"


def test_b5_end_to_end_replay_c01_c02_from_raw_text():
    inputs = json.loads((FIXTURE_DIR / "inputs.json").read_text(encoding="utf-8"))
    for name in ("C01_CASE", "C02_CASE"):
        profile = inputs["profiles"][name]
        sources = tuple(
            CaseSource(source=Source(source_id=s["source_id"], kind=s["kind"], content=s["content"]), provenance=s["provenance"])
            for s in profile["sources"]
        )
        messages = tuple(
            CaseMessage(message_id=m["message_id"], source_id=m["source_id"], speaker=m["speaker"], occurred=m["occurred"])
            for m in profile["messages"]
        )
        roles = {m["message_id"]: m["role"] for m in profile["messages"]}
        case_input = CaseInput(case_id=profile["case_id"], sources=sources, messages=messages)

        def _run():
            ml, fusion, agent = SpyMl(), SpyFusion(), ScriptedAgent([AgentOutput(status="SUFFICIENT")])
            s = CoreSession(profile["case_id"], "u1", ml_port=ml, fusion_port=fusion, agent_port=agent)
            return s.evaluate_case(case_input, owner_id="u1", speaker_roles=roles), ml.calls, agent.calls

        r1, ml1, ag1 = _run()
        r2, ml2, ag2 = _run()
        assert r1.snapshot_hash == r2.snapshot_hash
        assert r1.case_score == r2.case_score == (85 if name == "C01_CASE" else 95)
        assert r1.case_level == r2.case_level == "HIGH"
        assert ml1 == ml2 == 0 and ag1 == ag2 == 1
        expected = [("C01",)] if name == "C01_CASE" else [("C02",)]
        assert [t.matched_combinations for t in r1.targets] == expected
