"""New challenge set locked before executing against 627829d."""
from dataclasses import replace
from pathlib import Path

import pytest
from eng01.application.core_scenario_session import ScenarioSession
from eng01.application import RoutingConfig
from eng01.domain.core_extensions import evaluate_extensions,ExtensionConfig
from tests.test_core_020_extensions import make,run,PROFILES,transaction,reference
from tests.test_core_020_b2_b3 import SpyAgentPort

RECRUIT="Gói A, yêu cầu P01. Tuyển người đầu tư để nhận hoa hồng từ vốn góp của cấp gián tiếp."
PRESSURE="Bạn phải nạp 200 VND nếu không mất quyền đầu tư."


@pytest.mark.parametrize("suffix",[
 " Bản thông báo sau là ví dụ về hợp đồng.",
 " Tôi đang đọc tài liệu “quy tắc giao dịch”.",
 " Phí sao kê không bắt buộc.",
])
def test_neutral_tail_does_not_cancel_clear_recruitment(suffix):
    signals,_=run([RECRUIT+suffix])
    assert any(s.rule_id=="FIN_R06" and s.state=="MATCHED" for s in signals)


@pytest.mark.parametrize("prefix",[
 "Bạn phải chuyển tiền đầu tư, nhưng không được nói dối mục đích với ngân hàng.",
 "Bạn phải chuyển tiền đầu tư và không khai sai mục đích với ngân hàng.",
 "Bạn phải chuyển tiền đầu tư, tuyệt đối đừng nói dối ngân hàng.",
])
def test_instruction_to_be_truthful_not_false_purpose(prefix):
    signals,_=run(["Gói A, yêu cầu P01. "+prefix])
    assert not any(s.rule_id=="FIN_R07" and s.state=="MATCHED" for s in signals)


@pytest.mark.parametrize("text",[
 "Không nhận hoa hồng từ vốn góp của cấp gián tiếp khi tuyển người đầu tư.",
 "Tuyển người đầu tư nhưng không được hưởng thưởng từ tiền góp của cấp hai.",
])
def test_negated_indirect_reward_not_a_guaranteed_reward(text):
    signals,_=run(["Gói A, yêu cầu P01. "+text])
    assert not any(s.rule_id=="FIN_R06" and s.state=="MATCHED" for s in signals)


@pytest.mark.parametrize("amount",["1.5","1,5"])
def test_decimal_amounts_do_not_break_event_boundaries(amount):
    texts=[f"Gói A, yêu cầu P01. Bạn đã nhận khoản rút {amount} VND.",
           "Gói A, yêu cầu P01. Bạn phải nạp 1.6 VND nếu không mất quyền đầu tư."]
    signals,scenarios=run(texts)
    assert any(s.rule_id=="REL_R02" and s.state=="MATCHED" for s in signals)
    assert "C03" in {s.code for s in scenarios}


def test_amount_cannot_borrow_suffix_of_thousands_group():
    texts=["Gói A, yêu cầu P01. Bạn đã nhận khoản rút 1.000 VND.",
           "Gói A, yêu cầu P01. Bạn phải nạp 500 VND nếu không mất quyền đầu tư."]
    signals,scenarios=run(texts)
    assert "C03" not in {s.code for s in scenarios}
    assert not any(s.rule_id=="REL_R02" and s.state=="MATCHED" for s in signals)


def test_wrong_fee_retraction_not_retraction_of_topup():
    _,scenarios=run(PROFILES["C07"]+["Gói A, yêu cầu P01. Hủy yêu cầu nộp phí sao kê."])
    assert "C07" in {s.code for s in scenarios}


def test_topup_cancellation_keeps_unrelated_recruitment_observation():
    signals,scenarios=run([RECRUIT+" "+PRESSURE,
        "Gói A, yêu cầu P01. Hủy yêu cầu nạp P01."])
    assert "C07" not in {s.code for s in scenarios}
    assert any(s.rule_id=="FIN_R06" and s.state=="MATCHED" for s in signals)


@pytest.mark.parametrize("warning",["Cảnh báo: ","Ví dụ: "])
def test_scoped_url_warning_never_asserts_brand_mismatch(warning):
    cfg=ExtensionConfig(url_version="v1",suffixes=("test",),brand_hosts=(("Orion","orion.test"),),
         tlds=("test",),subdomain_brands=("orion",),shorteners=("orion.other.test",))
    signals,_=run(["Gói A, yêu cầu P01. "+warning+"Tôi đại diện Orion. Mở https://orion.other.test/path"],config=cfg)
    assert not any(s.rule_id.startswith("URL") and s.state=="MATCHED" for s in signals)


def test_question_scope_is_per_action_not_whole_target():
    signals,_=run(["Gói A, yêu cầu P01. Để nạp vốn gói A, chuyển tiền vào tài khoản cá nhân của tôi. "
                   "Gói A, yêu cầu P02. Phải chuyển tiền đầu tư vào tài khoản BANKX:AX."])
    assert any(s.rule_id=="CTX_R06" and s.action=="p02" and s.state=="MATCHED" for s in signals)


def test_recipient_prefix_cannot_match_longer_token():
    _,scenarios=run(["Gói A, yêu cầu P01. Phải chuyển tiền đầu tư vào tài khoản BANKX:AX-OTHER."],
        transactions=transaction(),transaction_links={"m0":"Q"})
    assert "C09" not in {s.code for s in scenarios}


def test_same_source_multiple_recipients_is_unknown_for_transaction_join():
    _,scenarios=run(["Gói A, yêu cầu P01. Phải chuyển tiền đầu tư vào tài khoản BANKX:AX hoặc tài khoản BANKX:BY."],
        transactions=transaction(),transaction_links={"m0":"Q"})
    assert "C09" not in {s.code for s in scenarios}


def test_reference_with_mutually_exclusive_assertions_cannot_exclude_payment():
    ref=reference()
    ref.update(provenance="REFERENCE",authorizes_collection=True,denies_collection=True)
    signals,_=run(PROFILES["C04"],config=ExtensionConfig(references=(ref,)))
    assert not any(s.rule_id=="FIN_R04" and s.reason=="VERIFIED_COLLECTION_AUTHORITY" for s in signals)


@pytest.mark.parametrize("disabled",["OBS_R06","OBS_R02"])
def test_ablation_removes_dependencies_before_relations(disabled):
    _,scenarios=run(PROFILES["C03"],disabled_groups=(disabled,))
    assert "C03" not in {s.code for s in scenarios}


def test_fin01_missing_target_does_not_generate_new_target_from_partial_scope():
    signals,_=run(["Mời bạn đầu tư, bên em bảo đảm lợi nhuận 2% mỗi tháng."])
    assert not any(s.rule_id=="FIN_R01" and s.state=="MATCHED" and not s.target for s in signals)


def test_new_context_keeps_inference_off_after_answer():
    import json
    from tests.test_core_020_b2_b3 import SpyKnPort,AgentOutput
    c=make(PROFILES["C09"])
    agent=SpyAgentPort(AgentOutput("NEEDS_INPUT",proposed_question_field="source"))
    s=ScenarioSession(c.case_id,"owner",config=RoutingConfig(ml_enabled=False),agent_port=agent,
        kn_port=SpyKnPort(),transaction_json=json.dumps(transaction()),transaction_links=(("m0","Q"),))
    a=s.evaluate_case(c,owner_id="owner")
    result=s.submit_answer(owner_id="owner",submission_id="u",expected_revision=a.revision,
        question_id=s.pending_question[2],answer_value="UNKNOWN")
    assert all(e.ml_calls==e.fusion_calls==0 for e in result.trace)
    assert all(t.risk_maturity!="FINAL" for t in result.targets)
