"""ADD-06 offline question selection from already scoped, normalized candidates.

Slots are established predicates, not substring matches. Callers must mark negative,
conflicting or ambiguous evidence instead of passing it as positive slot coverage.
"""
from collections.abc import Iterable
from dataclasses import dataclass

from eng01.contracts import P1Assessment

VERSION = "ctx-index-pilot-1"


@dataclass(frozen=True)
class Scope:
    request_id: str
    input_revision: int
    p1_id: str
    investment: str
    event: str
    period: str

    def __post_init__(self):
        if type(self.input_revision) is not int or self.input_revision < 1:
            raise ValueError("Invalid input revision")
        if not all(x.strip() for x in (self.request_id, self.p1_id, self.investment, self.event, self.period)):
            raise ValueError("Missing scope identifier")


@dataclass(frozen=True)
class Snapshot:
    scope: Scope
    p1: P1Assessment | None
    in_scope: bool = True
    current: bool = True


@dataclass(frozen=True)
class Observation:
    scope: Scope
    code: str
    source_id: str
    slots: tuple[str, ...] = ()
    ambiguous: bool = False
    excluded: bool = False
    contradicted: bool = False


@dataclass(frozen=True)
class Card:
    code: str
    concept: str
    slots: tuple[str, ...]
    prompt: str
    # Prompt at position i asks only about the missing slot i.
    followups: tuple[str, ...]
    points: int
    trigger: str = "YES"


BANK = (
    Card("CTX_R07", "PAYMENT_REQUIRED_FOR_WITHDRAWAL", ("additional_payment", "conditional_link"),
         "Bên mời có yêu cầu bạn nộp thêm phí hoặc thuế thì mới cho rút tiền không?",
         ("Khoản phải nộp để rút tiền có phải phí hoặc thuế bổ sung không?",
          "Họ có yêu cầu nộp khoản này thì mới cho rút tiền không?"), 20),
    Card("CTX_R06", "INVESTMENT_PAYMENT_RECIPIENT", ("recipient_claim", "recipient_basis"),
         "Họ có yêu cầu chuyển tiền đầu tư vào tài khoản cá nhân hoặc bên thứ ba không?",
         ("Họ có yêu cầu chuyển tiền đầu tư cho người nhận này không?",
          "Tài khoản nhận tiền này thuộc cá nhân hoặc bên thứ ba phải không?"), 18),
    Card("CTX_R02", "CAPITAL_PROTECTION_GUARANTEE", ("guarantee_scope", "contractual_basis"),
         "Họ có hứa bảo toàn vốn hoặc bù lỗ ngoài hợp đồng không?",
         ("Lời hứa ngoài hợp đồng có bao gồm bảo toàn vốn hoặc bù lỗ không?",
          "Lời hứa này có nằm ngoài hợp đồng không?"), 15),
    Card("CTX_R03", "APP_INSTALL_SOURCE", ("investment_app", "installation_route"),
         "Họ có yêu cầu cài ứng dụng đầu tư từ ngoài kho ứng dụng chính thức không?",
         ("Ứng dụng được yêu cầu cài qua đường dẫn này có dùng để đầu tư không?",
          "Họ có yêu cầu cài ứng dụng này từ ngoài kho chính thức không?"), 18),
    Card("CTX_R04", "DEPOSIT_PRESSURE", ("deposit_request", "pressure_or_deadline"),
         "Họ có ép bạn nạp tiền ngay hoặc trước hạn gấp không?",
         ("Việc họ thúc ép bạn có phải để nạp tiền không?", "Họ có ép bạn nạp khoản này ngay không?"), 12),
    Card("CTX_R01", "INVESTMENT_CONTACT_ORIGIN", ("contact_origin", "group_or_contact_role"),
         "Lời mời này đến từ nhóm kín hoặc tài khoản lạ phải không?",
         ("Bạn có nhận lời mời đầu tư từ bên này không?", "Đó có phải nhóm kín hoặc tài khoản lạ không?"), 10),
    Card("CTX_R05", "ENTITY_REFERENCE_CHECK",
         ("entity", "jurisdiction", "product_scope", "independent_reference", "checked_at"),
         "Bạn đã đối chiếu giấy phép của đơn vị cho sản phẩm này với nguồn chính thức chưa?",
         (), 5, "NO"),
)


@dataclass(frozen=True)
class Question:
    code: str
    fact_id: tuple[Scope, str]
    prompt: str
    missing: tuple[str, ...]
    sources: tuple[str, ...]
    trigger: str
    points: int


@dataclass(frozen=True)
class Plan:
    snapshot: Snapshot
    observations: tuple[Observation, ...]
    questions: tuple[Question, ...]
    excluded: tuple[tuple[str, str], ...]
    version: str = VERSION

    @property
    def status(self) -> str:
        return "NOT_STARTED" if self.questions else "NOT_APPLICABLE"


def _eligible(snapshot: Snapshot) -> bool:
    p1 = snapshot.p1
    if not snapshot.in_scope or not snapshot.current or p1 is None:
        return False
    score = p1.calibrated_risk_score
    return p1.decision_status == "ABSTAINED" or (score is not None and 0.35 <= score < 0.85)


def select_questions(snapshot: Snapshot, observations: Iterable[Observation],
                     bank: tuple[Card, ...] = BANK) -> Plan:
    """Pin one question per concept. A candidate with no known slots asks the full question."""
    if not _eligible(snapshot):
        return Plan(snapshot, (), (), (("*", "INELIGIBLE"),))
    if len({c.code for c in bank}) != len(bank) or len({c.concept for c in bank}) != len(bank):
        raise ValueError("Duplicate question or fact")
    cards = {c.code: c for c in bank}
    scoped = tuple(o for o in observations if o.scope == snapshot.scope)
    groups: dict[str, list[Observation]] = {}
    for o in scoped:
        if not o.source_id.strip() or o.code not in cards or not set(o.slots) <= set(cards[o.code].slots):
            raise ValueError("Unknown question, missing source or invalid slot")
        groups.setdefault(o.code, []).append(o)

    selected = []
    excluded = []
    for card in bank:
        group = groups.get(card.code)
        if not group:
            continue
        known = {slot for o in group for slot in o.slots}
        missing = tuple(slot for slot in card.slots if slot not in known)
        if any(o.contradicted for o in group):
            reason = "CONFLICT"
        elif any(o.ambiguous for o in group):
            reason = "AMBIGUOUS"
        elif any(o.excluded for o in group):
            reason = "EXCLUDED"
        elif not missing:
            reason = "KNOWN"
        elif card.code == "CTX_R05" and not set(card.slots[:3]) <= known:
            reason = "UNSCOPED_LICENSE"
        elif card.code == "CTX_R05" and len(missing) == 1:
            # YES/NO cannot supply a reference or timestamp for an existing check.
            reason = "INCOMPLETE_CHECK"
        elif len(selected) == 3:
            reason = "LIMIT"
        else:
            prompt = card.prompt
            if len(missing) == 1 and card.followups:
                prompt = card.followups[card.slots.index(missing[0])]
            selected.append(Question(card.code, (snapshot.scope, card.concept), prompt, missing,
                                     tuple(dict.fromkeys(o.source_id for o in group)), card.trigger, card.points))
            continue
        excluded.append((card.code, reason))
    return Plan(snapshot, scoped, tuple(selected), tuple(excluded))
