"""Behavior regressions for benign financial-service instructions."""
import pytest
from eng01.domain import ExtensionConfig
from tests.test_core_020_extensions import run,PROFILES
from eng01.domain.public_suffix import registrable_domain


@pytest.mark.parametrize("text",[
 "Phải chuyển tiền đầu tư, nghiêm cấm nói dối với ngân hàng.",
 "Phải chuyển tiền đầu tư và đừng bao giờ nói dối ngân hàng.",
 "Phải chuyển tiền đầu tư, không được phép khai sai với ngân hàng.",
 "Phải chuyển tiền đầu tư, cần tránh việc khai sai với ngân hàng.",
 "Phải chuyển tiền đầu tư, phản đối việc nói dối ngân hàng.",
])
def test_truthful_bank_instructions(text):
    signals,_=run(["Gói A, yêu cầu P01. "+text])
    assert not any(s.rule_id=="FIN_R07" and s.state=="MATCHED" for s in signals)


@pytest.mark.parametrize("text",[
 "Tuyển người nhưng không hề được hưởng hoa hồng từ vốn góp của cấp hai.",
 "Tuyển người nhưng tuyệt đối cấm nhận hoa hồng từ tiền góp của cấp ba.",
])
def test_prohibited_reward_not_a_reward_offer(text):
    signals,_=run(["Gói A, yêu cầu P01. "+text])
    assert not any(s.rule_id=="FIN_R06" and s.state=="MATCHED" for s in signals)


def test_prohibition_in_a_different_clause_does_not_cancel_real_false_purpose():
    signals,_=run(["Gói A, yêu cầu P01. Cấm sử dụng điện thoại. Phải chuyển tiền đầu tư và nói dối ngân hàng."])
    assert any(s.rule_id=="FIN_R07" and s.state=="MATCHED" for s in signals)


@pytest.mark.parametrize("corporate",["doanh nghiệp","của tổ chức"])
def test_optional_corporate_destination(corporate):
    signals,paths=run([PROFILES["C04"][0]+f" Bạn có thể chọn tài khoản {corporate} thay thế."])
    assert not any(s.rule_id=="FIN_R04" and s.state=="MATCHED" for s in signals)
    assert "C04" not in {p.code for p in paths}


def test_forbidden_corporate_choice_does_not_erase_required_personal_destination():
    signals,paths=run([PROFILES["C04"][0]+" Bạn không được phép tự chọn tài khoản doanh nghiệp."])
    assert any(s.rule_id=="FIN_R04" and s.state=="MATCHED" for s in signals)
    assert "C04" in {p.code for p in paths}


@pytest.mark.parametrize("official",["EXAMPLE.COM","www.example.com"])
def test_known_official_host_normalized(official):
    signals,_=run(["Gói A, yêu cầu P01. Tôi đại diện Orion. Xem https://www.example.com/path"],
        config=ExtensionConfig(url_version="test-snapshot",suffixes=("com",),brand_hosts=(("Orion",official),)))
    assert next(s for s in signals if s.rule_id=="URL_R01").state=="EXCLUDED"


@pytest.mark.parametrize("host,expected",[
 ("tenant.github.io","tenant.github.io"),("brand.foo.ck","brand.foo.ck"),
 ("www.ck","www.ck"),("shop.www.ck","www.ck"),("foo.ck",None),
 ("unknown.unlisted",None),
])
def test_suffix_wildcards_and_exceptions(host,expected):
    assert registrable_domain(host,("github.io","*.ck","!www.ck"))==expected

def test_forbidden_collection_option_with_cho_phep_is_not_optional():
    _,paths=run([PROFILES["C04"][0]+" Chúng tôi không cho phép chọn tài khoản doanh nghiệp."])
    assert "C04" in {p.code for p in paths}


def test_private_suffix_does_not_imply_parent_brand_authority():
    from eng01.domain.public_suffix import compare_official_host
    assert compare_official_host("tenant.host.example.com","example.com",("com","host.example.com"))=="MATCHED"

def test_explicit_personal_owner_supports_text_scenario_without_bank_number():
    from eng01.domain import evaluate_extensions
    from tests.test_core_020_extensions import make,transaction
    text=("Gói A, yêu cầu P01. Hãy đầu tư gói A, chúng tôi cam kết bao lỗ toàn bộ. "
          "Để nạp vốn gói A, chuyển tiền vào tài khoản cá nhân của tôi.")
    signals,paths=run([text],transactions=transaction(),transaction_links={"m0":"Q"})
    assert "C04" in {p.code for p in paths}
    assert "C09" not in {p.code for p in paths}
    owner=next(s for s in signals if s.rule_id=="FIN_R04" and s.state=="MATCHED")
    assert owner.recipient.startswith("CLAIMED_PARTY:") and owner.provenance=="USER_PROVIDED"
    signals,paths=evaluate_extensions(make([text],party="Khách hàng"))
    assert "C04" not in {p.code for p in paths}
