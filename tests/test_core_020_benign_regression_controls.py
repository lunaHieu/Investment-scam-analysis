"""Review controls for negated prohibitions and separate affirmative predicates."""
import pytest
from tests.test_core_020_extensions import run


@pytest.mark.parametrize("text",[
 "Phải chuyển tiền đầu tư và không cấm nói dối ngân hàng.",
 "Phải chuyển tiền đầu tư và không phản đối việc nói dối ngân hàng.",
])
def test_negated_prohibition_is_not_proof_of_truthful_instruction(text):
    signals,_=run(["Gói A, yêu cầu P01. "+text])
    assert not any(s.rule_id=="FIN_R07" and s.state=="EXCLUDED" for s in signals)


def test_personal_information_warning_does_not_hide_false_bank_purpose():
    text=("Gói A, yêu cầu P01. Phải chuyển tiền đầu tư và tránh khai sai thông tin cá nhân "
          "nhưng nói dối ngân hàng về mục đích chuyển tiền.")
    signals,_=run([text])
    assert any(s.rule_id=="FIN_R07" and s.state=="MATCHED" for s in signals)
