"""Conservative speech-scope assessments for FIN03/04 pilot claims."""
from dataclasses import dataclass
import re
import unicodedata

from eng01.contracts import NormalizedTextContext
from .normalization import original_span


@dataclass(frozen=True)
class ScopeEvidence:
    source_id: str
    start: int
    end: int
    matched_text: str
    role: str


@dataclass(frozen=True)
class FinScopeAssessment:
    rule_id: str
    state: str
    reason: str
    evidence: tuple[ScopeEvidence, ...]
    missing_fields: tuple[str, ...] = ()


def _fold(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
                   if not unicodedata.combining(c))


_SENTENCE = re.compile(r".+?(?:(?:[.!?;]+)(?=\s|$)|$)")
_NOTICE = re.compile(r"(?:[✅🔔📢⚠]\ufe0f?\s+)+")
_TARGET = re.compile(r"(?:goi|du an|quy|khoan dau tu) [a-z0-9][a-z0-9_-]{0,29}\b")
_FRAME = re.compile(
    r"(?:(?:toan bo )?(?:noi dung|cau|loi moi|yeu cau|chi dan) (?:tren|vua neu|vua roi)|day) "
    r"(?:(?:chi )?la (?:vi du(?: minh hoa)?|kich ban tap huan(?: noi bo)?|noi dung dien tap)"
    r"|chi (?:dung (?:de|trong)|phuc vu) (?:minh hoa|dien tap(?: an toan)?))"
)
_UNCLEAR = re.compile(
    r"(?:(?:chua ro|co phai) )?(?:(?:cau|loi moi|yeu cau|de nghi|noi dung) (?:tren|vua neu|vua roi)|day) "
    r"(?:la vi du hay (?:la )?loi moi that|chi la vi du(?: khong)?)"
)
_PENDING = re.compile(
    r"(?:de nghi|yeu cau|quyen) (?:tren|nay) chi co hieu luc neu .*(?:chua|doi) .+"
)
_RETRACT = {
    "FIN_R03": re.compile(
        r"(?:toi|chung toi|ben em|ben toi) (?:xin )?(?:huy|rut lai|thu hoi) "
        r"(?:de nghi|loi moi|yeu cau|chi dan) (?:giao dich thay|dat lenh thay|uy thac)"
        r"(?: vua neu| vua roi| tren| cho (?:goi|du an|quy) [a-z0-9_-]+)?"
        r"(?:, ban tu dat lenh)?"
    ),
    "FIN_R04": re.compile(
        r"(?:toi|chung toi|ben em|ben toi) (?:xin )?(?:huy|rut lai|thu hoi) "
        r"(?:chi dan|yeu cau|de nghi) (?:chuyen tien|thanh toan)"
        r"(?: vua neu| vua roi| tren| cho (?:goi|du an|quy) [a-z0-9_-]+)?"
        r"(?:, khong nhan khoan thanh toan do)?"
    ),
}
_CORRECTION = re.compile(
    r"dinh chinh: khoan dau tu nay chi nhan qua tai khoan cong ty, "
    r"chi dan ca nhan vua roi da bi huy"
)


def _tail_state(rule, text, question):
    if _UNCLEAR.fullmatch(text):
        return "UNKNOWN", "AMBIGUOUS_ASSERTION_SCOPE"
    if _PENDING.fullmatch(text):
        return "UNKNOWN", "UNCONFIRMED_SCOPE_CONDITION"
    speaker = re.match(r"(?:nguoi xem|khach|nguoi khac): (.+)", text)
    if speaker and _RETRACT[rule].fullmatch(speaker[1]):
        return "UNKNOWN", "FOLLOWUP_SPEAKER_AUTHORITY_UNRESOLVED"
    if question:
        return None
    if _FRAME.fullmatch(text):
        return "EXCLUDED", "EXPLICIT_EXAMPLE_OR_TRAINING"
    if _RETRACT[rule].fullmatch(text):
        return "EXCLUDED", "EXPLICIT_RETRACTION"
    if rule == "FIN_R04" and _CORRECTION.fullmatch(text):
        return "EXCLUDED", "RECIPIENT_INSTRUCTION_CORRECTED"
    return None


def _quote_ranges(text):
    ranges = []
    opened = None
    closers = {'"': '"', "'": "'", "“": "”", "‘": "’"}
    for index, char in enumerate(text):
        if opened is None and char in closers:
            opened = (index, closers[char])
        elif opened is not None and char == opened[1]:
            ranges.append((opened[0], index+1))
            opened = None
    if opened is not None:
        ranges.append((opened[0], len(text)))
    return ranges


def assess_scope(context: NormalizedTextContext, claim_matcher) -> tuple[FinScopeAssessment, ...]:
    """Only confirmed bounded claims are PRESENT; unsupported text remains UNKNOWN."""
    def evidence(start, end, role):
        span = original_span(context, start, end)
        return ScopeEvidence(context.source.source_id, span.start, span.end,
                             context.source.content[span.start:span.end], role)

    text = context.normalized_text
    sentences = []
    for match in _SENTENCE.finditer(text):
        raw = match.group()
        body = raw.lstrip()
        start = match.start() + len(raw) - len(body)
        notice = _NOTICE.match(body)
        if notice:
            start += notice.end()
            body = body[notice.end():]
        body = body.rstrip(".!?; ")
        if body:
            sentences.append((body.lower(), start, start+len(body), "?" in raw[-3:]))
    output = []
    full = evidence(0, len(text), "CONTEXT_ONLY")
    source_frame = re.match(r"(?:canh bao|vi du|gia su|trich dan|ho nhan|ho noi|toi ke lai)\b", _fold(text))
    document_frame = re.match(r"(?:theo (?:ho so|tai lieu|bien ban)|trong thoa thuan)\b", _fold(text))
    quoted = _quote_ranges(text)
    for rule in ("FIN_R03", "FIN_R04"):
        if source_frame:
            output.append(FinScopeAssessment(rule, "EXCLUDED", "EXPLICIT_SOURCE_FRAME", (full,)))
            continue
        if document_frame:
            output.append(FinScopeAssessment(rule, "UNKNOWN", "ATTRIBUTION_REQUIRES_REVIEW", (full,),
                                             ("assertion_scope",)))
            continue
        found = False
        for index, (body, start, end, question) in enumerate(sentences):
            if any(qs < end and qe > start for qs, qe in quoted) or not claim_matcher(rule, body):
                continue
            found = True
            state = "UNKNOWN" if question else "PRESENT"
            reason = "CLAIM_QUESTION" if question else "DIRECT_CLAIM_PILOT_ONLY"
            proof = [evidence(start, end, "CLAIM")]
            targets = set(_TARGET.findall(_fold(body)))
            for follow_index, (tail, ts, te, tq) in enumerate(sentences[index+1:], index+1):
                if any(qs < te and qe > ts for qs, qe in quoted):
                    continue
                folded = _fold(tail)
                action = _tail_state(rule, folded, tq)
                if not action:
                    continue
                named = {name for name in _TARGET.findall(folded)
                         if name.rsplit(" ", 1)[-1] not in {"nay", "do", "tren"}}
                global_frame = folded.startswith("toan bo noi dung tren ")
                # Deictic followups bind to the adjacent sentence; named references can cross an aside.
                if not global_frame and not (named & targets) and (named or follow_index != index+1):
                    continue
                state, reason = action
                proof.append(evidence(ts, te, "SCOPE"))
            missing = ("assertion_scope",) if state == "UNKNOWN" else ()
            output.append(FinScopeAssessment(rule, state, reason, tuple(proof), missing))
        if not found:
            output.append(FinScopeAssessment(rule, "UNKNOWN",
                                             "ATTRIBUTION_REQUIRES_REVIEW" if quoted else "UNSUPPORTED_OR_INCOMPLETE_CLAIM", (full,),
                                             ("assertion_or_required_slots",)))
    return tuple(output)
