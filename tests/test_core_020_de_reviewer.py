"""Additional reviewer counterexamples, locked before fixing."""
from eng01.domain.core_extensions import evaluate_extensions
from tests.test_core_020_extensions import make,run,PROFILES,transaction
from eng01.application.core_scenario_session import ScenarioSession
from eng01.application import RoutingConfig
from tests.test_core_020_b2_b3 import SpyAgentPort


def test_question_not_a_payment_instruction():
    _,scenarios=run(["Goi A, yeu cau P01. Ban phai chuyen tien dau tu vao tai khoan BANKX:AX?"],
        transactions=transaction(),transaction_links={"m0":"Q"})
    assert "C09" not in {s.code for s in scenarios}


def test_later_recipient_from_other_investment_not_borrowed():
    _,scenarios=run(["Goi A, yeu cau P01. Phai chuyen tien dau tu. Goi B. Tai khoan BANKX:AX chi de nhan von cho goi B."],
        transactions=transaction(),transaction_links={"m0":"Q"})
    assert "C09" not in {s.code for s in scenarios}


def test_unselected_personal_option_not_scored():
    text=PROFILES["C04"][0]+" Ban cung co the chuyen vao tai khoan cong ty, ban tu chon."
    c=make([text])
    s=ScenarioSession(c.case_id,"owner",config=RoutingConfig(ml_enabled=False),agent_port=SpyAgentPort())
    r=s.evaluate_case(c,owner_id="owner")
    assert "C04" not in {code for t in r.targets for code in t.matched_combinations}
    assert r.case_score==25


def test_migrated_payment_cannot_borrow_last_action():
    text=("Hãy đầu tư gói A, chúng tôi cam kết bao lỗ toàn bộ. Yêu cầu P01, tài khoản BANKX:AX. "
          "Gói A, yêu cầu P02. Để nạp vốn gói A, chuyển tiền vào tài khoản cá nhân của tôi.")
    _,scenarios=run([text])
    assert "C04" not in {s.code for s in scenarios}
