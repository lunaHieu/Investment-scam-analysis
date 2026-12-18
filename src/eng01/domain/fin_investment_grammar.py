"""Bounded FIN03/04 assertion grammar; input is folded text, not inferred entities."""
from dataclasses import dataclass
import re

TARGET = r"(?:chung chi quy|khoan dau tu|danh muc|du an|goi|quy) [a-z0-9][a-z0-9 _-]{0,59}?"
T = rf"(?P<target>{TARGET})"
P = r"(?:chung toi|ben em|ben toi)"
I = r"(?:ban|anh|chi)"


@dataclass(frozen=True)
class InvestmentClaim:
    targets: tuple[str, ...]
    uses_previous: bool = False


_SINGLE = {
    "FIN_R03": (
        rf"(?:{P}|toi) nhan uy thac (?:giao dich|dat lenh)(?: toan bo)? {T} cho {I}",
        rf"chuyen von vao {T} de doi cua toi giao dich thay ban theo lenh trong nhom",
        rf"hay dau tu {T}, chung toi se giao dich thay ban theo lenh trong nhom",
        rf"(?:moi|moi ban|moi anh|moi chi|hay) (?:gop von|dau tu)(?: vao)? {T}, {P} (?:nhan quyen|se) (?:dat lenh|giao dich) thay {I}",
        rf"(?:doi cua toi|{P}) quan ly {T} va truc tiep (?:mua ban chung khoan|dat lenh|giao dich) thay {I}",
        rf"neu tham gia {T}, {I} phai dat lenh theo tin hieu do {P} gui",
        rf"(?P<actor>{P}) moi {I} dau tu {T} roi giao toan quyen giao dich cho (?P=actor)",
        rf"(?:toi|chung toi) khong hua co lai, nhung {P} se thay {I} dat lenh cho {T}",
    ),
    "FIN_R04": (
        rf"muon (?:gop von|tham gia dau tu)(?: vao)? {T}, {I} (?:(?:hay|can|phai) )?(?:nop|chuyen|gui) tien vao tai khoan ca nhan cua nhan vien {P}",
        rf"de nap von {T}, chuyen tien vao tai khoan (?:ca nhan cua toi|duoc chung toi gioi thieu la cua ca nhan)",
        rf"{P} moi {I} gop von {T} va yeu cau gui von vao tai khoan ca nhan cua (?:nhan vien thu ho|toi)",
        rf"tien dau tu {T} can chuyen cho nguoi nhan duoc {P} gioi thieu la ca nhan ngoai cong ty",
        rf"de mua (?P<target>chung chi quy [a-z0-9][a-z0-9 _-]{{0,59}}?), {I} hay chuyen tien vao tai khoan ca nhan do {P} chi dinh",
        rf"{P} yeu cau chuyen von dau tu {T} vao tai khoan cua mot ben thu ba, khong phai tai khoan cong ty",
    ),
}
_CONNECTED = {
    "FIN_R03": (
        rf"(?P<investor>{I}) (?:gop von|dau tu) vao {T}\. {P} se thay (?P=investor) giao dich (?:khoan nay|(?P=target))",
    ),
    "FIN_R04": (
        rf"{P} nhan von dau tu {T}\. hay chuyen von vao tai khoan ca nhan cua toi",
        rf"nguoi nhan la ca nhan do {P} gioi thieu\. de tham gia {T}, hay chuyen tien cho nguoi nay",
    ),
}
_SINGLE = {rule: tuple(re.compile(p) for p in patterns) for rule, patterns in _SINGLE.items()}
_CONNECTED = {rule: tuple(re.compile(p) for p in patterns) for rule, patterns in _CONNECTED.items()}


def _valid_target(target):
    # Reject unresolved alternatives rather than combining clauses into a fictitious target.
    return (len(target.split()) <= 12 and not re.search(
        r"\b(?:va|hoac|hay|roi|tai khoan|nguoi nhan)\b", target
    ))


def match_investment_claim(rule, body, previous=None):
    for patterns, text, linked in (
        (_SINGLE[rule], body, False),
        (_CONNECTED[rule], previous + ". " + body if previous else "", True),
    ):
        for pattern in patterns:
            match = pattern.fullmatch(text)
            if match and _valid_target(match["target"]):
                return InvestmentClaim((match["target"],), linked)
    return None

# Only an explicit single-target request heading may bind this omitted target.
# The caller verifies adjacency, speaker, quotes and absence of a second heading.
_REQUEST_HEADING = re.compile(rf"(?P<target>{TARGET}), yeu cau [a-z][a-z0-9_-]*[0-9][a-z0-9_-]*")
_BOUND_PERSONAL_PAYMENT = re.compile(
    r"phai chuyen tien dau tu vao tai khoan ca nhan [a-z0-9_-]+:[a-z0-9_-]+"
)


def match_header_recipient_claim(body, heading):
    target = _REQUEST_HEADING.fullmatch(heading)
    if target and _valid_target(target["target"]) and _BOUND_PERSONAL_PAYMENT.fullmatch(body):
        return InvestmentClaim((target["target"],))
    return None
