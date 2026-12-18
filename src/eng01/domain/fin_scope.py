"""Conservative speech-scope assessments for FIN03/04 pilot claims."""
from dataclasses import dataclass
import re
import unicodedata

from eng01.contracts import NormalizedTextContext
from .normalization import original_span
from .fin_investment_grammar import TARGET, match_header_recipient_claim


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
    targets: tuple[str, ...] = ()


def _clean_accented(text):
    cleaned = "".join(c for c in unicodedata.normalize("NFC", text.lower()) if unicodedata.category(c) != "Cf")
    return " ".join(cleaned.split())


def _fold(text):
    cleaned = "".join(
        c for c in unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
        if not unicodedata.combining(c) and unicodedata.category(c) != "Cf"
    )
    return " ".join(cleaned.split())


_SENTENCE = re.compile(r".+?(?:(?:[.!?;]+)(?=\s|$)|$)")
_NOTICE = re.compile(r"(?:[✅🔔📢⚠]\ufe0f?\s+)+")
_FRAME = re.compile(
    r"(?:(?:toan bo )?(?:noi dung|cau|loi moi|yeu cau|chi dan) (?:tren|vua neu|vua roi)|day) "
    r"(?:(?:chi )?la (?:vi du(?: minh hoa)?|kich ban tap huan(?: noi bo)?|noi dung dien tap)"
    r"|chi (?:dung (?:de|trong)|phuc vu) (?:minh hoa|tap huan(?: noi bo)?|dien tap(?: an toan)?))"
)
_UNCLEAR = re.compile(
    r"(?:(?:chua ro|co phai) )?(?:(?:cau|loi moi|yeu cau|de nghi|noi dung) (?:tren|vua neu|vua roi)|day) "
    r"(?:la vi du hay (?:la )?loi moi that|chi la vi du(?: khong)?)"
)
_PENDING = re.compile(
    r"(?:de nghi|yeu cau|quyen) (?:tren|nay|vua neu|vua roi) "
    r"(?:chi co hieu luc neu .*(?:chua|cho doi) .+|(?:van |dang )?(?:chua (?:co hieu luc|duoc (?:phe )?duyet|duoc xac nhan|duoc thong qua|chinh thuc)|cho (?:phe )?duyet|doi xac nhan))"
)
_RETRACT = {
    "FIN_R03": re.compile(
        r"(?:toi|chung toi|ben em|ben toi) (?:xin )?(?:huy|rut lai|thu hoi) "
        r"(?:de nghi|loi moi|yeu cau|chi dan) (?:giao dich thay|dat lenh thay|uy thac)"
        rf"(?: vua neu| vua roi| tren| cho (?P<target>{TARGET}))?"
        r"(?:, (?:ban|anh|chi) tu dat lenh)?"
    ),
    "FIN_R04": re.compile(
        r"(?:toi|chung toi|ben em|ben toi) (?:xin )?(?:huy|rut lai|thu hoi) "
        r"(?:chi dan|yeu cau|de nghi) (?:chuyen tien|thanh toan)"
        rf"(?: vua neu| vua roi| tren| cho (?P<target>{TARGET}))?"
        r"(?:, khong nhan khoan thanh toan do)?"
    ),
}
_PASSIVE = {
    rule: re.compile(
        rf"(?:de nghi|loi moi|yeu cau|chi dan) {action}"
        rf"(?: vua neu| vua roi| tren| cho (?P<target>{TARGET}))?"
        r" (?:da )?(?:duoc|bi) (?:(?:(?P<actor>[a-z][a-z ]{0,39}?) )?(?:huy|thu hoi)"
        r"|(?:huy|thu hoi) boi (?P<after_actor>[a-z][a-z ]{0,39}))"
    )
    for rule, action in {
        "FIN_R03": r"(?:giao dich thay|dat lenh thay|uy thac)",
        "FIN_R04": r"(?:chuyen tien|thanh toan)",
    }.items()
}
_CORRECTION = re.compile(
    r"dinh chinh: khoan dau tu nay chi nhan qua tai khoan cong ty, "
    r"chi dan ca nhan vua roi da bi huy"
)


def _tail_state(rule, text, question, claim_speaker=None, tail_speaker=None):
    if tail_speaker is not None and tail_speaker != claim_speaker:
        inner = _RETRACT[rule].fullmatch(text) or _PASSIVE[rule].fullmatch(text)
        if inner:
            refs = {inner["target"]} if inner["target"] else set()
            return "UNKNOWN", "FOLLOWUP_SPEAKER_AUTHORITY_UNRESOLVED", refs
    passive = _PASSIVE[rule].fullmatch(text)
    if passive:
        refs = {passive["target"]} if passive["target"] else set()
        if question or (passive["actor"] or passive["after_actor"]) not in {"toi", "chung toi", "ben em", "ben toi"}:
            return "UNKNOWN", "PASSIVE_RETRACTION_AUTHORITY_OR_SCOPE_UNRESOLVED", refs
        return "EXCLUDED", "EXPLICIT_PASSIVE_RETRACTION", refs
    if _UNCLEAR.fullmatch(text):
        return "UNKNOWN", "AMBIGUOUS_ASSERTION_SCOPE", set()
    if _PENDING.fullmatch(text):
        return "UNKNOWN", "UNCONFIRMED_SCOPE_CONDITION", set()
    speaker = re.match(r"(?:nguoi xem|khach|nguoi khac): (.+)", text)
    if speaker:
        inner = _RETRACT[rule].fullmatch(speaker[1]) or _PASSIVE[rule].fullmatch(speaker[1])
        if inner:
            refs = {inner["target"]} if inner["target"] else set()
            return "UNKNOWN", "FOLLOWUP_SPEAKER_AUTHORITY_UNRESOLVED", refs
    if question:
        return None
    if _FRAME.fullmatch(text):
        return "EXCLUDED", "EXPLICIT_EXAMPLE_OR_TRAINING", set()
    active = _RETRACT[rule].fullmatch(text)
    if active:
        return "EXCLUDED", "EXPLICIT_RETRACTION", {active["target"]} if active["target"] else set()
    if rule == "FIN_R04" and _CORRECTION.fullmatch(text):
        return "EXCLUDED", "RECIPIENT_INSTRUCTION_CORRECTED", set()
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


_NON_SPEAKER_EXACT = {"dinh chinh", "canh bao", "vi du", "gia su", "trich dan", "luu y"}
_NON_SPEAKER_PREFIXES = (
    "vi du", "minh hoa", "tap huan", "dien tap", "canh bao", "gia su", "trich dan", "dinh chinh", "luu y",
    "neu ", "khi ", "truong hop", "dieu kien", "thong tin", "ghi chu", "huong dan", "tom tat", "ket luan",
    "pham vi", "muc ", "phan ", "buoc ", "theo ", "trong ", "ho noi", "ho nhan", "toi ke lai", "kich ban",
    "noi dung", "tin nhan", "van ban", "tai lieu", "ho so", "bien ban", "chuong trinh", "cau ", "doan ",
)
_NON_PROVIDER_SPEAKER_RE = re.compile(
    r"^(?:khach(?: hang)?|nha dau tu|nguoi (?:xem|mua|hoi|nghe|dan|dung)|hoc vien|thanh vien)(?:\s+[a-z0-9]+)*$"
)
_ADDITIVE_LEAD = re.compile(r"(?:ngoai ra|hon nua|dong thoi|ben canh do),")
_CONCESSIVE_LEAD = re.compile(r"du [a-z0-9 ]{2,40},")
_EXAMPLE_CUE = re.compile(r"\b(?:vi du|minh hoa|tap huan|dien tap|dao tao|gia su|trich dan|kich ban|mau cau|mo phong|thuc hanh|bai tap)\b")
_REPORTED_CUE = re.compile(r"\b(?:canh bao|ho nhan|ho noi|toi ke lai|nguoi khac noi|trich lai|duoc trich|tin nhan duoc trich|loi ke)\b")
_DOCUMENT_CUE = re.compile(r"\b(?:theo ho so|theo tai lieu|theo bien ban|trong thoa thuan)\b")
_UNCONFIRMED_ACCENTED = re.compile(r"\b(?:chưa|đợi|chờ|nếu|có thể)\b")
_UNCONFIRMED_FOLDED = re.compile(r"\b(?:chua|cho doi|neu|co the)\b")
_BLOCKED_CONCESSIVE_CUE = re.compile(r"\b(?:khong|huy|rut lai|thu hoi|dinh chinh)\b")
_CONDITIONAL_HEADER = re.compile(r"(?:neu|khi|truong hop) [a-z0-9 ]{2,40}")


def _is_speaker_label(label):
    if not re.fullmatch(r"[a-z][a-z0-9 ]{1,29}", label) or label in _NON_SPEAKER_EXACT:
        return False
    if _EXAMPLE_CUE.search(label) or _REPORTED_CUE.search(label) or _DOCUMENT_CUE.search(label):
        return False
    return not any(label.startswith(prefix) for prefix in _NON_SPEAKER_PREFIXES)


def _header_frame_split(body, start):
    colon = body.find(":")
    if 0 < colon <= 48 and colon + 1 < len(body) and body[colon + 1].isspace():
        label = _fold(body[:colon])
        rest = body[colon + 1 :].lstrip()
        next_start = start + len(body) - len(rest)
        if _EXAMPLE_CUE.search(label):
            return "EXCLUDED", "EXPLICIT_EXAMPLE_OR_TRAINING", rest, next_start
        if _REPORTED_CUE.search(label):
            return "EXCLUDED", "EXPLICIT_SOURCE_FRAME", rest, next_start
        if _DOCUMENT_CUE.search(label):
            return "UNKNOWN", "ATTRIBUTION_REQUIRES_REVIEW", rest, next_start
        if _CONDITIONAL_HEADER.fullmatch(label):
            return "UNKNOWN", "UNCONFIRMED_SCOPE_CONDITION", rest, next_start
    return None, None, body, start


def _strip_speaker(body, start):
    colon = body.find(":")
    if 0 < colon <= 30 and colon + 1 < len(body) and body[colon + 1].isspace():
        label = _fold(body[:colon])
        if _is_speaker_label(label):
            rest = body[colon + 1 :].lstrip()
            offset = len(body) - len(rest)
            return label, rest, start + offset
    return None, body, start


def _strip_clause_lead(body, start):
    comma = body.find(",")
    if 0 < comma <= 48:
        lead = _fold(body[: comma + 1])
        rest = body[comma + 1 :].lstrip()
        offset = len(body) - len(rest)
        if _ADDITIVE_LEAD.fullmatch(lead) or lead == "khong nhan qua tai khoan cong ty,":
            return None, None, rest, start + offset
        if _CONCESSIVE_LEAD.fullmatch(lead):
            inner = lead[:-1]
            inner_accented = _clean_accented(body[:comma])
            if _EXAMPLE_CUE.search(inner):
                return "EXCLUDED", "EXPLICIT_EXAMPLE_OR_TRAINING", rest, start + offset
            if _UNCONFIRMED_ACCENTED.search(inner_accented) or _UNCONFIRMED_FOLDED.search(inner):
                return "UNKNOWN", "UNCONFIRMED_SCOPE_CONDITION", rest, start + offset
            if _BLOCKED_CONCESSIVE_CUE.search(inner):
                return None, None, body, start
            return None, None, rest, start + offset
    return None, None, body, start


@dataclass(frozen=True)
class _ParsedSentence:
    claim_body: str
    claim_start: int
    end: int
    question: bool
    speaker: str | None
    unprefixed: str
    unprefixed_start: int
    orig_start: int
    lead_state: str | None
    lead_reason: str | None


def _parse_sentences(text: str) -> tuple[_ParsedSentence, ...]:
    sentences: list[_ParsedSentence] = []
    active_speaker = None
    for match in _SENTENCE.finditer(text):
        raw = match.group()
        body = raw.lstrip()
        start = match.start() + len(raw) - len(body)
        notice = _NOTICE.match(body)
        if notice:
            start += notice.end()
            body = body[notice.end():]
        body = body.rstrip(".!?; ")
        if not body:
            continue
        orig_start = start
        lead_state, lead_reason, unprefixed, unprefixed_start = _header_frame_split(body, start)
        speaker = None
        if lead_state is None:
            speaker, unprefixed, unprefixed_start = _strip_speaker(body, start)
            if speaker is not None:
                active_speaker = speaker
        effective_speaker = speaker if speaker is not None else active_speaker
        if lead_state is None:
            lead_state, lead_reason, claim_body, claim_start = _strip_clause_lead(unprefixed, unprefixed_start)
        else:
            claim_body, claim_start = unprefixed, unprefixed_start
        sentences.append(_ParsedSentence(
            claim_body=claim_body.lower(),
            claim_start=claim_start,
            end=start + len(body),
            question="?" in raw[-3:],
            speaker=effective_speaker,
            unprefixed=unprefixed.lower(),
            unprefixed_start=unprefixed_start,
            orig_start=orig_start,
            lead_state=lead_state,
            lead_reason=lead_reason,
        ))
    return tuple(sentences)


def _overlaps_quote(start: int, end: int, quoted: list[tuple[int, int]]) -> bool:
    return any(qs < end and qe > start for qs, qe in quoted)


def _is_non_provider_speaker(speaker: str | None) -> bool:
    return bool(speaker and _NON_PROVIDER_SPEAKER_RE.fullmatch(speaker))


def _resolve_followups(rule, sentences, index, claim_speaker, targets, quoted, evidence, state, reason, proof):
    for follow_index, tail_sent in enumerate(sentences[index + 1 :], index + 1):
        if _overlaps_quote(tail_sent.unprefixed_start, tail_sent.end, quoted):
            continue
        if tail_sent.lead_state == "EXCLUDED":
            # Example/training/quoted follow-ups do not retract an authoritative claim.
            continue
        folded = _fold(tail_sent.unprefixed)
        action = _tail_state(rule, folded, tail_sent.question, claim_speaker=claim_speaker, tail_speaker=tail_sent.speaker)
        if not action:
            continue
        named = action[2]
        global_frame = folded.startswith("toan bo noi dung tren ")
        # Deictic followups bind to the adjacent sentence; named references can cross an aside.
        if not global_frame and not (named & targets) and (named or follow_index != index + 1):
            continue
        if tail_sent.lead_state == "UNKNOWN":
            state, reason = "UNKNOWN", tail_sent.lead_reason
            proof.append(evidence(tail_sent.orig_start, tail_sent.end, "SCOPE"))
            continue
        state, reason = action[:2]
        ev_start = tail_sent.orig_start if reason == "FOLLOWUP_SPEAKER_AUTHORITY_UNRESOLVED" else tail_sent.unprefixed_start
        proof.append(evidence(ev_start, tail_sent.end, "SCOPE"))
    return state, reason


def assess_scope(context: NormalizedTextContext, claim_matcher) -> tuple[FinScopeAssessment, ...]:
    """Only confirmed bounded claims are PRESENT; unsupported text remains UNKNOWN."""
    def evidence(start, end, role):
        span = original_span(context, start, end)
        return ScopeEvidence(context.source.source_id, span.start, span.end,
                             context.source.content[span.start:span.end], role)

    text = context.normalized_text
    sentences = _parse_sentences(text)
    output = []
    full = evidence(0, len(text), "CONTEXT_ONLY")
    source_frame = re.match(r"(?:canh bao|vi du|gia su|trich dan|ho nhan|ho noi|toi ke lai)\b", _fold(text))
    if not source_frame and sentences and sentences[0].speaker is not None:
        source_frame = re.match(r"(?:canh bao|vi du|gia su|trich dan|ho nhan|ho noi|toi ke lai)\b", _fold(sentences[0].unprefixed))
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
        for index, sent in enumerate(sentences):
            if _overlaps_quote(sent.claim_start, sent.end, quoted):
                continue
            prev_sent = sentences[index - 1]
            previous = prev_sent if index and prev_sent.speaker == sent.speaker and prev_sent.lead_state is None else None
            claim = claim_matcher(rule, _fold(sent.claim_body), _fold(previous.claim_body) if previous else None)
            header_bound = False
            if claim is None and rule == "FIN_R04" and index in (1, 2):
                heading = sentences[0]
                between = sentences[1:index]
                coherent = (heading.speaker == sent.speaker and not heading.question
                            and heading.lead_state is None
                            and not _overlaps_quote(heading.claim_start, heading.end, quoted)
                            and all(x.speaker == sent.speaker and not x.question
                                    and x.lead_state is None
                                    and not _overlaps_quote(x.claim_start,x.end,quoted)
                                    and re.fullmatch(r"toi dai dien cong ty [a-z0-9 ]{1,60}",_fold(x.claim_body))
                                    and not re.search(r"\b(?:cho|goi|quy|khoan|yeu cau|phai|chuyen|nop|nap)\b",_fold(x.claim_body)[len("toi dai dien cong ty "):])
                                    for x in between)
                            and sum(bool(re.fullmatch(rf"{TARGET}, yeu cau [a-z0-9_-]+",_fold(x.claim_body)))
                                    for x in sentences) == 1)
                if coherent:
                    claim = match_header_recipient_claim(_fold(sent.claim_body),_fold(heading.claim_body))
                    header_bound = claim is not None
            if claim is None:
                continue
            claim_start = sentences[0].claim_start if header_bound else sent.claim_start
            if claim.uses_previous:
                if previous.question or _overlaps_quote(previous.claim_start, previous.end, quoted):
                    continue
                claim_start = previous.claim_start
            found = True
            if sent.lead_state is not None:
                missing = ("assertion_scope",) if sent.lead_state == "UNKNOWN" else ()
                output.append(FinScopeAssessment(
                    rule, sent.lead_state, sent.lead_reason, (evidence(sent.orig_start, sent.end, "CLAIM"),), missing, claim.targets
                ))
                continue
            if _is_non_provider_speaker(sent.speaker):
                output.append(FinScopeAssessment(
                    rule, "UNKNOWN", "SPEAKER_ROLE_NOT_PROVIDER",
                    (evidence(sent.orig_start, sent.end, "CLAIM"),), ("assertion_scope",), claim.targets
                ))
                continue
            state = "UNKNOWN" if sent.question else "PRESENT"
            reason = ("CLAIM_QUESTION" if sent.question else
                      "EXPLICIT_ADJACENT_LINK_PILOT_ONLY" if claim.uses_previous else "DIRECT_CLAIM_PILOT_ONLY")
            proof = [evidence(claim_start, sent.end, "CLAIM")]
            state, reason = _resolve_followups(
                rule, sentences, index, sent.speaker, set(claim.targets), quoted, evidence, state, reason, proof
            )
            missing = ("assertion_scope",) if state == "UNKNOWN" else ()
            output.append(FinScopeAssessment(rule, state, reason, tuple(proof), missing, claim.targets))
        if not found:
            output.append(FinScopeAssessment(rule, "UNKNOWN",
                                             "ATTRIBUTION_REQUIRES_REVIEW" if quoted else "UNSUPPORTED_OR_INCOMPLETE_CLAIM", (full,),
                                             ("assertion_or_required_slots",)))
    return tuple(output)
