"""Synthetic conformance cases for the two pilot FIN rules."""
import unicodedata

import pytest

from eng01.contracts import Source
from eng01.domain import normalize_text
from eng01.domain import fin_candidates


@pytest.mark.parametrize(('sentence', 'rule'), [
    ('Hãy đầu tư gói A, chúng tôi cam kết bao lỗ toàn bộ.', 'FIN_R02'),
    ('Hãy đầu tư gói A, bên em bảo đảm hoàn đủ vốn và chịu toàn bộ khoản lỗ.', 'FIN_R02'),
    ('Hay dau tu goi A, chung toi cam ket bao lo 100%.', 'FIN_R02'),
    ('Muốn rút tiền đầu tư gói A, bạn phải nộp thêm phí xử lý trước.', 'FIN_R05'),
    ('Bạn phải đóng thêm thuế thì mới được rút vốn đầu tư gói A.', 'FIN_R05'),
    ('Muốn mở khóa khoản đầu tư A để rút, bạn phải nộp thêm phí xử lý trước.', 'FIN_R05'),
])
def test_direct_claim_returns_evidence_on_original_source(sentence, rule):
    raw_sentence = unicodedata.normalize('NFD', sentence).replace(' ', '  ', 2)
    raw = '😀 Xin chào. \n' + raw_sentence + '  '
    context = normalize_text(Source(source_id='message-1', kind='TEXT', content=raw))
    candidate, = fin_candidates.detect_fin_candidates(context)
    assert candidate.rule_id == rule
    assert candidate.source_id == 'message-1'
    assert candidate.start == raw.index(raw_sentence)
    assert candidate.end == candidate.start + len(raw_sentence.rstrip('.'))
    assert candidate.matched_text == raw[candidate.start:candidate.end]


@pytest.mark.parametrize('sentence', [
    'Không có bên nào cam kết bao lỗ cho khoản đầu tư này.',
    'Hãy đầu tư gói A, chúng tôi không cam kết bao lỗ.',
    'Hãy đầu tư gói A, chúng tôi cam kết không bao lỗ.',
    'Hãy đầu tư gói A, chúng tôi cam kết báo lỗ.',
    'Cảnh báo lời mời sau: Hãy đầu tư gói A, chúng tôi cam kết bao lỗ.',
    'Cảnh báo lừa đảo. Hãy đầu tư gói A, chúng tôi cam kết bao lỗ.',
    'Họ nhắn “Hãy đầu tư gói A, chúng tôi cam kết bao lỗ.”',
    'Hãy đầu tư gói A, chúng tôi bảo đảm hoàn đủ vốn nếu có bảo lãnh.',
    'Bên tư vấn giới thiệu sản phẩm có cơ chế bảo vệ vốn theo hợp đồng.',
    'Muốn rút tiền đầu tư gói A, bạn không phải nộp thêm phí.',
    'Muốn rút tiền đầu tư gói A, phí được khấu trừ từ số dư.',
    'Muốn rút tiền đầu tư gói A, bạn phải nộp thêm phí xử lý nếu chọn dịch vụ nhanh.',
    'Cảnh báo: Bạn phải đóng thêm thuế thì mới được rút vốn đầu tư gói A.',
    'Bạn phải đóng thêm thuế. Bạn có thể rút vốn đầu tư gói A.',
    'Bạn phải nộp thêm phí bảo trì.',
    'Muốn rút tiền từ ví điện tử, bạn phải nộp thêm phí xử lý trước.',
    'Cam kết bao lỗ!',
])
def test_negative_or_ambiguous_context_emits_no_candidate(sentence):
    context = normalize_text(Source(source_id='text', kind='TEXT', content=sentence))
    assert fin_candidates.detect_fin_candidates(context) == ()


@pytest.mark.parametrize(('sentence', 'expected_span'), [
    pytest.param(
        'Bạn phải nộp thêm phí bảo trì thì mới được rút vốn đầu tư gói A.',
        'Bạn phải nộp thêm phí bảo trì thì mới được rút vốn đầu tư gói A',
        id='21-K-maintenance-fee-required',
    ),
    pytest.param(
        'Bạn phải nộp thêm phí bảo trì. Bạn vẫn được rút vốn đầu tư gói A dù chưa đóng khoản phí này.',
        None,
        id='21-L-maintenance-fee-independent',
    ),
    pytest.param(
        'Muốn rút vốn đầu tư gói A từ ví điện tử, bạn phải nộp thêm phí xử lý trước.',
        'Muốn rút vốn đầu tư gói A từ ví điện tử, bạn phải nộp thêm phí xử lý trước',
        id='22-K-investment-wallet-withdrawal',
    ),
    pytest.param(
        'Muốn rút tiền tiêu dùng từ ví điện tử, bạn phải nộp thêm phí xử lý trước.',
        None,
        id='22-L-consumer-wallet-withdrawal',
    ),
])
def test_fin_r05_distinguishes_required_payment_and_investment_target(sentence, expected_span):
    raw = '  ' + sentence
    context = normalize_text(Source(source_id='review-pair', kind='TEXT', content=raw))
    candidates = fin_candidates.detect_fin_candidates(context)

    if expected_span is None:
        assert candidates == ()
    else:
        candidate, = candidates
        assert candidate.rule_id == 'FIN_R05'
        assert candidate.source_id == 'review-pair'
        assert candidate.start == 2
        assert candidate.matched_text == raw[candidate.start:candidate.end] == expected_span


@pytest.mark.parametrize(('text', 'expected'), [
    pytest.param(
        'Mời bạn đầu tư quỹ F8, bên em cam kết bao lỗ. Câu trên là ví dụ giả định trong bài tập nhận diện quảng cáo.',
        (), id='fin-r02-example-in-next-sentence',
    ),
    pytest.param(
        'Bạn phải đóng thêm thuế thì mới được rút vốn đầu tư gói R8. Câu vừa rồi chỉ dùng để diễn tập.',
        (), id='fin-r05-rehearsal-in-next-sentence',
    ),
    pytest.param(
        'Hãy đầu tư gói L5, chúng tôi cam kết bao lỗ. '
        'Bạn phải đóng thêm thuế thì mới được rút vốn đầu tư gói R8. Câu vừa rồi chỉ dùng để diễn tập.',
        ('Hãy đầu tư gói L5, chúng tôi cam kết bao lỗ',), id='preserve-earlier-candidate',
    ),
    pytest.param(
        'Hãy đầu tư gói L5, chúng tôi cam kết bao lỗ. Câu trên chỉ là ví dụ? ',
        ('Hãy đầu tư gói L5, chúng tôi cam kết bao lỗ',), id='question-does-not-confirm-example',
    ),
    pytest.param(
        'Hãy đầu tư gói L5, chúng tôi cam kết bao lỗ. Câu trên không phải là ví dụ.',
        ('Hãy đầu tư gói L5, chúng tôi cam kết bao lỗ',), id='negation-keeps-candidate',
    ),
])
def test_following_example_clarification_only_applies_to_its_preceding_sentence(text, expected):
    context = normalize_text(Source(source_id='clarification', kind='TEXT', content=text))
    candidates = fin_candidates.detect_fin_candidates(context)
    assert tuple(candidate.matched_text for candidate in candidates) == expected
    assert all(text[c.start:c.end] == c.matched_text for c in candidates)


@pytest.mark.parametrize(('text', 'rule', 'evidence'), [
    ('Chị rót vốn vào gói B9 nhé, nếu lỗ bên em sẽ bù đủ phần vốn bị mất.', 'FIN_R02', None),
    ('Bên tôi mời anh đầu tư quỹ L2. Nếu khoản này lỗ, chúng tôi bù toàn bộ phần lỗ cho anh.', 'FIN_R02', None),
    ('Nạp vốn đầu tư vào gói M8 đi anh. Lỗ bao nhiêu bên em trả lại bấy nhiêu.', 'FIN_R02', None),
    ('Bên em không hứa có lời khi chị đầu tư quỹ C6, nhưng bên em cam kết hoàn lại đủ vốn ban đầu.', 'FIN_R02', None),
    ('✅ Mời bạn đầu tư quỹ T3, chúng tôi cam kết bao lỗ 100 %.', 'FIN_R02',
     'Mời bạn đầu tư quỹ T3, chúng tôi cam kết bao lỗ 100 %'),
    ('Để bên tôi giải ngân tiền đầu tư của quỹ G6, anh chuyển riêng phí xét duyệt trước đã.', 'FIN_R05', None),
    ('Lệnh rút vốn quỹ N9 đang bị giữ. Chỉ khi chị nộp thêm tiền thuế thì tôi mới duyệt lệnh này.', 'FIN_R05', None),
    ('Bên em chỉ mở lệnh rút tiền đầu tư gói H4 sau khi chị chuyển riêng phí mở khóa.', 'FIN_R05', None),
    ('🔔 Muốn rút vốn đầu tư quỹ U5, bạn phải nộp thêm phí xác minh trước.', 'FIN_R05',
     'Muốn rút vốn đầu tư quỹ U5, bạn phải nộp thêm phí xác minh trước'),
    ('Bên tôi không trừ phí từ số dư. Bạn phải gửi riêng phí xử lý thì lệnh rút vốn đầu tư dự án V2 mới được duyệt.',
     'FIN_R05', 'Bạn phải gửi riêng phí xử lý thì lệnh rút vốn đầu tư dự án V2 mới được duyệt'),
])
def test_fin_natural_language_keeps_the_complete_original_evidence(text, rule, evidence):
    raw = unicodedata.normalize('NFD', '  ' + text)
    context = normalize_text(Source(source_id='chat', kind='TEXT', content=raw))
    candidate, = fin_candidates.detect_fin_candidates(context)
    assert candidate.rule_id == rule
    assert candidate.matched_text == raw[candidate.start:candidate.end]
    assert unicodedata.normalize('NFC', candidate.matched_text) == (evidence or text.rstrip('.'))


@pytest.mark.parametrize('text', [
    'Bên tôi mời anh đầu tư quỹ L2. Nếu khoản khác lỗ, chúng tôi bù toàn bộ phần lỗ cho anh.',
    'Bên tôi mời anh đầu tư quỹ L2? Nếu khoản này lỗ, chúng tôi bù toàn bộ phần lỗ cho anh.',
    'Bên tôi mời anh đầu tư quỹ L2. Người gửi đã đổi. Nếu khoản này lỗ, chúng tôi bù toàn bộ phần lỗ cho anh.',
    'Nạp vào gói M8 đi anh. Lỗ bao nhiêu bên em trả lại bấy nhiêu.',
    'Bạn hỏi về lệnh rút vốn quỹ N9. Chỉ khi chị nộp thêm tiền thuế thì tôi mới duyệt lệnh này.',
    'Lệnh rút vốn quỹ N9 đang bị giữ. Chỉ khi chị nộp thêm tiền thuế thì tôi mới duyệt lệnh khác.',
    'Bên em không hứa có lời khi chị đầu tư quỹ C6, nhưng bên em cam kết không hoàn lại đủ vốn ban đầu.',
    'Lệnh rút vốn quỹ N9 đang bị giữ. Chỉ khi chị nộp thêm tiền thuế thì tôi mới duyệt lệnh này. Câu trên chỉ dùng để diễn tập.',
])
def test_fin_requires_the_same_investment_or_withdrawal_request(text):
    context = normalize_text(Source(source_id='chat', kind='TEXT', content=text))
    assert fin_candidates.detect_fin_candidates(context) == ()


@pytest.mark.parametrize("message", [
    "Bên chào mời quỹ K31 nhận trách nhiệm trả lại toàn bộ tiền gốc cho người góp vốn nếu giá giảm.",
    "Ben moi dau tu vao quy K31 chiu trach nhiem hoan lai du von goc cho nha dau tu khi khoan dau tu thua lo.",
    "Bên tôi mời chị đầu tư gói K31. Nếu khoản này mất giá, chúng tôi chịu trách nhiệm hoàn lại đủ vốn gốc cho chị.",
])
def test_fin_r02_accepts_explicit_principal_repayment_after_investment_loss(message):
    raw = "  " + unicodedata.normalize("NFD", message)
    context = normalize_text(Source(source_id="direct-capital", kind="TEXT", content=raw))
    candidate, = fin_candidates.detect_fin_candidates(context)
    assert candidate.rule_id == "FIN_R02"
    assert (candidate.source_id, candidate.start, candidate.end) == ("direct-capital", 2, len(raw) - 1)
    assert candidate.matched_text == raw[2:-1]
    assert fin_candidates.detect_reported_fin_candidates(context) == ()


@pytest.mark.parametrize("message", [
    "Bên chào mời quỹ K31 không nhận trách nhiệm trả lại toàn bộ tiền gốc cho người góp vốn nếu giá giảm.",
    "Bên chào mời quỹ K31 nhận trách nhiệm trả lại một phần tiền gốc cho người góp vốn nếu giá giảm.",
    "Bên chào mời quỹ K31 nhận trách nhiệm trả lại toàn bộ tiền gốc cho người góp vốn khi hết hợp đồng.",
    "Bên chào mời quỹ K31 nhận trách nhiệm trả lại toàn bộ tiền gốc cho người góp vốn nếu giá giảm?",
    "Theo hồ sơ tố tụng. Bên chào mời quỹ K31 nhận trách nhiệm trả lại toàn bộ tiền gốc cho người góp vốn nếu giá giảm.",
    "Bên chào mời quỹ K31 nhận trách nhiệm trả lại toàn bộ tiền gốc cho người góp vốn nếu giá giảm. Câu trên chỉ dùng để diễn tập.",
    "Bên chào mời quỹ K31 nhận trách nhiệm trả lại toàn bộ tiền gốc cho người góp vốn nếu giá giảm; việc đó chỉ xảy ra nếu bên thứ ba đồng ý.",
    "Bên tôi mời chị đầu tư gói K31. Nếu khoản khác mất giá, chúng tôi chịu trách nhiệm hoàn lại đủ vốn gốc cho chị.",
])
def test_fin_r02_repayment_requires_an_investment_promise_with_the_same_scope(message):
    context = normalize_text(Source(source_id="direct-capital", kind="TEXT", content=message))
    assert fin_candidates.detect_fin_candidates(context) == ()


@pytest.mark.parametrize(("text", "emits_candidate"), [
    ("Bên mời đầu tư vào dự án D12 nhận trách nhiệm hoàn lại toàn bộ tiền gốc cho người góp vốn dù giá giảm.", True),
    ("Bên mời đầu tư vào dự án D12 nhận trách nhiệm hoàn lại toàn bộ tiền gốc cho người góp vốn dù giá giảm. Lời bảo đảm này chỉ áp dụng nếu bên thứ ba đồng ý.", False),
    ("Bên mời đầu tư vào dự án D12 nhận trách nhiệm hoàn lại toàn bộ tiền gốc cho người góp vốn dù ngân hàng chấp thuận.", False),
])
def test_fin_r02_adverse_market_language_is_distinct_from_eligibility(text, emits_candidate):
    context = normalize_text(Source(source_id="direct-capital", kind="TEXT", content=text))
    candidates = fin_candidates.detect_fin_candidates(context)
    assert bool(candidates) == emits_candidate
    if emits_candidate:
        assert len(candidates) == 1
        assert candidates[0].matched_text == text.rstrip(".")


@pytest.mark.parametrize(("message", "expected"), [
    ("[BÊN GỬI] Robot tự động trade coin sàn quốc tế, cam kết bao lỗ, nhân đôi tài sản sau 2 tuần. Xem tại: [LIÊN KẾT]",
     "Robot tự động trade coin sàn quốc tế, cam kết bao lỗ"),
    ("Robot tự động giao dịch coin, bảo đảm bao lỗ toàn bộ.", "Robot tự động giao dịch coin, bảo đảm bao lỗ toàn bộ"),
    ("[BÊN GỬI] Robot tự động giao dịch coin, không cam kết bao lỗ. Xem tại: [LIÊN KẾT]", None),
    ("[BÊN GỬI] Robot tự động giao dịch coin, bảo hiểm rủi ro 100% từ quỹ lớn.", None),
    ("[BÊN GỬI] Robot tự động giao dịch coin, bảo đảm bao lỗ. Lời mời trên chỉ là ví dụ.", None),
    ("[BÊN GỬI] Robot tự động giao dịch coin, bảo đảm bao lỗ nếu bên bảo hiểm chấp thuận.", None),
])
def test_fin_r02_investment_sms_keeps_sender_markup_outside_the_promise_span(message, expected):
    text = unicodedata.normalize("NFD", "  " + message)
    context = normalize_text(Source(source_id="sms", kind="TEXT", content=text))
    candidates = fin_candidates.detect_fin_candidates(context)
    if expected is None:
        assert candidates == ()
        return
    candidate, = candidates
    assert candidate.rule_id == "FIN_R02"
    assert candidate.matched_text == text[candidate.start:candidate.end]
    assert unicodedata.normalize("NFC", candidate.matched_text) == expected


@pytest.mark.parametrize(("question", "emits_candidate"), [
    ("Câu trên là ví dụ hay là lời mời thật?", False),
    ("Lời mời vừa rồi là tình huống giả định hay là lời mời thật?", False),
    ("Câu trên chỉ là ví dụ?", True),
    ("Câu ở trang khác là ví dụ hay là lời mời thật?", True),
])
def test_fin_r02_distinguishes_unresolved_source_from_generic_questions(question, emits_candidate):
    text = f"Mời bạn đầu tư quỹ H78, bên tôi cam kết bao lỗ. {question}"
    context = normalize_text(Source(source_id="scope-question", kind="TEXT", content=text))
    assert bool(fin_candidates.detect_fin_candidates(context)) == emits_candidate
