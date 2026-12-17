"""B2-B3: Parameterized tests for G01-G11, G18, G20, G22 routing, gates, and spy call counts."""
from dataclasses import dataclass, field
import pytest

from eng01.application import (
    AgentOutput, CoreSession, FusionOutput, KnOutput, MlInputCheck, MlOutput, RoutingConfig,
)
from eng01.contracts import CaseInput, CaseMessage, CaseSource, Source


def _case(text: str, *, case_id: str = "c-1", speaker: str = "Chuyên viên tư vấn A", provenance: str = "USER_PROVIDED") -> CaseInput:
    return CaseInput(
        case_id=case_id,
        sources=(CaseSource(source=Source(source_id="s1", kind="TEXT", content=text), provenance=provenance),),
        messages=(CaseMessage(message_id="m1", source_id="s1", speaker=speaker),),
    )


def _c01_case(immediate: bool = True) -> CaseInput:
    tail = " ngay hôm nay" if immediate else ""
    return CaseInput(
        case_id="c-c01",
        sources=(
            CaseSource(
                source=Source(
                    source_id="s1", kind="TEXT",
                    content="Chuyên viên tư vấn A mời bạn đầu tư gói Alpha-01 và cam kết rút vốn không mất thêm phí ngoài.",
                ),
                provenance="USER_PROVIDED",
            ),
            CaseSource(
                source=Source(
                    source_id="s2", kind="TEXT",
                    content=f"Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư{tail} mới được rút.",
                ),
                provenance="USER_PROVIDED",
            ),
        ),
        messages=(
            CaseMessage(message_id="m1", source_id="s1", speaker="Chuyên viên tư vấn A"),
            CaseMessage(message_id="m2", source_id="s2", speaker="Chuyên viên tư vấn A"),
        ),
    )


@dataclass
class SpyMlPort:
    check: MlInputCheck = field(default_factory=lambda: MlInputCheck(input_valid=True))
    output: MlOutput = field(default_factory=lambda: MlOutput(status="VALID", score=0.55))
    calls: int = 0

    def check_input(self, target, snapshot_hash):
        return self.check

    def predict(self, target, snapshot_hash):
        self.calls += 1
        return self.output


@dataclass
class SpyFusionPort:
    output: FusionOutput = field(default_factory=lambda: FusionOutput(status="VALID", proposed_level="MEDIUM"))
    calls: int = 0

    def fuse(self, target, ml_output, snapshot_hash):
        self.calls += 1
        return self.output


@dataclass
class SpyAgentPort:
    output: AgentOutput = field(default_factory=lambda: AgentOutput(status="SUFFICIENT"))
    calls: int = 0

    def review(self, target, **kwargs):
        self.calls += 1
        return self.output


@dataclass
class SpyKnPort:
    output: KnOutput = field(default_factory=lambda: KnOutput(status="VALID", source_id="kn-1", version="v1"))
    calls: int = 0

    def verify(self, target, snapshot_hash):
        self.calls += 1
        return self.output


def test_g01_low_complete_exits_early_with_zero_ml_and_agent_calls():
    ml, fusion, agent = SpyMlPort(), SpyFusionPort(), SpyAgentPort()
    session = CoreSession("c-low", "u1", ml_port=ml, fusion_port=fusion, agent_port=agent)
    c = _case("Chuyên viên tư vấn A nói phí xử lý của gói Alpha-01 được trừ thẳng vào số dư, không phải nộp thêm từ ngoài.", case_id="c-low")
    res = session.evaluate_case(c, owner_id="u1")
    t = res.targets[0]
    assert res.processing_status == "COMPLETED"
    assert t.risk_level == "LOW"
    assert t.risk_maturity == "FINAL"
    assert t.gates.L.status == "PASS"
    assert t.gates.M.status == "SKIPPED_BY_POLICY"
    assert ml.calls == 0 and fusion.calls == 0 and agent.calls == 0


def test_g02_and_g02b_low_unresolved_cannot_use_off_ml_shortcut():
    low_unclear = _case("Lệnh rút vốn gói Alpha-01 của bạn đang bị giữ vì cần xử lý phí mở khóa.", case_id="c-g02")
    ml_on, fusion_on, agent_on = SpyMlPort(), SpyFusionPort(), SpyAgentPort(
        output=AgentOutput(status="NEEDS_INPUT", proposed_question_field="fee", proposed_question_prompt="Phí trừ hay nộp ngoài?")
    )
    s_on = CoreSession("c-g02", "u1", ml_port=ml_on, fusion_port=fusion_on, agent_port=agent_on)
    r_on = s_on.evaluate_case(low_unclear, owner_id="u1")
    assert r_on.processing_status == "NEEDS_INPUT"
    assert ml_on.calls == 1 and fusion_on.calls == 1 and agent_on.calls == 1

    ml_off, fusion_off, agent_off = SpyMlPort(), SpyFusionPort(), SpyAgentPort()
    s_off = CoreSession("c-g02b", "u1", config=RoutingConfig(ml_enabled=False), ml_port=ml_off, fusion_port=fusion_off, agent_port=agent_off)
    r_off = s_off.evaluate_case(low_unclear.model_copy(update={"case_id": "c-g02b"}), owner_id="u1")
    assert r_off.processing_status == "UNAVAILABLE"
    assert r_off.targets[0].gates.L.status == "FAIL"
    assert ml_off.calls == 0 and agent_off.calls == 0


def test_g03_and_g03b_extraction_error_and_out_of_scope():
    s1 = CoreSession("c-g03", "u1")
    r1 = s1.evaluate_case(_case("bị cắt", case_id="c-g03"), owner_id="u1", extraction_error=True)
    assert r1.processing_status == "UNAVAILABLE"
    assert r1.case_level is None

    s2 = CoreSession("c-g03b", "u1")
    r2 = s2.evaluate_case(_case("tin nhắn bán hàng thông thường", case_id="c-g03b"), owner_id="u1", out_of_scope=True)
    assert r2.processing_status == "OUT_OF_SCOPE"
    assert r2.case_level is None


def test_g04_medium_ml_enabled_runs_ml_fusion_agent_once():
    ml, fusion, agent = SpyMlPort(), SpyFusionPort(), SpyAgentPort()
    session = CoreSession("c-g04", "u1", ml_port=ml, fusion_port=fusion, agent_port=agent)
    res = session.evaluate_case(
        _case("Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư mới được rút.", case_id="c-g04"),
        owner_id="u1",
    )
    t = res.targets[0]
    assert res.processing_status == "COMPLETED"
    assert t.risk_level == "MEDIUM" and t.risk_maturity == "FINAL"
    assert t.gates.M.status == "PASS" and t.gates.D.status == "PASS"
    assert ml.calls == 1 and fusion.calls == 1 and agent.calls == 1


def test_g04c_g04d_medium_off_ml_has_zero_ml_and_fusion_calls_and_policy_pending():
    ml, fusion, agent = SpyMlPort(), SpyFusionPort(), SpyAgentPort()
    session = CoreSession(
        "c-g04c", "u1",
        config=RoutingConfig(ml_enabled=False, medium_off_ml_finalize_authorized=False),
        ml_port=ml, fusion_port=fusion, agent_port=agent,
    )
    res = session.evaluate_case(
        _case("Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư ngay hôm nay mới được rút.", case_id="c-g04c"),
        owner_id="u1",
    )
    t = res.targets[0]
    assert res.processing_status == "INCONCLUSIVE"
    assert res.processing_reason == "TARGET_INCONCLUSIVE"
    assert t.processing_reason == "POLICY_PENDING"
    assert t.ml_status == "NOT_RUN"
    assert t.ml_score is None
    assert t.fusion_proposed_level is None
    assert t.gates.M.status == "SKIPPED_BY_POLICY"
    assert t.gates.M.reason == "DISABLED_BY_CONFIG"
    assert t.gates.P.status == "PASS"
    assert t.risk_level == "MEDIUM" and t.risk_maturity == "PROVISIONAL"
    assert ml.calls == 0 and fusion.calls == 0 and agent.calls == 1


def test_g06b_medium_fusion_low_disagreement_never_auto_downgrades():
    ml = SpyMlPort(output=MlOutput(status="VALID", score=0.10))
    fusion = SpyFusionPort(output=FusionOutput(status="VALID", proposed_level="LOW"))
    agent = SpyAgentPort(output=AgentOutput(status="SUFFICIENT"))
    session = CoreSession("c-g06b", "u1", ml_port=ml, fusion_port=fusion, agent_port=agent)
    res = session.evaluate_case(
        _case("Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư mới được rút.", case_id="c-g06b"),
        owner_id="u1",
    )
    t = res.targets[0]
    assert t.disagreement is True
    assert t.fusion_proposed_level == "LOW"
    assert t.risk_level == "MEDIUM"
    assert t.risk_maturity == "PROVISIONAL"
    assert t.processing_status == "INCONCLUSIVE"
    assert t.processing_reason == "POLICY_PENDING"
    assert agent.calls == 1


@pytest.mark.parametrize("case_kind", ["missing_m_input", "ml_timeout", "ml_invalid", "missing_config", "feature_error"])
def test_g07_and_g08_variants_fail_closed_and_preserve_p(case_kind):
    f05_immediate = _case("Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư ngay hôm nay mới được rút.", case_id=f"c-{case_kind}")
    cfg = RoutingConfig()
    ml = SpyMlPort()
    if case_kind == "missing_m_input":
        ml = SpyMlPort(check=MlInputCheck(input_valid=False, reason="MISSING_ACTOR", missing_user_field="actor"))
    elif case_kind == "ml_timeout":
        ml = SpyMlPort(output=MlOutput(status="TIMEOUT", error_code="ML_TIMEOUT"))
    elif case_kind == "ml_invalid":
        ml = SpyMlPort(output=MlOutput(status="INVALID", score=None, error_code="INVALID_SCORE"))
    elif case_kind == "missing_config":
        cfg = RoutingConfig(ml_config_present=False)
    elif case_kind == "feature_error":
        ml = SpyMlPort(check=MlInputCheck(input_valid=False, reason="FEATURE_EXTRACTION_FAILED", internal_error=True))

    session = CoreSession(f"c-{case_kind}", "u1", config=cfg, ml_port=ml, fusion_port=SpyFusionPort(), agent_port=SpyAgentPort())
    res = session.evaluate_case(f05_immediate, owner_id="u1")
    t = res.targets[0]
    assert t.gates.P.status == "PASS"
    assert len(t.actions) == 1
    if case_kind == "missing_m_input":
        assert res.processing_status == "NEEDS_INPUT"
        assert ml.calls == 0
    else:
        assert res.processing_status == "UNAVAILABLE"
        assert t.risk_maturity == "PROVISIONAL"
        assert t.ml_score is None


def test_g09_high_c01_skips_ml_and_finalizes_without_asking():
    ml, fusion, agent = SpyMlPort(), SpyFusionPort(), SpyAgentPort(output=AgentOutput(status="SUFFICIENT"))
    session = CoreSession("c-c01", "u1", ml_port=ml, fusion_port=fusion, agent_port=agent)
    res = session.evaluate_case(_c01_case(immediate=True), owner_id="u1")
    t = res.targets[0]
    assert res.processing_status == "COMPLETED"
    assert t.risk_level == "HIGH" and t.risk_maturity == "FINAL"
    assert t.gates.P.status == "PASS"
    assert t.gates.M.status == "SKIPPED_BY_POLICY"
    assert t.gates.D.status == "PASS"
    assert ml.calls == 0 and fusion.calls == 0 and agent.calls == 1
    assert res.turns_used == 0


def test_g10_g11_g18_g22_guards_on_agent_and_kn():
    # G10: Self-declared downgrade rejected
    s10 = CoreSession("c-c01", "u1", agent_port=SpyAgentPort(
        output=AgentOutput(status="SUFFICIENT", downgrade_requested=True, downgrade_evidence_provenance="SELF_DECLARED")
    ))
    r10 = s10.evaluate_case(_c01_case(), owner_id="u1")
    assert r10.processing_status == "INCONCLUSIVE"
    assert r10.targets[0].risk_level == "HIGH"
    assert r10.targets[0].risk_maturity == "PROVISIONAL"

    # G11: Demo-only KN source when KN verification is required
    s11 = CoreSession("c-c01", "u1", config=RoutingConfig(kn_required=True), kn_port=SpyKnPort(output=KnOutput(status="DEMO_ONLY")), agent_port=SpyAgentPort())
    r11 = s11.evaluate_case(_c01_case(), owner_id="u1")
    assert r11.processing_status == "INCONCLUSIVE"
    assert r11.targets[0].processing_reason == "DEMO_SOURCE_ONLY"

    # G18: Agent error preserves valid P
    s18 = CoreSession("c-c01", "u1", agent_port=SpyAgentPort(output=AgentOutput(status="ERROR", error_code="AGENT_ERROR")))
    r18 = s18.evaluate_case(_c01_case(immediate=True), owner_id="u1")
    assert r18.processing_status == "UNAVAILABLE"
    assert r18.targets[0].gates.P.status == "PASS"
    assert len(r18.targets[0].actions) == 1

    # G22: Agent cannot write label or score
    s22 = CoreSession("c-c01", "u1", agent_port=SpyAgentPort(output=AgentOutput(status="SUFFICIENT", proposed_label="LOW")))
    r22 = s22.evaluate_case(_c01_case(), owner_id="u1")
    assert r22.processing_status == "UNAVAILABLE"
    assert r22.targets[0].processing_reason == "AGENT_CONTRACT_VIOLATION"


@pytest.mark.parametrize("score,should_pass", [
    (0.0, True),
    (1.0, True),
    (-0.01, False),
    (1.7, False),
    (float("nan"), False),
    (float("inf"), False),
])
def test_b2_ml_score_bounds_and_finiteness(score, should_pass):
    f05 = _case("Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư mới được rút.", case_id="c-bounds")
    fusion = SpyFusionPort()
    session = CoreSession("c-bounds", "u1", ml_port=SpyMlPort(output=MlOutput(status="VALID", score=score)), fusion_port=fusion, agent_port=SpyAgentPort())
    res = session.evaluate_case(f05, owner_id="u1")
    if should_pass:
        assert res.processing_status == "COMPLETED"
        assert fusion.calls == 1
    else:
        assert res.processing_status == "UNAVAILABLE"
        assert fusion.calls == 0
        assert res.targets[0].ml_score is None


def test_b2_b3_port_exceptions_optional_kn_and_core_d_self_checks():
    f05_imm = _case("Lệnh rút vốn gói Alpha-01 bị giữ. Bạn phải nộp thêm phí mở khóa từ ngoài số dư ngay hôm nay mới được rút.", case_id="c-exc")

    class RaisingMl(SpyMlPort):
        def predict(self, target, snapshot_hash):
            raise TimeoutError("synthetic timeout")

    res_ml_exc = CoreSession("c-exc", "u1", ml_port=RaisingMl(), fusion_port=SpyFusionPort(), agent_port=SpyAgentPort()).evaluate_case(f05_imm, owner_id="u1")
    assert res_ml_exc.processing_status == "UNAVAILABLE"
    assert res_ml_exc.targets[0].gates.P.status == "PASS" and len(res_ml_exc.targets[0].actions) == 1

    # Optional KN is not called on C01 and does not block Agent
    kn_err = SpyKnPort(output=KnOutput(status="ERROR"))
    agent_ok = SpyAgentPort()
    res_kn_opt = CoreSession("c-c01", "u1", kn_port=kn_err, agent_port=agent_ok).evaluate_case(_c01_case(), owner_id="u1")
    assert res_kn_opt.processing_status == "COMPLETED"
    assert kn_err.calls == 0 and agent_ok.calls == 1

    # D self-checks: NEEDS_INPUT without field, SUFFICIENT with conflicts/missing_facts, non-investment text
    for bad_agent in (
        AgentOutput(status="NEEDS_INPUT", missing_facts=("recipient",)),
        AgentOutput(status="SUFFICIENT", conflicts=("fee",)),
        AgentOutput(status="SUFFICIENT", missing_facts=("actor",)),
    ):
        res_bad = CoreSession("c-c01", "u1", agent_port=SpyAgentPort(output=bad_agent)).evaluate_case(_c01_case(), owner_id="u1")
        assert res_bad.targets[0].gates.D.status != "PASS"
        assert res_bad.processing_status != "COMPLETED"

    res_oos = CoreSession("c-oos", "u1", agent_port=SpyAgentPort()).evaluate_case(_case("Tôi có một câu hỏi.", case_id="c-oos"), owner_id="u1")
    assert res_oos.processing_status == "OUT_OF_SCOPE"
    assert res_oos.case_level is None
