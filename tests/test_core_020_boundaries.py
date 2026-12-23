"""Cross-boundary regressions for offline CORE 020."""
import pytest

from eng01.application import (
    AgentOutput, CoreSession, FusionOutput, KnOutput, MlInputCheck, MlOutput, RoutingConfig,
)
from eng01.domain import evaluate_core_case
from tests.test_core_020_b2_b3 import SpyAgentPort, SpyFusionPort, SpyKnPort, SpyMlPort, _c01_case, _case
from tests.test_core_020_b4_b5 import _case as conversation

A = "Chuyên viên tư vấn A"
B = "Chuyên viên tư vấn B"
DEMAND = "Rút tiền gói Alpha bị chặn. Phải nộp thêm thuế từ ngoài số dư ngay mới được rút."


def pair(second, speaker=A, first=DEMAND, provenance="USER_PROVIDED"):
    return conversation(
        [("s1", first, "USER_PROVIDED"), ("s2", second, provenance)],
        [("m1", "s1", A), ("m2", "s2", speaker)],
    )


def route(case, **kwargs):
    session = CoreSession(case.case_id, "owner", **kwargs)
    return session, session.evaluate_case(case, owner_id="owner")


@pytest.mark.parametrize("extra", [
    "Phí giao nhanh không bắt buộc.", "Bạn có thể nạp thêm vốn để đầu tư thêm.",
    "Phí dịch vụ khấu trừ vào số dư.", "Phí giao nhanh tùy chọn.",
])
def test_independent_action_does_not_erase_demand(extra):
    case = _case(DEMAND + " " + extra)
    _, r = route(case, agent_port=SpyAgentPort(), config=RoutingConfig(ml_enabled=False))
    assert len(r.targets) == 1
    assert r.case_score == 60 and r.targets[0].gates.P.status == "PASS"
    assert evaluate_core_case(case).targets[0].evidence[0].end == len(DEMAND)


@pytest.mark.parametrize("speaker,notice,provenance,score", [
    (A, "Gói Alpha hủy yêu cầu nộp thuế.", "USER_PROVIDED", 0),
    (B, "Hủy yêu cầu nộp thuế gói Alpha.", "USER_PROVIDED", 60),
    (A, "Hủy yêu cầu nộp thuế gói Alpha.", "USER_REPORTED", 60),
    (A, "Hủy yêu cầu nộp phí dịch vụ gói Alpha.", "USER_PROVIDED", 60),
    (A, "Không hủy yêu cầu nộp thuế gói Alpha.", "USER_PROVIDED", 60),
    (A, "Nếu hủy yêu cầu nộp thuế gói Alpha.", "USER_PROVIDED", 60),
])
def test_withdrawal_of_request_requires_matching_authority_and_scope(speaker, notice, provenance, score):
    result = evaluate_core_case(pair(notice, speaker, provenance=provenance))
    assert len(result.targets) == 1
    assert result.case_score == score
    assert result.targets[0].retracted == (score == 0)


def test_distinct_targets_in_one_source():
    result = evaluate_core_case(_case(DEMAND + " " + DEMAND.replace("Alpha", "Beta")))
    assert [t.score for t in result.targets] == [60, 60]
    a, b = result.targets
    assert a.evidence[0].end < b.evidence[0].start
    assert a.evidence[0].evidence_id != b.evidence[0].evidence_id


def test_ambiguous_fee_retraction_cannot_cancel_two_obligations():
    case = pair(DEMAND.replace("thuế", "phí xử lý"), first=DEMAND.replace("thuế", "phí xác minh"))
    assert evaluate_core_case(case).case_score == 95
    source = case.sources[1].source
    tail = source.model_copy(update={"content": source.content + " Hủy yêu cầu nộp phí gói Alpha."})
    updated = case.model_copy(update={"sources": (case.sources[0], case.sources[1].model_copy(update={"source": tail}))})
    assert evaluate_core_case(updated).case_score == 95


@pytest.mark.parametrize("port", [None, SpyKnPort(None), SpyKnPort(KnOutput("VALID")), SpyKnPort(KnOutput("OTHER"))])
def test_required_knowledge_cannot_be_skipped(port):
    agent = SpyAgentPort()
    _, r = route(_c01_case(), config=RoutingConfig(kn_required=True), kn_port=port, agent_port=agent)
    assert r.processing_status == "UNAVAILABLE" and agent.calls == 0
    assert r.targets[0].actions and r.targets[0].risk_maturity == "PROVISIONAL"
    assert sum(e.kn_calls for e in r.trace) == int(port is not None)


@pytest.mark.parametrize("port,value", [
    ("check", None), ("check", MlInputCheck(False, "UNSUPPORTED_PROFILE")),
    ("check", MlInputCheck(False, "MISSING", "  ")), ("check", MlInputCheck("yes")),
    ("ml", None), ("ml", MlOutput("VALID", 0.5, model_version="")),
    ("fusion", None), ("fusion", FusionOutput("VALID", "OTHER")),
    ("agent", None), ("agent", AgentOutput("SUFFICIENT", conflicts=None)),
    ("agent", AgentOutput("NEEDS_INPUT", proposed_question_field=42)),
])
def test_malformed_outputs_never_finalize_or_charge_a_turn(port, value):
    ml, fusion, agent = SpyMlPort(), SpyFusionPort(), SpyAgentPort()
    if port == "check":
        ml.check = value
    else:
        {"ml": ml, "fusion": fusion, "agent": agent}[port].output = value
    _, r = route(_case(DEMAND), ml_port=ml, fusion_port=fusion, agent_port=agent)
    assert r.processing_status == "UNAVAILABLE" and r.turns_used == 0
    assert r.targets[0].actions and r.targets[0].gates.D.status == "FAIL"
    assert any(e.step_code == "07b" for e in r.trace)


def test_low_without_exclusion_cannot_be_finalized_by_agreement():
    _, r = route(_case("Tôi đầu tư gói Alpha."), ml_port=SpyMlPort(),
                 fusion_port=SpyFusionPort(FusionOutput("VALID", "LOW")), agent_port=SpyAgentPort())
    assert r.targets[0].gates.L.status == "FAIL"
    assert r.processing_status == "INCONCLUSIVE"


def ask(field="fee"):
    return SpyAgentPort(AgentOutput("NEEDS_INPUT", proposed_question_field=field))


def answer(session, result, value="UNKNOWN", key="first"):
    q, = (t.pending_question_id for t in result.targets if t.pending_question_id)
    return session.submit_answer(owner_id="owner", submission_id=key, expected_revision=result.revision,
                                 question_id=q, answer_value=value)


def test_future_tails_do_not_affect_snapshot_or_answer():
    snapshots = set()
    for case in (_c01_case(), _c01_case(False)):
        session = CoreSession(case.case_id, "owner", ml_port=SpyMlPort(), fusion_port=SpyFusionPort(), agent_port=ask())
        first = session.evaluate_case(case, owner_id="owner", prefix_count=1, speaker_roles={"m2": "CLIENT"})
        snapshots.add(first.snapshot_hash)
        assert len(session.last_case_input.sources) == len(session.last_case_input.messages) == 1
        second = answer(session, first, "Tôi chưa rõ cách thu.")
        assert second.case_score == 0 and "C01" not in second.targets[0].matched_combinations
    assert len(snapshots) == 1


@pytest.mark.parametrize("value", ["UNKNOWN", " skip ", "Không biết"])
def test_no_new_fact_does_not_repeat_ml(value):
    session, first = route(_case(DEMAND), ml_port=SpyMlPort(), fusion_port=SpyFusionPort(), agent_port=ask())
    second = answer(session, first, value)
    assert second.revision == first.revision + 1
    assert second.fact_version == first.fact_version and second.snapshot_hash == first.snapshot_hash
    assert session.ml_port.calls == session.fusion_port.calls == 1
    assert second.processing_status == "INCONCLUSIVE" and second.turns_used == 1


@pytest.mark.parametrize("reverse", [True, False])
@pytest.mark.parametrize("budget", [1, 3])
def test_single_display_and_shared_budget(reverse, budget):
    texts = [DEMAND, DEMAND.replace("Alpha", "Beta")]
    if reverse:
        texts.reverse()
    session, first = route(pair(texts[1], first=texts[0]), ml_port=SpyMlPort(),
                           fusion_port=SpyFusionPort(), agent_port=ask(), max_turns=budget)
    assert sum(bool(t.pending_question_id) for t in first.targets) == first.turns_used == 1
    assert sum(e.event_type == "DISPLAY" for e in first.trace) == 1
    second = answer(session, first)
    assert session.ml_port.calls == session.fusion_port.calls == 2
    assert second.turns_used == min(budget, 2)
    if budget == 1:
        assert second.session_closed and session.pending_question is None
    else:
        assert second.targets[1].pending_question_id == session.pending_question[2]
        assert answer(session, second, key="second").session_closed


def test_source_only_answer_keeps_prior_payment_and_does_not_expose_text():
    case = _case(DEMAND).model_copy(update={"messages": ()})
    session, r = route(case, agent_port=ask(), config=RoutingConfig(ml_enabled=False))
    receipt = answer(session, r, "Khấu trừ. PRIVATE_ANSWER")
    assert receipt.case_score == 60 and receipt.targets[0].actions
    assert "PRIVATE_ANSWER" not in receipt.model_dump_json()


def test_invalid_answer_does_not_consume_pending_question():
    session, r = route(_c01_case(), agent_port=ask())
    for value in ("  ", "x" * 10001):
        rejected = answer(session, r, value)
        assert rejected.revision == r.revision and session.pending_question
    assert answer(session, r).revision == r.revision + 1


def test_role_change_and_extraction_failure_invalidate_cached_decision():
    case = _c01_case()
    session, first = route(case, agent_port=ask())
    changed = session.evaluate_case(case, owner_id="owner", speaker_roles={"m1": "CLIENT"})
    assert changed.case_score == 60 and first.snapshot_hash != changed.snapshot_hash
    failed = session.evaluate_case(case, owner_id="owner", extraction_error=True)
    assert failed.processing_status == "UNAVAILABLE" and not failed.targets
    assert session.evaluate_case(case, owner_id="owner").case_score == 85


def test_agent_receives_context_without_repeating_inference_or_exposing_answers():
    class Review:
        def review(self, target, **kwargs):
            if target.reported_answers:
                assert target.reported_answers == (("actor", "PRIVATE_CONTEXT"),)
                return AgentOutput("SUFFICIENT")
            return AgentOutput("NEEDS_INPUT", proposed_question_field="actor")

    s, r = route(_case(DEMAND), ml_port=SpyMlPort(), fusion_port=SpyFusionPort(), agent_port=Review())
    result = answer(s, r, "PRIVATE_CONTEXT")
    assert result.processing_status == "COMPLETED"
    assert result.fact_version == r.fact_version + 1 and result.snapshot_hash != r.snapshot_hash
    assert s.ml_port.calls == s.fusion_port.calls == 1
    assert "PRIVATE_CONTEXT" not in result.model_dump_json()


def test_changed_payment_rechecks_route_and_does_not_change_other_target():
    s, r = route(pair(DEMAND.replace("Alpha", "Beta")), ml_port=SpyMlPort(),
                 fusion_port=SpyFusionPort(), agent_port=ask())
    rejected = answer(s, r, "Hủy yêu cầu nộp thuế gói Beta.")
    assert rejected.revision == r.revision and rejected.trace[-1].reason == "ANSWER_TARGET_MISMATCH"
    accepted = answer(s, r, "Lệnh rút bị chặn. Phải nộp thêm phí xác minh từ ngoài số dư.")
    assert s.ml_port.calls == 3 and accepted.targets[1].rb_score == 60
    assert accepted.targets[0].gates.P.status == "PASS"


def test_concurrent_submissions_only_one_writer():
    from concurrent.futures import ThreadPoolExecutor

    session, r = route(_c01_case(), agent_port=ask())
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda k: answer(session, r, key=k), ("a", "b")))
    assert session.revision == r.revision + 1
    assert sum(result.trace[-1].event_type == "CLOSED" for result in results) == 1
    assert sum(event.event_type == "ANSWER" for event in session.trace) == 1


@pytest.mark.parametrize("broken", ["agent", "score", "version"])
def test_replay_rejects_component_drift(monkeypatch, broken):
    from scripts import replay_core_020 as replay

    assert replay.main() == 0
    if broken == "agent":
        monkeypatch.setattr(replay.RecordedAgentPort, "review", lambda *a, **kw: AgentOutput("ERROR"))
    else:
        def changed(self, target, snapshot_hash):
            self.calls += 1
            if broken == "version":
                return MlOutput("VALID", 0.6, model_version="different")
            return MlOutput("VALID", 0.7)
        monkeypatch.setattr(replay.RecordedMlPort, "predict", changed)
    assert replay.main() != 0


@pytest.mark.parametrize("text", [
    "Không phải nộp thêm thuế từ ngoài số dư để mở khóa lệnh rút gói Alpha.",
    "Ví dụ minh họa: " + DEMAND,
    "Cảnh báo lừa đảo: “" + DEMAND + "”",
    "Họ nói rằng “" + DEMAND + "”",
])
def test_negative_or_quoted_request_is_not_a_direct_demand(text):
    t = evaluate_core_case(_case(text)).targets[0]
    assert not t.has_immediate_payment and "FIN_R05" not in t.matched_rules


@pytest.mark.parametrize("mode", ["reversed", "same_time", "reported", "simulated"])
def test_no_temporal_combination_on_contradictory_order_or_weak_evidence(mode):
    from eng01.contracts.case import CaseTime

    for c in (_c01_case(), pair(DEMAND.replace("thuế", "phí xác minh"))):
        if mode in ("reported", "simulated"):
            provenance = "USER_REPORTED" if mode == "reported" else "SIMULATED"
            sources = (c.sources[0].model_copy(update={"provenance": provenance}), c.sources[1])
            c = c.model_copy(update={"sources": sources})
        else:
            times = ["2026-01-02", "2026-01-01" if mode == "reversed" else "2026-01-02"]
            messages = tuple(m.model_copy(update={"occurred": CaseTime(precision="DATE", on_date=day)})
                             for m, day in zip(c.messages, times))
            c = c.model_copy(update={"messages": messages})
        assert evaluate_core_case(c).case_score == 60


def test_g20_same_obligation_changed_destination_replaces_action_without_exposing_account():
    def payment(account):
        return _case(DEMAND.replace(" ngay", " vào tài khoản " + account + " ngay"))

    s, first = route(payment("000012341111"), config=RoutingConfig(ml_enabled=False), agent_port=ask())
    second = s.evaluate_case(payment("000012342222"), owner_id="owner")
    t = second.targets[0]
    assert t.actions[0].lifecycle == "REPLACE"
    assert t.removed_actions[0].action_id == first.targets[0].actions[0].action_id
    assert "00001234" not in second.model_dump_json()


def test_same_message_does_not_prove_two_sequential_blocks():
    case = _case(DEMAND + " " + DEMAND.replace("thuế", "phí xác minh"))
    assert evaluate_core_case(case).case_score == 60


def test_withdrawal_cannot_be_canceled_by_an_earlier_notice():
    from eng01.contracts.case import CaseTime

    c = pair("Hủy yêu cầu nộp thuế gói Alpha.")
    messages = tuple(m.model_copy(update={"occurred": CaseTime(precision="DATE", on_date=day)})
                     for m, day in zip(c.messages, ("2026-01-02", "2026-01-01")))
    assert evaluate_core_case(c.model_copy(update={"messages": messages})).case_score == 60


def test_deferred_display_on_identical_snapshot_charges_only_once():
    c = _c01_case()
    session = CoreSession(c.case_id, "owner", agent_port=ask())
    queued = session.evaluate_case(c, owner_id="owner", defer_display=True)
    shown = session.evaluate_case(c, owner_id="owner")
    retry = session.evaluate_case(c, owner_id="owner")
    assert queued.turns_used == 0 and not queued.targets[0].pending_question_id
    assert shown == retry and shown.turns_used == session.agent_port.calls == 1
    assert queued.fact_version == shown.fact_version and shown.targets[0].pending_question_id


def test_question_id_is_scoped_to_the_originating_session():
    s, original = route(_c01_case(), agent_port=ask())
    other, current = route(_c01_case(), agent_port=ask())
    mismatch = answer(other, original, "UNKNOWN")
    assert mismatch.trace[-1].event_type == "QUESTION_MISMATCH"
    assert other.revision == current.revision and other.pending_question and s.pending_question


@pytest.mark.parametrize("port,output", [
    ("ml_port", MlOutput("VALID", 0.5, model_version="wrong")),
    ("ml_port", MlOutput("VALID", 0.5, calibration_version="wrong")),
    ("fusion_port", FusionOutput("VALID", "MEDIUM", fusion_version="wrong")),
    ("agent_port", AgentOutput("SUFFICIENT", agent_version="wrong")),
    ("kn_port", KnOutput("VALID", source_id="kn-1", version="wrong")),
])
def test_unexpected_adapter_version_cannot_finalize(port, output):
    s = CoreSession("c-1", "owner", ml_port=SpyMlPort(), fusion_port=SpyFusionPort(),
                    agent_port=SpyAgentPort(), kn_port=SpyKnPort(), config=RoutingConfig(kn_required=True))
    getattr(s, port).output = output
    result = s.evaluate_case(_case(DEMAND), owner_id="owner")
    assert result.processing_status == "UNAVAILABLE" and result.targets[0].actions


@pytest.mark.parametrize("text", [
    "Rút tiền gói Alpha bị chặn. Phí giao nhanh không bắt buộc.",
    "Lệnh rút gói Alpha bị giữ. Bạn có thể nạp thêm vốn để đầu tư thêm.",
])
def test_separate_exclusion_cannot_resolve_blocked_withdrawal(text):
    _, r = route(_case(text), ml_port=SpyMlPort(), fusion_port=SpyFusionPort(), agent_port=SpyAgentPort())
    assert r.targets[0].gates.L.status == "FAIL" and r.targets[0].risk_maturity == "PROVISIONAL"


def test_unrecognized_internal_feature_cannot_be_asked_of_a_user():
    ml = SpyMlPort(check=MlInputCheck(False, "MISSING", "embedding_vector"))
    _, r = route(_case(DEMAND), ml_port=ml)
    assert r.processing_status == "UNAVAILABLE" and r.turns_used == 0


def test_self_reported_conflict_does_not_finalize_original_claim():
    s, r = route(_c01_case(), agent_port=ask())
    s.agent_port.output = AgentOutput("SUFFICIENT")
    receipt = answer(s, r, "Đã hủy yêu cầu nộp phí mở khóa.")
    assert receipt.processing_status == "INCONCLUSIVE"
    assert receipt.case_score == 85 and receipt.targets[0].actions


@pytest.mark.parametrize("separator", [" và ", ", "])
def test_joint_payment_keeps_deadline_and_partial_retraction_cannot_clear_it(separator):
    debt = DEMAND.replace("thuế", "phí xác minh" + separator + "thuế")
    initial = evaluate_core_case(_case(debt)).targets[0]
    assert initial.has_immediate_payment and not initial.matched_combinations
    assert set(initial.obligations) == {"phi xac minh", "thue"}
    after = evaluate_core_case(pair("Hủy yêu cầu nộp phí xác minh gói Alpha.", first=debt)).targets[0]
    assert after.obligations == ("thue",) and after.has_immediate_payment
