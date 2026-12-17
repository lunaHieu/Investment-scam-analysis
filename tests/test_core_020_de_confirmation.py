"""Post-fix counterexamples frozen before running; synthetic, not channel qualification."""
from dataclasses import replace
import pytest
from eng01.domain.core_extensions import ExtensionConfig
from eng01.application.core_scenario_session import ScenarioSession
from eng01.application import RoutingConfig
from tests.test_core_020_extensions import make,run,PROFILES,transaction,reference
from tests.test_core_020_b2_b3 import SpyAgentPort


@pytest.mark.parametrize("ending",["?", " ?"])
def test_question_with_spacing_does_not_match_payment(ending):
    _,paths=run(["Gói A, mã thanh toán P09. Bạn phải thanh toán đầu tư vào tài khoản BANKX:AX"+ending],
        transactions=transaction(),transaction_links={"m0":"Q"})
    assert "C09" not in {p.code for p in paths}


def test_valid_assertion_still_matches_warning_reference():
    _,paths=run(PROFILES["C09"],transactions=transaction(),transaction_links={"m0":"Q"})
    assert "C09" in {p.code for p in paths}


@pytest.mark.parametrize("separator",[",","."])
def test_fractional_usd_increase(separator):
    a=f"10{separator}25";b=f"11{separator}75"
    signals,paths=run([f"Gói A, yêu cầu P01. Bạn đã nhận khoản rút {a} USD.",
                      f"Gói A, yêu cầu P01. Bạn phải nạp {b} USD nếu không mất quyền hưởng."])
    assert "C03" in {p.code for p in paths}
    assert any(s.rule_id=="REL_R02" and s.state=="MATCHED" for s in signals)


def test_ambiguous_grouping_is_not_a_fraction():
    _,paths=run(["Gói A, yêu cầu P01. Bạn đã nhận khoản rút 20.000 USD.",
                "Gói A, yêu cầu P01. Bạn phải nạp 25 USD nếu không mất quyền hưởng."])
    assert "C03" not in {p.code for p in paths}


@pytest.mark.parametrize("text",[
 "Bạn phải chuyển tiền và không nên khai sai mục đích với ngân hàng.",
 "Bạn phải chuyển tiền nhưng đừng nói dối ngân hàng.",
])
def test_truthful_bank_instruction_is_not_false_purpose(text):
    signals,_=run(["Gói A, yêu cầu P01. "+text])
    assert not any(s.rule_id=="FIN_R07" and s.state=="MATCHED" for s in signals)


def test_nonmandatory_reward_is_not_positive_indirect_reward():
    signals,_=run(["Gói A, yêu cầu P01. Tuyển thành viên nhưng không nên nhận hoa hồng từ vốn góp của cấp ba."])
    assert not any(s.rule_id=="FIN_R06" and s.state=="MATCHED" for s in signals)


def test_scope_does_not_lose_earlier_assertion_when_later_quote_is_unrelated():
    text="Gói A, yêu cầu P01. Giới thiệu thành viên để hưởng thưởng từ tiền góp của cấp hai."
    signals,_=run([text+" Tôi đang đọc văn bản “chương trình dịch vụ”."])
    assert any(s.rule_id=="FIN_R06" and s.state=="MATCHED" for s in signals)


@pytest.mark.parametrize("who",["Đại diện Nam","Đại diện Khác"])
def test_partial_retraction_retains_recruitment(who):
    c=make(PROFILES["C07"]+["Gói A, yêu cầu P01. Hủy yêu cầu nạp P01."])
    c=c.model_copy(update={"messages":(*c.messages[:-1],c.messages[-1].model_copy(update={"speaker":who}))})
    from eng01.domain.core_extensions import evaluate_extensions
    signals,paths=evaluate_extensions(c)
    assert any(s.rule_id=="FIN_R06" and s.state=="MATCHED" for s in signals)
    assert ("C07" in {p.code for p in paths}) == (who!="Đại diện Nam")


def test_conflicting_documents_do_not_authorize_exclusion():
    allow=reference();allow.update(source_id="allow",provenance="REFERENCE",denies_collection=False,authorizes_collection=True)
    deny=reference();deny.update(source_id="deny",provenance="REFERENCE")
    signals,_=run(PROFILES["C04"],config=ExtensionConfig(references=(allow,deny)))
    assert any(s.rule_id=="REL_R03" and s.state=="UNKNOWN" for s in signals)
    assert not any(s.reason=="VERIFIED_COLLECTION_AUTHORITY" for s in signals)


def test_receiver_delimiter_is_part_of_identity():
    _,paths=run(["Gói A, yêu cầu P01. Phải chuyển tiền đầu tư vào tài khoản BANKX:AX_OTHER."],
        transactions=transaction(),transaction_links={"m0":"Q"})
    assert "C09" not in {p.code for p in paths}


def test_parent_ablation_removes_relation():
    _,paths=run(PROFILES["C03"],disabled_groups=("OBS_R06",))
    assert "C03" not in {p.code for p in paths}


def test_duplicate_sum_remains_one_behavior_with_different_source_ids():
    text="Gói A, yêu cầu P01. Giới thiệu thành viên để hưởng thưởng từ tiền góp của cấp ba."
    c=make([text,text,text])
    s=ScenarioSession(c.case_id,"owner",score_mode="sum_capped",config=RoutingConfig(ml_enabled=False),agent_port=SpyAgentPort())
    assert s.evaluate_case(c,owner_id="owner").case_score==35
