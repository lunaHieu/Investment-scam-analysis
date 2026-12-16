import pytest

from eng01.contracts import Source
from eng01.domain import fin_candidates, normalize_text


@pytest.mark.parametrize(('text', 'rule'), [
    ('Theo biên bản, bên huy động cam kết hoàn toàn bộ tiền gốc cho nhà đầu tư dù kết quả đầu tư thế nào.', 'FIN_R02'),
    ('Khi người tham gia muốn rút vốn đầu tư, bên vận hành yêu cầu nộp thêm thuế để đạt điều kiện rút.', 'FIN_R05'),
    ('Khi người tham gia muốn rút lợi nhuận đầu tư hiển thị trên ứng dụng, '
     'bên vận hành yêu cầu nạp thêm thuế và các khoản phí để đạt điều kiện rút.', 'FIN_R05'),
    ('Một người đặt lệnh rút tiền từ tài khoản trên nền tảng đầu tư hàng hóa. '
     'Hệ thống báo đã khóa tài khoản và yêu cầu người đó nộp thêm phí xử lý để mở khóa.', 'FIN_R05'),
])
def test_reported_claim_keeps_original_span_and_does_not_enter_direct_path(text, rule):
    source = Source(source_id='public-document', kind='TEXT', content='  ' + text)
    context = normalize_text(source)
    result, = fin_candidates.detect_reported_fin_candidates(context)
    assert result.rule_id == rule
    assert result.source_id == source.source_id
    assert result.matched_text == source.content[result.start:result.end]
    assert fin_candidates.detect_fin_candidates(context) == ()


@pytest.mark.parametrize('text', [
    'Theo bản công bố, quỹ ưu tiên bảo toàn vốn bằng cách chọn tài sản thu nhập cố định.',
    'Theo biên bản, bên huy động không cam kết hoàn toàn bộ tiền gốc cho nhà đầu tư dù kết quả đầu tư thế nào.',
    'Trong lời mời góp vốn, bên chào mời nói sản phẩm có bảo hiểm đầu tư.',
    'Bên vận hành yêu cầu đóng thêm thuế và một khoản đầu tư đang bị chặn rút.',
    'Khi người tham gia muốn rút tiền tiêu dùng, bên vận hành yêu cầu nộp thêm thuế để đạt điều kiện rút.',
    'Khi người tham gia muốn rút vốn đầu tư, thuế được khấu trừ từ số dư.',
    'Một người đặt lệnh rút tiền từ tài khoản trên nền tảng đầu tư hàng hóa. '
    'Hệ thống báo đã khóa tài khoản khác và yêu cầu người đó nộp thêm phí xử lý để mở khóa.',
    'Ví dụ: Khi người tham gia muốn rút vốn đầu tư, bên vận hành yêu cầu nộp thêm thuế để đạt điều kiện rút.',
])
def test_reported_claim_requires_evidence_of_the_specific_observation(text):
    context = normalize_text(Source(source_id='public-document', kind='TEXT', content=text))
    assert fin_candidates.detect_reported_fin_candidates(context) == ()


@pytest.mark.parametrize("text", [
    "Theo thỏa thuận góp vốn, bên huy động bảo lãnh toàn bộ phần gốc bằng tài sản riêng dù khoản đầu tư đi xuống.",
    "Trong thỏa thuận góp vốn được hồ sơ dẫn lại, bên mời dùng tài sản của mình để bảo lãnh toàn bộ tiền gốc kể cả khi khoản đầu tư thua lỗ.",
])
def test_reported_full_principal_backstop_keeps_contract_evidence(text):
    raw = "  " + text
    context = normalize_text(Source(source_id="reported-capital", kind="TEXT", content=raw))
    candidate, = fin_candidates.detect_reported_fin_candidates(context)
    assert candidate.rule_id == "FIN_R02"
    assert (candidate.source_id, candidate.start, candidate.end) == ("reported-capital", 2, len(raw) - 1)
    assert candidate.matched_text == raw[2:-1]
    assert fin_candidates.detect_fin_candidates(context) == ()


@pytest.mark.parametrize("text", [
    "Theo thỏa thuận góp vốn, bên huy động không bảo lãnh toàn bộ phần gốc bằng tài sản riêng dù khoản đầu tư đi xuống.",
    "Theo thỏa thuận góp vốn, bên huy động bảo lãnh một phần tiền gốc bằng tài sản riêng dù khoản đầu tư đi xuống.",
    "Theo thỏa thuận góp vốn, bên huy động bảo lãnh toàn bộ phần gốc bằng tài sản riêng nếu ngân hàng chấp thuận.",
    "Ví dụ: Theo thỏa thuận góp vốn, bên huy động bảo lãnh toàn bộ phần gốc bằng tài sản riêng dù khoản đầu tư đi xuống.",
    "Theo thỏa thuận góp vốn, bên huy động dùng tài sản của mình để bảo lãnh toàn bộ khoản vay kể cả khi khoản đầu tư thua lỗ.",
])
def test_reported_backstop_requires_an_affirmative_protection_of_investment_principal(text):
    context = normalize_text(Source(source_id="reported-capital", kind="TEXT", content=text))
    assert fin_candidates.detect_reported_fin_candidates(context) == ()


@pytest.mark.parametrize(("asset", "event", "emits_candidate"), [
    ("chính tài sản của mình", "ngay cả khi khoản đầu tư thua lỗ", True),
    ("tài sản của mình", "chỉ khi khoản đầu tư có lãi", False),
    ("tài sản của người góp vốn", "ngay cả khi khoản đầu tư thua lỗ", False),
])
def test_reported_fin_r02_backer_assets_and_adverse_market_scope(asset, event, emits_candidate):
    text = f"Theo thỏa thuận góp vốn, bên huy động bảo lãnh toàn bộ phần gốc bằng {asset} {event}."
    context = normalize_text(Source(source_id="reported-capital", kind="TEXT", content=text))
    candidates = fin_candidates.detect_reported_fin_candidates(context)
    assert bool(candidates) == emits_candidate
    if emits_candidate:
        assert len(candidates) == 1
        assert candidates[0].matched_text == text.rstrip(".")
