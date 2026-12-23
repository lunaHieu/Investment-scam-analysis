"""Plan general references only. A lookup cannot establish a fact about a case."""
from dataclasses import dataclass
from datetime import date
import re
import unicodedata

from eng01.contracts import CaseInput, KnowledgeQuestion
from eng01.domain import CoreTargetEvaluation
from .core_context import review_core_context


@dataclass(frozen=True)
class ReferenceQueryPlan:
    questions: tuple[KnowledgeQuestion, ...]
    unresolved_intents: tuple[str, ...]


# Each intent represents a specific gap, even if a general reference is available.
_RULES = {
    "FIN_R01": "GUARANTEED_RETURN", "FIN_R02": "CAPITAL_PROTECTION",
    "FIN_R03": "DELEGATED_INVESTMENT", "FIN_R04": "PAYMENT_RECIPIENT",
    "FIN_R05": "WITHDRAWAL_FEE", "FIN_R06": "REFERRAL_NETWORK",
    "FIN_R07": "PAYMENT_PURPOSE",
    "OBS_R01": "WITHDRAWAL_TERMS", "OBS_R02": "DECISION_PRESSURE",
    "OBS_R03": "APP_INSTALLATION", "OBS_R04": "ACTOR_IDENTITY",
    "OBS_R05": "ENDORSEMENT", "OBS_R06": "REPORTED_PAYMENT",
    "OBS_R07": "RECOVERY_OFFER", "OBS_R08": "PRIVILEGED_ALLOCATION",
    "OBS_R09": "VERIFICATION_OBSTRUCTION", "OBS_R10": "PAYMENT_RECIPIENT",
    "REL_R01": "WITHDRAWAL_FEE", "REL_R02": "DEPOSIT_INCREASE",
    "REL_R03": "PAYMENT_RECIPIENT", "REL_R04": "WITHDRAWAL_FEE",
    "CTX_R01": "ACTOR_IDENTITY", "CTX_R02": "CAPITAL_PROTECTION",
    "CTX_R03": "APP_INSTALLATION", "CTX_R04": "PRESSURE_UNCLEAR",
    "CTX_R05": "ACTOR_IDENTITY", "CTX_R06": "PAYMENT_RECIPIENT",
    "CTX_R07": "WITHDRAWAL_FEE",
}
# Include only necessary components. An alternative in a scenario is not a match.
_COMBINATIONS = {
    "C01": ("WITHDRAWAL_FEE",), "C02": ("WITHDRAWAL_FEE",),
    "C03": ("DEPOSIT_INCREASE", "DECISION_PRESSURE"),
    "C04": ("INVESTMENT_PROMISE", "PAYMENT_RECIPIENT"),
    "C05": ("DELEGATED_INVESTMENT", "PAYMENT_RECIPIENT", "VERIFICATION_OBSTRUCTION"),
    "C06": ("PAYMENT_RECIPIENT",),
    "C07": ("REFERRAL_NETWORK", "DECISION_PRESSURE"),
    "C08": ("PAYMENT_PURPOSE", "VERIFICATION_OBSTRUCTION"),
    "C09": ("RECIPIENT_ALERT",),
    "C10": ("ACTOR_IDENTITY", "PAYMENT_RECIPIENT"),
}
_FIELDS = {
    "fee": "WITHDRAWAL_FEE", "actor": "ACTOR_IDENTITY", "recipient": "PAYMENT_RECIPIENT",
    "source": "EVIDENCE_SOURCE", "time": "EVENT_TIME", "obligation": "PAYMENT_OBLIGATION",
    "context": "CONTEXT",
}
# Priority is explicit. Grouping related intents prevents duplicate questions.
_TEMPLATES = (
    ({"WITHDRAWAL_FEE", "WITHDRAWAL_TERMS", "PAYMENT_OBLIGATION"},
     "Nếu thuộc phạm vi bảo vệ người tiêu dùng trong giao dịch từ xa, bên kinh doanh "
     "phải cung cấp thông tin gì về chi phí và điều kiện giao dịch?"),
    ({"EVIDENCE_SOURCE", "CONFLICT"},
     "Giá trị dùng làm chứng cứ của thông điệp dữ liệu được đánh giá theo tiêu chí nào?"),
    ({"GUARANTEED_RETURN", "CAPITAL_PROTECTION", "ENDORSEMENT", "INVESTMENT_PROMISE"},
     "Ai được coi là người tiêu dùng và hành vi cung cấp thông tin sai lệch hoặc "
     "gây nhầm lẫn cho người tiêu dùng bị cấm như thế nào?"),
    ({"DELEGATED_INVESTMENT"},
     "Nếu là hoạt động kinh doanh chứng khoán, cơ quan nào cấp giấy phép và "
     "công ty chứng khoán được thực hiện những nghiệp vụ nào?"),
    ({"ACTOR_IDENTITY"},
     "Nếu bên chào mời là doanh nghiệp, điều kiện cấp giấy chứng nhận đăng ký doanh nghiệp là gì?"),
)

# Require a named anchor inside each cited span. Never infer a link from a shared
# source ID, a neighbouring sentence or an arbitrary occurrence elsewhere in case.
_ANCHOR = re.compile(r"(?<![\w-])(?:gói|goi|dự án|du an|quỹ|quy|khoản đầu tư|khoan dau tu) [\w-]+")


def _normal(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def _splits_token(text: str, offset: int) -> bool:
    if offset == 0 or offset == len(text):
        return False
    left, right = text[offset - 1], text[offset]
    if unicodedata.combining(right):
        return True
    return (left.isalnum() or left in "_-") and (right.isalnum() or right in "_-")


def _bound(target: CoreTargetEvaluation, case: CaseInput) -> bool:
    if not target.has_explicit_target or not target.evidence or "target" in target.missing_facts:
        return False
    sources = {item.source.source_id: item for item in case.sources}
    if len(sources) != len(case.sources):
        return False
    expected = _normal(target.target_id)
    for ref in target.evidence:
        item = sources.get(ref.source_id)
        if not item or item.provenance != ref.provenance or item.source.kind != "TEXT":
            return False
        text = item.source.content
        if not 0 <= ref.start < ref.end <= len(text):
            return False
        if _splits_token(text, ref.start) or _splits_token(text, ref.end):
            return False
        span = _normal(text[ref.start:ref.end])
        if {m.group() for m in _ANCHOR.finditer(span)} != {expected}:
            return False
    return True


def plan_reference_queries(
    target: CoreTargetEvaluation, case: CaseInput, *, as_of: date
) -> ReferenceQueryPlan:
    """Plan one bounded lookup for a single evaluated target, without running retrieval."""
    if type(as_of) is not date:
        raise ValueError("A reference date is required")
    if not _bound(target, case):
        return ReferenceQueryPlan((), ("TARGET_UNRESOLVED",))
    review = review_core_context(target, case=case, asked_fields=frozenset(), turns_remaining=0)
    if review.status == "SUFFICIENT":
        return ReferenceQueryPlan((), ())

    intents = {_RULES.get(rule, "UNMAPPED_RULE") for rule in target.matched_rules}
    for code in target.matched_combinations:
        intents.update(_COMBINATIONS.get(code, ("UNMAPPED_COMBINATION",)))
    if target.retracted:
        intents.difference_update({"WITHDRAWAL_FEE", "WITHDRAWAL_TERMS"})
    # Retraction covers known fee events, not a distinct unresolved request.
    if target.has_unresolved_withdrawal_request or (target.obligations and not target.retracted):
        intents.add("WITHDRAWAL_FEE")
    fields = set(review.missing)
    if review.conflicts:
        intents.add("CONFLICT")
        fields.update(reason.rsplit(":", 1)[-1] for reason in review.conflicts)
    intents.update(_FIELDS.get(field, "UNMAPPED_FIELD") for field in fields)
    if target.has_immediate_payment:
        intents.add("IMMEDIATE_PAYMENT")

    questions = tuple(
        KnowledgeQuestion(question=text, as_of=as_of)
        for topics, text in _TEMPLATES if topics & intents
    )
    return ReferenceQueryPlan(questions[:3], tuple(sorted(intents)))
