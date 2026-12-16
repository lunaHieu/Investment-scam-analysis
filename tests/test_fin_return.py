import unicodedata
from decimal import Decimal

import pytest

from eng01.contracts import Source
from eng01.domain import fin_return, normalize_text


def observe(text):
    return fin_return.detect_fin_return(normalize_text(Source(source_id='case', kind='TEXT', content=text)))


def test_calculation_period_and_payment_schedule_are_independent():
    text = '  Đầu tư gói A, chúng tôi cam kết lãi 12%/năm, trả mỗi tháng. '
    result = observe(text)
    assert result.status == 'PRESENT'
    assert result.rate_lower == result.rate_upper == Decimal('12')
    assert (result.period.kind, result.period.count, result.period.unit) == ('PER_PERIOD', 1, 'YEAR')
    assert (result.payout.count, result.payout.unit) == (1, 'MONTH')
    assert result.source_id == 'case'
    assert result.matched_text == text[result.start:result.end] == text.strip().rstrip('.')


@pytest.mark.parametrize('text', [
    'Đầu tư gói A, chúng tôi cam kết lãi 12%.',
    'Đầu tư gói A, chúng tôi cam kết lãi 12%. Rút vốn sau 90 ngày.',
    'Đầu tư gói A, chúng tôi cam kết lãi 12%, trả mỗi tháng.',
])
def test_maturity_or_payout_does_not_fill_missing_calculation_period(text):
    result = observe(text)
    assert result.status == 'UNKNOWN'
    assert result.period is None
    assert result.rate_lower == Decimal('12')
    assert result.matched_text.startswith('Đầu tư gói A')


def test_range_and_total_term_preserve_original_decimal_and_unicode_span():
    raw = unicodedata.normalize('NFD', '   Mời bạn đầu tư quỹ B2, bên em bảo đảm lợi nhuận 1,5% đến 2.25% trong 30 ngày.  ')
    result = observe(raw)
    assert result.status == 'PRESENT'
    assert (result.rate_lower, result.rate_upper) == (Decimal('1.5'), Decimal('2.25'))
    assert (result.period.kind, result.period.count, result.period.unit) == ('TOTAL_OVER_TERM', 30, 'DAY')
    assert result.start == 3
    assert result.matched_text == raw[3:result.end] == raw.strip().rstrip('.')


def test_promoter_first_offer_with_its_own_target_and_quarterly_schedule():
    result = observe('Chúng tôi bảo đảm lợi nhuận 10,6% theo năm cho quỹ G4, trả lãi hằng quý.')
    assert result.status == 'PRESENT'
    assert result.rate_lower == result.rate_upper == Decimal('10.6')
    assert (result.period.kind, result.period.unit) == ('PER_PERIOD', 'YEAR')
    assert (result.payout.count, result.payout.unit) == (1, 'QUARTER')


def test_rate_per_quarter_is_not_reinterpreted_as_a_yearly_rate():
    result = observe('Mời bạn đầu tư gói L8, bên em cam kết lãi 2,8% hàng quý.')
    assert result.rate_lower == Decimal('2.8')
    assert result.period.count == 1 and result.period.unit == 'QUARTER'


@pytest.mark.parametrize('text', [
    'Đầu tư gói A, chúng tôi cam kết lãi 12%. Gói B có mức 2% mỗi tháng.',
    'Đầu tư gói A, chúng tôi cam kết lãi 12%. Gói B có kỳ tính mỗi tháng.',
    'Đầu tư gói A, chúng tôi không cam kết lãi 12%/năm.',
    'Đầu tư gói A, chúng tôi dự kiến lãi 12%/năm.',
    'Đầu tư gói A, chúng tôi cam kết giảm giá mua 12% mỗi tháng.',
    'Ví dụ: Đầu tư gói A, chúng tôi cam kết lãi 12%/năm.',
    'Đầu tư gói A, chúng tôi cam kết lãi 12%/năm. Câu trên chỉ là ví dụ.',
    'Đầu tư gói A, chúng tôi cam kết lãi 12%/năm?',
    'Đầu tư gói A, chúng tôi cam kết lãi 14%–12% mỗi năm.',
    'Bên tôi cam kết lãi 8% mỗi năm cho gói vay.',
    'Chúng tôi cam kết lợi nhuận 10% cho gói S5. Quỹ F7 tính theo quý.',
])
def test_does_not_join_other_products_or_promote_uncertain_framing(text):
    assert observe(text) is None
