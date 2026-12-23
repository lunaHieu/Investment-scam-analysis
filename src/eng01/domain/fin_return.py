"""Conservative FIN_R01 observation extraction for a direct investment offer."""

import re
from dataclasses import dataclass, replace
from decimal import Decimal
from typing import Literal

from eng01.contracts import NormalizedTextContext

from .normalization import original_span


@dataclass(frozen=True)
class ReturnPeriod:
    kind: Literal['PER_PERIOD', 'TOTAL_OVER_TERM']
    count: int
    unit: Literal['DAY', 'WEEK', 'MONTH', 'QUARTER', 'YEAR']


@dataclass(frozen=True)
class FinReturnObservation:
    status: Literal['PRESENT', 'UNKNOWN']
    rate_lower: Decimal | None
    rate_upper: Decimal | None
    period: ReturnPeriod | None
    payout: ReturnPeriod | None
    source_id: str
    start: int
    end: int
    matched_text: str
    rule_id: Literal['FIN_R01'] = 'FIN_R01'
    missing_fields: tuple[str, ...] = ()
    payout_day_of_month: int | None = None


_NUMBER = r'[0-9]{1,6}(?:[,.][0-9]{1,6})?'
_UNIT = r'ngày|tuần|tháng|quý|năm'
_UNIT_NAMES = {'ngày': 'DAY', 'tuần': 'WEEK', 'tháng': 'MONTH', 'quý': 'QUARTER', 'năm': 'YEAR'}
_OFFER_ID = r'(?!vay\b)[a-z0-9][a-z0-9_-]{0,29}'
_TARGET = rf'(?:gói|quỹ|dự án|khoản(?: đầu tư| hợp tác)?) {_OFFER_ID}'
_GUARANTEE = r'(?:cam kết|bảo đảm|đảm bảo)'
_SPEAKER = r'(?:chúng tôi|bên em|bên tôi)'
_COMMITMENT = rf'{_GUARANTEE} (?:lãi|lợi nhuận) '
_PROMISE = rf'{_SPEAKER} {_COMMITMENT}'
_COUNT = r'[1-9][0-9]{0,3}'
_NUMBER_WORDS = {
    name: number for number, name in enumerate(
        ("một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín", "mười",
         "mười một", "mười hai"), 1
    )
}
_NUMBER_WORD = "|".join(_NUMBER_WORDS)
_NAMED_TARGET = rf'(?P<target>{_TARGET})'
_TRADING_OFFER = "kèo giao dịch"
_PERIOD = rf'(?P<kind>/ ?|mỗi |hàng |hằng |theo |trong )(?:(?P<count>{_COUNT}) )?(?P<unit>{_UNIT})'
_RATE_VALUE = rf'(?P<rate>{_NUMBER})(?: ?%? ?(?:đến |[–-] ?)(?P<upper>{_NUMBER}))? ?%'
_RATE = rf'(?P<rate_evidence>{_RATE_VALUE})(?: ?(?P<period_evidence>{_PERIOD}))?'
_PAYOUT_PERIOD = rf'(?:(?P<payout_count>{_COUNT}) )?(?P<payout_unit>{_UNIT})'
_PAYOUT = (rf'(?:, (?P<payout_evidence>(?:chi )?trả (?:lãi )?(?:mỗi|hàng|hằng|theo) '
           rf'{_PAYOUT_PERIOD}))?')
_MATURITY = rf'(?:[.;] rút vốn sau [1-9][0-9]{{0,3}} (?:{_UNIT}))?[.!]?'
_CLAIMS = tuple(
    re.compile(rf'(?P<evidence>{claim}{_PAYOUT}){_MATURITY}', re.IGNORECASE)
    for claim in (
        rf'(?:hãy |mời bạn )?đầu tư(?: vào)? {_NAMED_TARGET}, {_PROMISE}{_RATE}',
        rf'{_PROMISE}{_RATE} cho {_NAMED_TARGET}',
        rf'bên mời {_COMMITMENT}{_RATE} cho {_NAMED_TARGET}',
        rf'với {_NAMED_TARGET}, (?P<condition>nếu giữ vốn đủ {_COUNT} (?:{_UNIT})) thì '
        rf'(?:bên mời {_COMMITMENT}|{_PROMISE}){_RATE}',
        rf'(?P<target>{_TRADING_OFFER} {_OFFER_ID}) bên mình (?:bảo đảm|đảm bảo|cam kết) '
        rf'(?P<rate_evidence>{_RATE_VALUE}) (?:lợi nhuận|lãi)(?: (?P<period_evidence>{_PERIOD}))?',
    )
)
_COOPERATION_CLAIM = re.compile(
    rf'(?P<evidence>bên chào mời ghi mức cố định (?P<rate_evidence>{_RATE_VALUE})'
    rf' cho (?P<period_evidence>{_PERIOD}) góp vốn vào (?P<cooperation_id>{_OFFER_ID}))\.?',
    re.IGNORECASE,
)
_COOPERATION_HEADING = re.compile(
    rf'dòng tiền hợp tác (?P<cooperation_id>{_OFFER_ID})\.', re.IGNORECASE,
)


_TERMS_TARGET = rf"(?P<target>suất {_OFFER_ID}|{_TARGET})"
_TERMS_TOTAL_CLAIM = re.compile(
    rf"(?P<evidence>bản điều khoản của {_TERMS_TARGET} ghi bên vận hành "
    rf"(?:cam kết|bảo đảm|đảm bảo) tổng (?:lợi nhuận|lãi) (?P<rate_evidence>{_RATE_VALUE})"
    rf"(?: (?P<period_evidence>(?=trong ){_PERIOD}(?: đầu)?))?)\.?",
    re.IGNORECASE,
)


_DESCRIPTION_WORD = (
    r"(?!(?:không|chưa|đã|dự kiến|ước tính|mục tiêu|từng|cam kết|bảo đảm|đảm bảo|"
    r"cảnh báo|khuyến cáo|ví dụ|minh họa|trích dẫn|dự báo|cho biết|vay|gói|quỹ|"
    r"báo cáo|lịch sử|quá khứ|(?:kỳ|tháng|quý|năm) (?:trước|qua)|"
    r"hoa hồng|chiết khấu|hoàn tiền|tỷ lệ thắng|lãi|lợi nhuận|hợp đồng|dự án|căn hộ|nhưng|hoặc|và)\b)"
    r"(?:[^\W\d_]+|[0-9]{1,2}\.[0-9]{1,2})"
)
_DESCRIPTION_PRODUCT = (
    r"(?:dự án (?:khởi nghiệp|đầu tư|góp vốn)|quỹ đầu tư|"
    r"hợp đồng (?:hợp tác|góp vốn|ủy thác)|(?:suất (?:ngoại giao )?)?căn hộ nghỉ dưỡng)"
)
_DESCRIPTION_TARGET = rf"{_DESCRIPTION_PRODUCT}(?: {_DESCRIPTION_WORD}){{0,8}}?"
_DESCRIPTION_PROMISE = (
    r"(?:(?:cam kết|bảo đảm|đảm bảo) (?:lãi|lợi nhuận)(?: cố định)?|(?:lãi|lợi nhuận) cố định)"
)
_DESCRIPTION_TAIL = (
    r"(?: (?:khg|không) cần làm việc, chỉ cần đầu tư gói ban đầu"
    r"|, an toàn tuyệt đối, rút gốc bất kỳ lúc nào"
    r"| dành cho nhà đầu tư cá nhân)?"
)
_DESCRIPTION_CTA = (
    r"(?:\. (?:xem (?:slide dự án|bảng tính lãi)|ký hợp đồng điện tử tại"
    r"|tải file bảng tính dòng tiền và hợp đồng mẫu tại): \[(?:LIÊN KẾT|LINK|URL)\])?"
)
_DESCRIPTIVE_CLAIM = re.compile(
    r"(?:\[(?:BÊN GỬI|QC|TB)\] )?(?:thông báo:? )?"
    r"(?:quỹ đầu tư (?:chính thức )?mở cổng ký kết |mở bán |mời tham gia )?"
    rf"(?P<evidence>(?P<target>{_DESCRIPTION_TARGET})(?:,)? {_DESCRIPTION_PROMISE} {_RATE})"
    rf"{_DESCRIPTION_TAIL}{_DESCRIPTION_CTA}\.?",
    re.IGNORECASE,
)


_CONTRIBUTION_CLAIM = re.compile(
    rf"(?P<evidence>tham gia (?P<target>(?=hợp đồng góp vốn ){_DESCRIPTION_TARGET}), "
    rf"{_PROMISE}(?P<rate_evidence>{_RATE_VALUE})"
    rf"(?: tính trên (?P<period_evidence>(?=mỗi năm góp vốn){_PERIOD} góp vốn))?)\.?",
    re.IGNORECASE,
)


_PROJECT_CONTRIBUTION_CLAIM = re.compile(
    rf"(?P<evidence>góp vào (?P<target>dự án (?:{_OFFER_ID}|{_DESCRIPTION_WORD}(?: {_DESCRIPTION_WORD}){{0,7}})), "
    rf"{_PROMISE}{_RATE})\.?",
    re.IGNORECASE,
)


_NAMED_PACKAGE = rf"(?P<target>gói (?:{_OFFER_ID}|{_DESCRIPTION_WORD}(?: {_DESCRIPTION_WORD}){{0,7}}))"
_PACKAGE_CONTRIBUTION_CLAIM = re.compile(
    rf"(?P<evidence>mời bạn góp vào {_NAMED_PACKAGE}, {_SPEAKER} {_GUARANTEE} sinh lời {_RATE})\.?",
    re.IGNORECASE,
)


_TRAILING_HOLDING_CLAIM = re.compile(
    rf"(?P<evidence>tôi mời bạn đầu tư vào {_NAMED_PACKAGE} và {_COMMITMENT}"
    rf"(?P<rate_evidence>{_RATE_VALUE}) cho (?P<period_evidence>{_PERIOD}), "
    rf"(?P<condition>với điều kiện bạn giữ số vốn đã góp trọn (?:{_COUNT}|{_NUMBER_WORD}) (?:{_UNIT})))\.?",
    re.IGNORECASE,
)


def _claim_match(text: str) -> re.Match[str] | None:
    for pattern in (
        *_CLAIMS, _COOPERATION_CLAIM, _TERMS_TOTAL_CLAIM, _DESCRIPTIVE_CLAIM,
        _CONTRIBUTION_CLAIM, _PROJECT_CONTRIBUTION_CLAIM, _PACKAGE_CONTRIBUTION_CLAIM,
        _TRAILING_HOLDING_CLAIM,
    ):
        match = pattern.fullmatch(text)
        if match is not None:
            return match
    return None


def _claim_target(match: re.Match[str]) -> str:
    if match.re is _COOPERATION_CLAIM:
        return f"khoản hợp tác {match['cooperation_id'].casefold()}"
    return match["target"].casefold()


def _calculation_period(match: re.Match[str]) -> ReturnPeriod | None:
    groups = match.groupdict()
    if ordinal := groups.get("ordinal_month"):
        return ReturnPeriod("TOTAL_OVER_TERM", _NUMBER_WORDS[ordinal.casefold()], "MONTH")
    if not (unit := groups.get("unit")):
        return None
    count = groups.get("count")
    total = match["kind"].lower() == "trong "
    if total and count is None:
        return None
    return ReturnPeriod(
        "TOTAL_OVER_TERM" if total else "PER_PERIOD",
        int(count or "1"), _UNIT_NAMES[unit.lower()],
    )


def detect_fin_return(context: NormalizedTextContext) -> FinReturnObservation | None:
    """Extract a rate claim and its source span without judging the rate level."""
    match = _claim_match(context.normalized_text)
    if match is not None:
        return _observation(context, match, 0)
    partial = _partial_return_context(context)
    return partial.observation if partial is not None else None


def _rate_bounds(match: re.Match[str]) -> tuple[Decimal, Decimal | None]:
    lower = Decimal(match["rate"].replace(",", "."))
    groups = match.groupdict()
    if groups.get("rate_floor"):
        return lower, None
    upper = groups.get("upper")
    return lower, Decimal(upper.replace(",", ".")) if upper else lower


def _observation(
    context: NormalizedTextContext, match: re.Match[str], start: int,
) -> FinReturnObservation | None:
    rate, upper = _rate_bounds(match)
    if upper is not None and upper < rate:
        return None

    period = _calculation_period(match)
    if match['unit'] and period is None:
        return None

    payout = _payout_period(match) if match.groupdict().get('payout_unit') else None

    left, right = match.span('evidence')
    span = original_span(context, start + left, start + right)
    return FinReturnObservation(
        status='PRESENT' if period is not None else 'UNKNOWN',
        rate_lower=rate, rate_upper=upper, period=period, payout=payout,
        source_id=context.source.source_id, start=span.start, end=span.end,
        matched_text=context.source.content[span.start:span.end],
        missing_fields=("period",) if period is None else (),
    )


def _payout_period(match: re.Match[str]) -> ReturnPeriod:
    return ReturnPeriod("PER_PERIOD", int(match["payout_count"] or "1"),
                        _UNIT_NAMES[match["payout_unit"].lower()])


@dataclass(frozen=True)
class InvestmentMaturity:
    count: int
    unit: str


@dataclass(frozen=True)
class FinReturnFieldEvidence:
    field: str
    source_id: str
    start: int
    end: int
    matched_text: str


@dataclass(frozen=True)
class FinReturnContext:
    target: str
    observation: FinReturnObservation
    period: ReturnPeriod | None
    maturity: InvestmentMaturity | None
    product_type: str | None
    basis: str | None
    conflicting_fields: tuple[str, ...]
    evidence: tuple[FinReturnFieldEvidence, ...]

    @property
    def missing_fields(self) -> tuple[str, ...]:
        missing = tuple(field for field in self.observation.missing_fields if field != "period")
        return (*missing, "period") if self.period is None else missing

    @property
    def status(self) -> Literal["PRESENT", "UNKNOWN"]:
        return "UNKNOWN" if self.missing_fields else "PRESENT"


@dataclass(frozen=True)
class _FactValue:
    target: str | None
    field: str
    value: str | int | ReturnPeriod | InvestmentMaturity
    evidence_group: str = "fact"


_PRODUCTS = {
    "tiền gửi tiết kiệm tại quầy": "BANK_COUNTER_SAVINGS",
    "tiền gửi tiết kiệm trực tuyến": "BANK_ONLINE_SAVINGS",
    "trái phiếu chính phủ": "GOVERNMENT_BOND",
    "quỹ trái phiếu": "BOND_FUND",
    "quỹ cân bằng": "BALANCED_FUND",
    "quỹ cổ phiếu vốn hóa lớn": "LARGE_CAP_EQUITY_FUND",
}
_BASES = {
    "lãi đơn": "SIMPLE_INTEREST",
    "lãi kép": "COMPOUND_INTEREST",
    "số ngày thực tế trên 365 ngày": "ACTUAL_365",
    "lợi nhuận sau phí và thuế": "AFTER_FEES_AND_TAX",
}
_THIS_FUND = "quỹ này"
_FUND_TYPES = {value for name, value in _PRODUCTS.items() if name.startswith("quỹ ")}
_FACT_TARGET = rf"(?P<target>{_TARGET}|{_THIS_FUND})"
_EXPLICIT_FACTS = {
    field: re.compile(rf"(?P<fact>{_FACT_TARGET} {body})\.?", re.IGNORECASE)
    for field, body in {
        "period": (
            rf"tính (?:mức )?(?:lãi|lợi nhuận)(?: đã nêu)? (?P<value>{_PERIOD})"
        ),
        "maturity": rf"(?:có )?kỳ hạn (?P<value>(?P<count>{_COUNT}) (?P<unit>{_UNIT}))",
        "basis": (
            rf"(?:áp dụng|sử dụng|tính lãi theo|tính theo) (?P<value>{'|'.join(_BASES)})"
        ),
    }.items()
}
_PRODUCT_FACT = re.compile(
    rf"(?P<fact>(?P<product_fact>{_FACT_TARGET} "
    rf"(?:(?:là|thuộc loại) (?P<product>{'|'.join(_PRODUCTS)})"
    rf"|mở ở quầy giao dịch theo hình thức gửi tiết kiệm))"
    rf"(?:(?:, | và )(?P<term_fact>(?:(?P<term_target>{_TARGET}) )?"
    rf"(?:có )?kỳ hạn (?P<term_count>{_COUNT}) (?P<term_unit>{_UNIT})))?)\.?",
    re.IGNORECASE,
)
_SEPARATE_PAYOUT = re.compile(
    r"(?P<fact>(?:tiền(?: lãi)? được trả (?:vào )?(?:cuối )?|khoản lãi được chuyển cho bạn )"
    r"(?:mỗi|từng|hàng|hằng) "
    rf"{_PAYOUT_PERIOD}(?: cho {_NAMED_TARGET})?)(?: theo lịch)?\.?",
    re.IGNORECASE,
)
_DATED_MONTHLY_PAYOUT = re.compile(
    rf"(?P<fact>(?P<day_evidence>ngày (?P<day>0?[1-9]|[12][0-9]|3[01])) (?:mỗi|hàng|hằng) tháng "
    rf"(?:chúng tôi|bên em|bên tôi) chuyển tiền lãi(?: cho {_NAMED_TARGET})?)\.?",
    re.IGNORECASE,
)
_HOLDING_TERM = re.compile(
    rf"(?P<fact>thời hạn giữ vốn(?: của {_TERMS_TARGET})? ghi riêng là "
    rf"(?P<count>{_COUNT}) (?P<unit>{_UNIT}))\.?",
    re.IGNORECASE,
)
_TRIAL_TERM = re.compile(
    rf"(?P<fact>(?P<code>{_OFFER_ID}) là gói thử riêng, "
    rf"thời hạn (?P<count>{_COUNT}) (?P<unit>{_UNIT}))\.?",
    re.IGNORECASE,
)
_RESTATED_ANNUAL = re.compile(
    rf"(?P<fact>khoản {_RATE_VALUE} của {_NAMED_TARGET} được tính trên từng năm gửi)\.?",
    re.IGNORECASE,
)
_RESTATED_MONTHLY = re.compile(
    rf"(?P<fact>mức {_RATE_VALUE} của {_NAMED_PACKAGE} được tính cho từng tháng)\.?",
    re.IGNORECASE,
)
_RATE_RESTATEMENTS = {
    _RESTATED_ANNUAL: ReturnPeriod("PER_PERIOD", 1, "YEAR"),
    _RESTATED_MONTHLY: ReturnPeriod("PER_PERIOD", 1, "MONTH"),
}
_HOUR = r"(?:[01]?[0-9]|2[0-3]) giờ"
_CLOCK = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
_COUNTER_HOURS = re.compile(
    rf"(?:(?:(?:tháng này|hôm nay) )?quầy (?:làm việc|giao dịch)"
    rf"(?: từ {_HOUR})? (?:tới|đến) {_HOUR}"
    rf"|giờ hỗ trợ từ {_CLOCK} (?:tới|đến) {_CLOCK})\.?",
    re.IGNORECASE,
)
_SENTENCES = re.compile(r"\S.*?(?:[.!?;](?= |$)|$)")
_PARTIAL_PRODUCT = (
    rf"(?:{_DESCRIPTION_PRODUCT}|dự án|gói đầu tư|đầu tư vào|nhóm đầu tư"
    r"|chương trình (?:góp vốn(?: đầu tư(?: dự án)?)?|đầu tư)"
    r"|gói thầu góp vốn|ủy thác đầu tư|robot tự động trade coin)"
)
_PARTIAL_TARGET = rf"{_PARTIAL_PRODUCT}(?: {_DESCRIPTION_WORD}(?:/[^\W\d_]+)?){{0,18}}?"
_PARTIAL_CUE = (
    rf"(?:(?:sinh lời|lãi) {_RATE}"
    r"|(?P<stated_commitment>cam kết (?:"
    r"(?:lợi nhuận|lãi) (?:cao|cố định|ổn định)"
    r"|trả lãi(?: gốc)?"
    rf"(?: (?:mỗi|hàng|hằng) (?P<partial_payout_unit>{_UNIT}))?"
    r"|x[1-9][0-9]{0,2} tài sản sau khi IPO))"
    rf"|cam kết bao lỗ, nhân đôi tài sản sau {_COUNT} (?:{_UNIT})"
    rf"|nhận (?:cổ tức|lợi tức)(?: (?:trọn đời|dài hạn))?|sinh lời(?: mỗi (?:{_UNIT}))?)"
)
_PARTIAL_CTA = (
    r"(?:\. (?:tham gia(?: nhóm kéo [^\W\d_]+ của chuyên gia)?"
    r"|đăng ký (?:sở hữu cổ phần|ký kết (?:trực tuyến|thỏa thuận góp vốn bảo mật))"
    r"|ký (?:hợp đồng (?:điện tử|thông minh)(?: nhận ngay (?:[0-9]+ chỉ vàng tri ân hnay|nghé con may mắn))?"
    r"|kết biên bản bàn giao vốn))(?: tại)? *: \[(?:LIÊN KẾT|LINK|URL)\]"
    r"|\. add (?:whatsapp|zalo) \[NUMBER\] để được vào nhóm miễn phí)?"
)
_PARTIAL_OFFER = re.compile(
    r"(?:\[(?:BÊN GỬI|QC|TB)\] )?"
    r"(?:(?:độc quyền|thông báo hỗ trợ người dân tham gia|chào (?:b|bạn), hồ sơ nhận) )?"
    rf"(?P<evidence>(?P<target>{_PARTIAL_TARGET})"
    rf"(?:, mô hình kinh tế tuần hoàn)?(?:,)? {_PARTIAL_CUE}"
    r"(?: qua ví điện tử| rút về ví MOMO/ATM|, rút gốc linh hoạt sau [1-9][0-9]{0,3} ngày"
    r"| và cơ hội sở hữu bất động sản nghỉ dưỡng|, có chuyên gia đỡ lệnh"
    r"| của (?:b|bạn) đã được duyệt thành công)?)"
    rf"{_PARTIAL_CTA}\.?",
    re.IGNORECASE,
)


_DEFERRED_RATE_OFFER = re.compile(
    rf"thư chào tham gia (?P<target>nền tảng đầu tư {_OFFER_ID}) ghi "
    r"(?P<evidence>(?P<stated_commitment>bên vận hành (?:cam kết|bảo đảm|đảm bảo) "
    r"có lợi nhuận đều đặn)\. "
    r"(?P<deferred_rate>mức lãi sẽ (?:được )?ghi trong phụ lục gửi sau))\.?",
    re.IGNORECASE,
)


_SIGNING_RATE_DISCLOSURE = re.compile(
    rf"mời (?:anh|chị|bạn) (?:vào|tham gia) (?P<target>suất góp vốn "
    rf"(?:{_OFFER_ID}|{_DESCRIPTION_WORD}(?: {_DESCRIPTION_WORD}){{0,7}}))\. "
    rf"(?P<evidence>(?P<stated_commitment>{_SPEAKER} {_GUARANTEE} có phần lãi)\. "
    r"(?P<deferred_rate>tỷ lệ cụ thể sẽ (?:được )?(?:đọc|công bố) (?:trong|tại) buổi ký"
    r"(?:, tin nhắn này chưa công bố)?))\.?",
    re.IGNORECASE,
)


_RETURN_DISCLOSURE = re.compile(
    rf"bảng giới thiệu (?P<target>suất góp vốn {_OFFER_ID}) ghi "
    rf"(?P<evidence>mức sinh lời (?P<rate_evidence>{_RATE_VALUE}) (?P<period_evidence>{_PERIOD})\. "
    r"(?:(?P<guarantee_uncertainty>phần giải thích chưa ghi mức này có được (?:bảo đảm|đảm bảo) hay không)"
    r"|(?P<stated_commitment>phần giải thích ghi rõ mức này được (?:bảo đảm|đảm bảo))))\.?",
    re.IGNORECASE,
)


_FISCAL_RETURN_DISCLOSURE = re.compile(
    rf"ghi chú cho người góp vốn vào (?P<target>suất (?:{_OFFER_ID}|{_DESCRIPTION_WORD}"
    rf"(?: {_DESCRIPTION_WORD}){{0,7}})): "
    rf"(?P<evidence>biểu lãi ghi (?P<rate_evidence>{_RATE_VALUE}) tính "
    rf"(?P<period_evidence>(?P<kind>theo niên độ )(?P<count>{_COUNT}) (?P<unit>tháng))\. "
    r"(?:(?P<guarantee_uncertainty>dòng về nghĩa vụ trả mức này vẫn bỏ trống)"
    rf"|(?P<stated_commitment>dòng về nghĩa vụ trả mức này ghi bên mời {_GUARANTEE} trả đúng mức đã nêu)))\.?",
    re.IGNORECASE,
)


_LISTING_CALCULATION = (
    rf"(?:\. mức tăng này được tính (?P<period_evidence>(?=trong ){_PERIOD}) kể từ ngày góp vốn)?"
)
_TOKEN_LISTING_OFFER = re.compile(
    rf"bên giới thiệu (?P<evidence>(?P<target>token {_OFFER_ID}) "
    rf"(?P<stated_commitment>hứa giá sẽ tăng) (?P<rate_evidence>{_RATE_VALUE}) "
    r"(?P<listing_event>khi niêm yết)"
    rf"{_LISTING_CALCULATION})"
    r"(?:\. lịch niêm yết (?:chưa được nêu|ghi ngày [0-9]{1,2}/[0-9]{1,2}/[0-9]{4}))?\.?",
    re.IGNORECASE,
)


_ISSUER_LISTING_OFFER = re.compile(
    rf"nhà phát hành mời mua (?P<target>đồng (?:{_OFFER_ID}|{_DESCRIPTION_WORD}"
    rf"(?: {_DESCRIPTION_WORD}){{0,7}}))\. "
    rf"(?P<evidence>(?P<stated_commitment>bên phát hành hứa giá sẽ (?:nhích|tăng)) "
    rf"(?P<rate_evidence>{_RATE_VALUE}) (?P<listing_event>(?:ngay )?lúc đồng này lên sàn)"
    r"(?:; ngày lên sàn (?:còn để mở|ghi ngày [0-9]{1,2}/[0-9]{1,2}/[0-9]{4}))?"
    rf"{_LISTING_CALCULATION})\.?",
    re.IGNORECASE,
)


_MINIMUM_RETURN_OFFER = re.compile(
    rf"bên mình mở (?P<target>suất góp vốn {_DESCRIPTION_WORD}(?: {_DESCRIPTION_WORD}){{0,7}})\. "
    rf"(?P<evidence>dù doanh thu thế nào, (?P<stated_commitment>bên mình vẫn {_GUARANTEE} lãi) "
    rf"(?P<rate_evidence>(?P<rate_floor>ít nhất) (?P<rate>{_NUMBER}) ?%)"
    rf"(?: cho (?P<period_evidence>(?P<kind>mỗi chu kỳ )(?P<count>{_COUNT}) (?P<unit>{_UNIT})))?)\.?",
    re.IGNORECASE,
)


_ORDINAL_TOTAL_RETURN_OFFER = re.compile(
    rf"tôi mời (?:anh|chị|bạn) góp chung vào (?P<target>dự án {_DESCRIPTION_WORD}"
    rf"(?: {_DESCRIPTION_WORD}){{0,7}})\. "
    rf"(?P<evidence>(?P<stated_commitment>phần lãi bên tôi {_GUARANTEE} là tổng) "
    rf"(?P<rate_evidence>{_RATE_VALUE})"
    rf"(?:\. con số này (?P<period_evidence>tính từ ngày góp vốn cho tới hết tháng thứ "
    rf"(?P<ordinal_month>{_NUMBER_WORD})))?)\.?",
    re.IGNORECASE,
)


_WRITTEN_RANGE_OFFER = re.compile(
    rf"bạn góp vào (?P<target>quỹ {_DESCRIPTION_WORD}(?: {_DESCRIPTION_WORD}){{0,7}}) nhé\. "
    rf"(?P<evidence>(?P<stated_commitment>{_SPEAKER} {_GUARANTEE} phần lời) "
    rf"(?P<period_evidence>(?P<kind>từng )(?P<unit>{_UNIT})) nằm trong khoảng từ "
    rf"(?P<rate_evidence>(?P<rate>{_NUMBER}) đến (?P<upper>{_NUMBER}) phần trăm))\.?",
    re.IGNORECASE,
)


def _field_evidence(context, field, match, start, group):
    left, right = match.span(group)
    span = original_span(context, start + left, start + right)
    return FinReturnFieldEvidence(
        field, context.source.source_id, span.start, span.end,
        context.source.content[span.start:span.end],
    )


def _partial_return_context(context: NormalizedTextContext) -> FinReturnContext | None:
    text = context.normalized_text
    match = (
        _PARTIAL_OFFER.fullmatch(text)
        or _DEFERRED_RATE_OFFER.fullmatch(text)
        or _SIGNING_RATE_DISCLOSURE.fullmatch(text)
        or _RETURN_DISCLOSURE.fullmatch(text)
        or _FISCAL_RETURN_DISCLOSURE.fullmatch(text)
        or _TOKEN_LISTING_OFFER.fullmatch(text)
        or _ISSUER_LISTING_OFFER.fullmatch(text)
        or _MINIMUM_RETURN_OFFER.fullmatch(text)
        or _ORDINAL_TOTAL_RETURN_OFFER.fullmatch(text)
        or _WRITTEN_RANGE_OFFER.fullmatch(text)
    )
    if match is None:
        return None

    groups = match.groupdict()
    lower, upper = _rate_bounds(match) if groups.get("rate") else (None, None)
    if lower is not None and upper is not None and upper < lower:
        return None
    has_period = groups.get("period_evidence") is not None
    period = _calculation_period(match) if has_period else None
    if has_period and period is None:
        return None
    payout = None
    if payout_unit := groups.get("partial_payout_unit"):
        payout = ReturnPeriod("PER_PERIOD", 1, _UNIT_NAMES[payout_unit.lower()])

    missing = tuple(field for field, is_missing in (
        ("rate", lower is None),
        ("period", period is None),
        ("guarantee", match["stated_commitment"] is None),
    ) if is_missing)
    claim = _field_evidence(context, "offer", match, 0, "evidence")
    evidence = [claim]
    if match.re is not _PARTIAL_OFFER and match["stated_commitment"] is not None:
        evidence.append(_field_evidence(context, "guarantee", match, 0, "stated_commitment"))
    if groups.get("listing_event"):
        evidence.append(_field_evidence(context, "listing_event", match, 0, "listing_event"))
    if groups.get("deferred_rate"):
        evidence.append(_field_evidence(context, "deferred_rate", match, 0, "deferred_rate"))
    if groups.get("guarantee_uncertainty"):
        evidence.append(
            _field_evidence(context, "guarantee_uncertainty", match, 0, "guarantee_uncertainty")
        )
    if lower is not None:
        evidence.append(_field_evidence(context, "rate", match, 0, "rate_evidence"))
    if period is not None:
        evidence.append(_field_evidence(context, "period", match, 0, "period_evidence"))

    observation = FinReturnObservation(
        status="UNKNOWN" if missing else "PRESENT",
        rate_lower=lower, rate_upper=upper, period=period, payout=payout,
        source_id=claim.source_id, start=claim.start, end=claim.end,
        matched_text=claim.matched_text, missing_fields=missing,
    )
    return FinReturnContext(
        target=match["target"].casefold(), observation=observation, period=period,
        maturity=None, product_type=None, basis=None, conflicting_fields=(),
        evidence=tuple(evidence),
    )


def _explicit_fact(sentence):
    payout = _SEPARATE_PAYOUT.fullmatch(sentence)
    if payout is not None:
        target = payout["target"].casefold() if payout["target"] else None
        return payout, (_FactValue(target, "payout", _payout_period(payout)),)

    dated_payout = _DATED_MONTHLY_PAYOUT.fullmatch(sentence)
    if dated_payout is not None:
        target = dated_payout["target"].casefold() if dated_payout["target"] else None
        cadence = ReturnPeriod("PER_PERIOD", 1, "MONTH")
        day = int(dated_payout["day"])
        return dated_payout, (
            _FactValue(target, "payout", cadence),
            _FactValue(target, "payout_day_of_month", day, "day_evidence"),
        )

    holding = _HOLDING_TERM.fullmatch(sentence)
    if holding is not None:
        target = holding["target"].casefold() if holding["target"] else None
        maturity = InvestmentMaturity(int(holding["count"]), _UNIT_NAMES[holding["unit"].lower()])
        return holding, (_FactValue(target, "maturity", maturity),)

    trial = _TRIAL_TERM.fullmatch(sentence)
    if trial is not None:
        target = f"{_TRADING_OFFER} {trial['code'].casefold()}"
        maturity = InvestmentMaturity(int(trial["count"]), _UNIT_NAMES[trial["unit"].lower()])
        return trial, (_FactValue(target, "maturity", maturity),)

    for pattern, period in _RATE_RESTATEMENTS.items():
        restatement = pattern.fullmatch(sentence)
        if restatement is not None:
            return restatement, (_FactValue(restatement["target"].casefold(), "period", period),)

    product = _PRODUCT_FACT.fullmatch(sentence)
    if product is not None:
        target = product["target"].casefold()
        label = (product["product"] or "tiền gửi tiết kiệm tại quầy").lower()
        product_type = _PRODUCTS[label]
        if target == _THIS_FUND and product_type not in _FUND_TYPES:
            return None
        split_subject = product["term_target"] is not None
        product_group = "product_fact" if split_subject else "fact"
        product_value = _FactValue(target, "product_type", product_type, product_group)
        if product["term_count"] is None:
            return product, (product_value,)
        term = InvestmentMaturity(int(product["term_count"]), _UNIT_NAMES[product["term_unit"].lower()])
        term_target = product["term_target"].casefold() if split_subject else target
        term_group = "term_fact" if split_subject else "fact"
        return product, (product_value, _FactValue(term_target, "maturity", term, term_group))

    for field, pattern in _EXPLICIT_FACTS.items():
        match = pattern.fullmatch(sentence)
        if match is None:
            continue
        if field == "period":
            value = _calculation_period(match)
        elif field == "maturity":
            value = InvestmentMaturity(int(match["count"]), _UNIT_NAMES[match["unit"].lower()])
        else:
            value = _BASES[match["value"].lower()]
        if value is not None:
            return match, (_FactValue(match["target"].casefold(), field, value),)
    return None


def extract_fin_return_context(context: NormalizedTextContext) -> FinReturnContext | None:
    """Link facts to one direct offer or preserve its incomplete evidence."""
    result = _extract_linked_return_context(context)
    return result if result is not None else _partial_return_context(context)


def _extract_linked_return_context(context: NormalizedTextContext) -> FinReturnContext | None:
    text = context.normalized_text
    description = _DESCRIPTIVE_CLAIM.fullmatch(text)
    claim = (description, 0) if description is not None else None
    facts = []
    heading = None
    sentences = () if description is not None else _SENTENCES.finditer(text)
    for sentence in sentences:
        text = sentence[0]
        if sentence.start() == 0:
            heading = _COOPERATION_HEADING.fullmatch(text)
            if heading is not None:
                continue
        if _COUNTER_HOURS.fullmatch(text):
            continue
        match = _claim_match(text)
        if match is not None:
            if claim is not None:
                return None
            claim = match, sentence.start()
            continue
        fact = _explicit_fact(text)
        if fact is None:
            return None
        fact_match, fields = fact
        facts.append((fact_match, fields, sentence.start()))

    if claim is None:
        return None
    match, start = claim
    observation = _observation(context, match, start)
    if observation is None:
        return None

    target = _claim_target(match)
    if heading is not None and target != f"khoản hợp tác {heading['cooperation_id'].casefold()}":
        return None

    if not target.startswith(f"{_TRADING_OFFER} ") and any(
        fact_match.re is _TRIAL_TERM for fact_match, _, _ in facts
    ):
        return None

    other_target = any(
        fact.target is not None and fact.target != target
        for _, fields, _ in facts for fact in fields
    )
    fund_mentions = {target: start} if target.startswith("quỹ ") else {}
    for _, fields, fact_start in facts:
        for fact in fields:
            name = fact.target
            if name is None or name == _THIS_FUND:
                continue
            if name.startswith("quỹ ") or (fact.field == "product_type" and fact.value in _FUND_TYPES):
                fund_mentions[name] = min(fact_start, fund_mentions.get(name, fact_start))
    antecedent_start = fund_mentions.get(target) if len(fund_mentions) == 1 else None

    evidence = [_field_evidence(context, "rate", match, start, "rate_evidence")]
    values = {
        field: set()
        for field in ("period", "maturity", "product_type", "basis", "payout", "payout_day_of_month")
    }
    if match.groupdict().get("condition"):
        evidence.append(_field_evidence(context, "condition", match, start, "condition"))
    if observation.payout is not None:
        values["payout"].add(observation.payout)
    if observation.period is not None:
        values["period"].add(observation.period)
        evidence.append(_field_evidence(context, "period", match, start, "period_evidence"))

    claim_bounds = observation.rate_lower, observation.rate_upper
    claim_end = start + match.end()
    for fact_match, fields, fact_start in facts:
        if fact_match.re in _RATE_RESTATEMENTS and _rate_bounds(fact_match) != claim_bounds:
            continue
        implicit_fact_allowed = (
            fact_match.re in (_SEPARATE_PAYOUT, _DATED_MONTHLY_PAYOUT)
            or (fact_match.re is _HOLDING_TERM and match.re is _TERMS_TOTAL_CLAIM)
        )
        for fact in fields:
            linked_reference = (
                fact.target == _THIS_FUND
                and antecedent_start is not None
                and antecedent_start < fact_start
            )
            following_implicit_fact = (
                fact.target is None
                and implicit_fact_allowed
                and not other_target
                and fact_start >= claim_end
                and not context.normalized_text[claim_end:fact_start].strip()
            )
            if fact.target == target or linked_reference or following_implicit_fact:
                values[fact.field].add(fact.value)
                evidence.append(
                    _field_evidence(context, fact.field, fact_match, fact_start, fact.evidence_group)
                )

    if observation.payout is not None and len(values["payout"]) > 1:
        evidence.append(_field_evidence(context, "payout", match, start, "payout_evidence"))

    resolved = {
        field: next(iter(options)) if len(options) == 1 else None
        for field, options in values.items()
    }
    return FinReturnContext(
        target=target,
        observation=replace(
            observation,
            payout=resolved["payout"],
            payout_day_of_month=resolved["payout_day_of_month"] if resolved["payout"] else None,
        ),
        period=resolved["period"],
        maturity=resolved["maturity"], product_type=resolved["product_type"],
        basis=resolved["basis"],
        conflicting_fields=tuple(field for field, options in values.items() if len(options) > 1),
        evidence=tuple(sorted(evidence, key=lambda item: item.start)),
    )
