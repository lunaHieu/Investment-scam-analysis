"""Conservative sentence patterns for reviewing FIN_R02–FIN_R05 candidates."""

import re
import unicodedata
from dataclasses import dataclass
from typing import Literal

from eng01.contracts import NormalizedTextContext

from .normalization import original_span
from .fin_scope import assess_scope


@dataclass(frozen=True)
class FinCandidate:
    rule_id: Literal['FIN_R02', 'FIN_R03', 'FIN_R04', 'FIN_R05']
    source_id: str
    start: int
    end: int
    matched_text: str


def _without_diacritics(value: str) -> str:
    return ''.join(
        c for c in unicodedata.normalize('NFD', value.replace('đ', 'd'))
        if not unicodedata.combining(c)
    )


def _patterns(pattern: str) -> tuple[re.Pattern[str], re.Pattern[str]]:
    return re.compile(pattern), re.compile(_without_diacritics(pattern))


# Full sentence matches keep unrelated clauses from satisfying separate slots.
_TARGET = r'(?:gói|dự án|quỹ|khoản đầu tư) [a-z0-9][a-z0-9_-]{0,29}'
_GUARANTEE = _patterns(
    rf'(?:hãy|mời bạn) (?:tham gia đầu tư|đầu tư(?: vào)?) {_TARGET}, '
    r'(?:chúng tôi|bên em|bên tôi) '
    r'(?:(?:cam kết|bảo đảm|đảm bảo) )'
    r'(?:bao lỗ(?: toàn bộ| 100 ?%)?|bảo toàn(?: toàn bộ)? vốn|'
    r'hoàn đủ vốn(?: và chịu toàn bộ khoản lỗ)?)'
)
_WITHDRAWAL = (
    rf'(?:rút (?:tiền|vốn) đầu tư(?: {_TARGET}(?: từ ví điện tử)?)?'
    rf'|rút {_TARGET}|mở khóa {_TARGET} để rút)'
)
_PAYMENT = r'(?:nộp|đóng|trả)(?: thêm)? (?:phí(?: xử lý| mở khóa| xác minh| bảo trì)?|thuế(?: thu nhập)?)'
_WITHDRAWAL_FEE = _patterns(
    rf'(?:muốn {_WITHDRAWAL}, bạn phải {_PAYMENT} trước|'
    rf'bạn phải {_PAYMENT} thì mới được {_WITHDRAWAL})'
)
_PROMOTER = r'(?:chúng tôi|bên em|bên tôi)'
_INVESTOR = r'(?:anh|chị|bạn)'
_LOSS_REPAYMENT = rf'{_PROMOTER} (?:sẽ )?bù (?:đủ phần vốn bị mất|toàn bộ phần lỗ)'
_REPAY_PRINCIPAL = r'(?:nhận|chịu) trách nhiệm (?:trả lại|hoàn lại) (?:toàn bộ|đủ) (?:tiền|vốn) gốc'
_GUARANTEE_PARAPHRASE = _patterns(
    rf'(?:{_INVESTOR} rót vốn vào {_TARGET} nhé, nếu lỗ {_LOSS_REPAYMENT}'
    rf'|{_PROMOTER} không hứa có lời khi {_INVESTOR} đầu tư {_TARGET}, '
    rf'nhưng {_PROMOTER} cam kết hoàn lại đủ vốn ban đầu'
    rf'|bên (?:chào mời|mời đầu tư vào) {_TARGET} {_REPAY_PRINCIPAL} '
    r'cho (?:nhà đầu tư|người góp vốn) (?:nếu|dù|khi|ngay cả khi) (?:giá giảm|khoản đầu tư thua lỗ))'
)
_GUARANTEE_CONNECTED = _patterns(
    rf'(?:{_PROMOTER} mời {_INVESTOR} đầu tư {_TARGET}\. '
    rf'nếu khoản này lỗ, {_LOSS_REPAYMENT}(?: cho {_INVESTOR})?'
    rf'|nạp vốn đầu tư vào {_TARGET} đi {_INVESTOR}\. '
    rf'lỗ bao nhiêu {_PROMOTER} trả lại bấy nhiêu'
    rf'|{_PROMOTER} mời {_INVESTOR} đầu tư {_TARGET}\. '
    rf'nếu khoản này (?:lỗ|mất giá), {_PROMOTER} {_REPAY_PRINCIPAL} cho {_INVESTOR})'
)
_SMS_CAPITAL_GUARANTEE = _patterns(
    r'(?P<evidence>robot tự động (?:trade|giao dịch) coin(?: sàn quốc tế)?, '
    r'(?:cam kết|bảo đảm|đảm bảo) bao lỗ(?: toàn bộ| 100 ?%)?)'
    r'(?:, nhân đôi tài sản sau [1-9][0-9]{0,2} (?:ngày|tuần|tháng))?'
)
_REDACTED_SENDER = re.compile(r'\[(?:bên gửi|ben gui)\] +')
_SEPARATE_FEE = r'(?:chuyển|gửi) riêng phí (?:xét duyệt|mở khóa|xử lý|xác minh|bảo trì)'
_WITHDRAWAL_PARAPHRASE = _patterns(
    rf'(?:để {_PROMOTER} giải ngân (?:tiền|vốn) đầu tư của {_TARGET}, '
    rf'{_INVESTOR} {_SEPARATE_FEE} trước(?: đã)?'
    rf'|{_PROMOTER} chỉ (?:mở|duyệt) lệnh {_WITHDRAWAL} sau khi {_INVESTOR} {_SEPARATE_FEE}'
    rf'|{_INVESTOR} phải {_SEPARATE_FEE} thì lệnh {_WITHDRAWAL} mới được duyệt)'
)
_WITHDRAWAL_CONNECTED = _patterns(
    rf'lệnh rút (?:tiền|vốn)(?: đầu tư)? {_TARGET} đang bị giữ\. '
    rf'chỉ khi {_INVESTOR} nộp thêm (?:tiền )?thuế thì (?:tôi|{_PROMOTER}) mới duyệt lệnh này'
)
_DELEGATED_TRADING = _patterns(
    rf'(?:chuyển vốn vào {_TARGET} để đội của tôi'
    rf'|hãy đầu tư {_TARGET}, chúng tôi sẽ) giao dịch thay bạn theo lệnh trong nhóm'
)
_PERSONAL_RECIPIENT = _patterns(
    rf'để nạp vốn {_TARGET}, chuyển tiền vào tài khoản '
    r'(?:cá nhân của tôi|được chúng tôi giới thiệu là của cá nhân)'
)
_SENTENCE = re.compile(r'.+?(?:(?:[.!?;]+)(?=\s|$)|$)')
_NOTICE_PREFIX = re.compile(r'(?:[✅🔔📢⚠]\ufe0f?\s+)+')
_QUESTION_END = re.compile(r'\?[.!?;]*$')
_QUOTES = frozenset('"“”„«»‘’`')
_REPORTED_CONTEXT = _patterns(r'(?:cảnh báo|ví dụ|giả sử|trích dẫn|họ nhắn|họ nói|tôi kể lại)\b')
_PREVIOUS_STATEMENT = r'(?:câu|lời mời|yêu cầu|nội dung)(?: nói| nhắn)? (?:trên|trước|vừa rồi|vừa nêu)'
_PREVIOUS_SENTENCE_EXAMPLE = _patterns(
    rf'(?:{_PREVIOUS_STATEMENT}|đây) '
    r'(?:(?:chỉ )?là (?:ví dụ(?: minh họa| giả định)?|minh họa|tình huống giả định|nội dung diễn tập)'
    r'|chỉ (?:dùng để|phục vụ) (?:minh họa|diễn tập))'
    r'(?: trong (?:bài tập(?: nhận diện quảng cáo)?|bài học|buổi diễn tập))?'
)


_UNRESOLVED_INVITATION = _patterns(
    rf'{_PREVIOUS_STATEMENT} là (?:ví dụ(?: minh họa)?|tình huống giả định|nội dung diễn tập) '
    r'hay (?:là )?lời mời thật'
)
_DOCUMENT_FRAME = _patterns(
    r'(?:theo (?:hồ sơ tố tụng|tài liệu điều tra|biên bản|thỏa thuận góp vốn)'
    r'|trong thỏa thuận góp vốn được hồ sơ dẫn lại)(?:[, :].*)?'
)
_CAPITAL_GUARANTEE_QUALIFICATION = _patterns(
    r'(?:việc đó|cam kết này|lời bảo đảm này) chỉ (?:xảy ra|áp dụng|có hiệu lực) (?:nếu|khi) .+'
)


def _sentence_match(
    patterns: tuple[re.Pattern[str], re.Pattern[str]], sentence: str,
) -> re.Match[str] | None:
    pattern = patterns[0] if any(c.isalpha() and not c.isascii() for c in sentence) else patterns[1]
    return pattern.fullmatch(sentence)


def _matches(patterns: tuple[re.Pattern[str], re.Pattern[str]], sentence: str) -> bool:
    return _sentence_match(patterns, sentence) is not None


def _legacy_fin_candidates(context: NormalizedTextContext) -> tuple[FinCandidate, ...]:
    """Return candidate spans. No match supplies no finding about absence."""
    text = context.normalized_text
    if any(c in _QUOTES for c in text) or "'" in text:
        return ()
    candidates = []
    last_candidate_sentence = None
    previous_statement = None
    document_framed = False
    for sentence_index, match in enumerate(_SENTENCE.finditer(text)):
        fragment = match.group()
        body = fragment.lstrip()
        notice = _NOTICE_PREFIX.match(body)
        start = match.start() + len(fragment) - len(body)
        if notice:
            start += notice.end()
            body = body[notice.end():]
        sentence = body.rstrip('.!?; ').lower()
        end = match.start() + len(fragment.rstrip('.!?; '))
        prior = previous_statement
        previous_statement = (sentence, start) if fragment.endswith('.') else None
        is_question = _QUESTION_END.search(fragment.rstrip()) is not None
        # Reported framing can apply to later sentences in this source.
        if any(pattern.match(sentence) for pattern in _REPORTED_CONTEXT):
            return ()
        if _matches(_DOCUMENT_FRAME, sentence):
            document_framed = True
        # A retrospective example or qualification applies to the adjacent candidate.
        if last_candidate_sentence == sentence_index - 1:
            if is_question:
                dismiss = candidates[-1].rule_id == 'FIN_R02' and _matches(_UNRESOLVED_INVITATION, sentence)
            else:
                dismiss = _matches(_PREVIOUS_SENTENCE_EXAMPLE, sentence) or (
                    candidates[-1].rule_id == 'FIN_R02'
                    and _matches(_CAPITAL_GUARANTEE_QUALIFICATION, sentence)
                )
            if dismiss:
                candidates.pop()
                last_candidate_sentence = None
                continue
        if is_question:
            continue
        sender = _REDACTED_SENDER.match(sentence)
        sms_start = sender.end() if sender else 0
        if _matches(_GUARANTEE, sentence) or _matches(_GUARANTEE_PARAPHRASE, sentence):
            rule_id = 'FIN_R02'
        elif sms_match := _sentence_match(_SMS_CAPITAL_GUARANTEE, sentence[sms_start:]):
            rule_id = 'FIN_R02'
            start += sms_start
            end = start + sms_match.end('evidence')
        elif _matches(_DELEGATED_TRADING, sentence):
            rule_id = 'FIN_R03'
        elif _matches(_PERSONAL_RECIPIENT, sentence):
            rule_id = 'FIN_R04'
        elif _matches(_WITHDRAWAL_FEE, sentence) or _matches(_WITHDRAWAL_PARAPHRASE, sentence):
            rule_id = 'FIN_R05'
        else:
            if prior is None:
                continue
            connected = f'{prior[0]}. {sentence}'
            if _matches(_GUARANTEE_CONNECTED, connected):
                rule_id = 'FIN_R02'
            elif _matches(_WITHDRAWAL_CONNECTED, connected):
                rule_id = 'FIN_R05'
            else:
                continue
            start = prior[1]
        if rule_id in ('FIN_R02', 'FIN_R03', 'FIN_R04') and (document_framed or fragment.rstrip().endswith(';')):
            continue
        span = original_span(context, start, end)
        candidates.append(FinCandidate(
            rule_id=rule_id,
            source_id=context.source.source_id,
            start=span.start,
            end=span.end,
            matched_text=context.source.content[span.start:span.end],
        ))
        last_candidate_sentence = sentence_index
    return tuple(candidates)


def assess_fin_scope(context: NormalizedTextContext):
    patterns = {"FIN_R03": _DELEGATED_TRADING, "FIN_R04": _PERSONAL_RECIPIENT}
    return assess_scope(context, lambda rule, body: _matches(patterns[rule], body))


def detect_fin_candidates(context: NormalizedTextContext) -> tuple[FinCandidate, ...]:
    legacy = tuple(c for c in _legacy_fin_candidates(context) if c.rule_id not in ("FIN_R03", "FIN_R04"))
    scoped = []
    for assessment in assess_fin_scope(context):
        if assessment.state == "PRESENT":
            claim = assessment.evidence[0]
            scoped.append(FinCandidate(assessment.rule_id, claim.source_id, claim.start, claim.end, claim.matched_text))
    return tuple(sorted((*legacy, *scoped), key=lambda c: (c.start, c.end, c.rule_id)))


_REPORTED_ACTOR = r'bên (?:mời|chào mời|huy động)'
_REPORTED_PROTECTION = (
    r'(?:cam kết|hứa) (?:hoàn|trả lại) (?:đủ|toàn bộ) tiền gốc cho (?:nhà đầu tư|người góp vốn)'
    r' (?:dù|bất kể) (?:hoạt động liên doanh có kết quả thế nào|kết quả đầu tư(?: thế nào)?)'
    r'|bảo đảm với một người góp vốn rằng họ sẽ nhận lại tiền gốc sau một năm'
    r'|nói tiền đầu tư sẽ dùng cho giao dịch công cụ tài chính và hứa bảo đảm an toàn cho tiền gốc của người góp vốn'
)
_REPORTED_BACKSTOP = (
    r'(?:bảo lãnh toàn bộ (?:phần|tiền) gốc bằng (?:chính )?tài sản (?:riêng|của mình)'
    r'|dùng (?:chính )?tài sản của mình để bảo lãnh toàn bộ (?:phần|tiền) gốc)'
    r' (?:dù|kể cả khi|ngay cả khi) khoản đầu tư (?:đi xuống|thua lỗ)'
)
_REPORTED_GUARANTEE = (
    rf'(?P<evidence>(?:theo thỏa thuận góp vốn|trong thỏa thuận góp vốn được hồ sơ dẫn lại), '
    rf'{_REPORTED_ACTOR} {_REPORTED_BACKSTOP})',
    rf'(?:(?:theo (?:hồ sơ tố tụng|thông báo tố tụng|biên bản|tài liệu điều tra)|'
    rf'trong thỏa thuận góp vốn được hồ sơ dẫn lại), )?(?P<evidence>{_REPORTED_ACTOR} '
    rf'(?:{_REPORTED_PROTECTION}))(?:, cùng khoản lợi tức đã hứa)?',
    rf'(?P<evidence>(?:khi mời người dân góp vốn qua nhóm đầu tư chứng khoán|'
    rf'trong lời mời đầu tư qua ứng dụng), {_REPORTED_ACTOR} hứa (?:sẽ )?bù '
    rf'(?:thiệt hại|toàn bộ phần lỗ) nếu khoản đầu tư bị lỗ)',
)
_REPORTED_FEE = r'(?:thuế(?: và các khoản phí)?|phí (?:xác minh|xử lý|mở khóa|bảo trì))'
_REPORTED_WITHDRAWAL = (
    rf'(?P<evidence>khi (?:người tham gia|nhà đầu tư) (?:muốn|yêu cầu) rút '
    rf'(?:vốn|tiền|lợi nhuận) đầu tư(?: hiển thị trên ứng dụng| trên nền tảng)?, '
    rf'(?:bên vận hành|bộ phận hỗ trợ) yêu cầu (?:nộp|đóng|nạp) thêm {_REPORTED_FEE} '
    rf'để (?:đạt điều kiện rút|được rút tiền))',
    rf'(?P<evidence>một (?:người|nhà đầu tư) (?:làm|đặt) lệnh rút (?:tiền|vốn) từ tài khoản '
    rf'(?:trên nền tảng )?đầu tư (?:vàng và tiền điện tử|chứng khoán|hàng hóa)\. '
    rf'(?:hệ thống|nền tảng) báo (?:đã khóa tài khoản|tài khoản đã bị khóa) và yêu cầu '
    rf'(?:người đó|nhà đầu tư) (?:nộp|đóng) thêm {_REPORTED_FEE} để mở khóa)',
)
_REPORTED_RULES = (
    ('FIN_R02', tuple(re.compile(p + r'[.!]?', re.IGNORECASE) for p in _REPORTED_GUARANTEE)),
    ('FIN_R05', tuple(re.compile(p + r'[.!]?', re.IGNORECASE) for p in _REPORTED_WITHDRAWAL)),
)


def detect_reported_fin_candidates(context: NormalizedTextContext) -> tuple[FinCandidate, ...]:
    """Locate an observation in a selected document excerpt for offline review.

    The caller selects the document track. A match describes what the excerpt
    reports, without establishing that the underlying claim is true.
    """
    for rule_id, patterns in _REPORTED_RULES:
        for pattern in patterns:
            match = pattern.fullmatch(context.normalized_text)
            if match is None:
                continue
            span = original_span(context, *match.span('evidence'))
            return (FinCandidate(rule_id, context.source.source_id, span.start, span.end,
                                 context.source.content[span.start:span.end]),)
    return ()
