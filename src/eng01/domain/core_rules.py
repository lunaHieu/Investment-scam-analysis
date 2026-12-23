"""Pure v0.3 domain evaluation for FIN_R05, OBS_R01, OBS_R04, REL_R01, REL_R04, CTX_R07, C01, C02."""
from collections.abc import Mapping
from dataclasses import dataclass, field
from hashlib import sha256
import re
import unicodedata

from eng01.contracts import CaseInput, CaseMessage, CaseSource, EvidenceRef, RiskLevel

from .fin_candidates import assess_fin_scope
from .normalization import normalize_text, original_span


def _fold(text: str) -> str:
    cleaned = "".join(
        c for c in unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
        if not unicodedata.combining(c) and unicodedata.category(c) != "Cf"
    )
    return " ".join(cleaned.split())


_INVESTMENT_CONTEXT_RE = re.compile(
    r"\b(?:dau tu|goi|du an|quy|khoan|von|lai suat|rut von|rut tien|mo khoa|giai ngan|lenh rut|phi|thue|so du)\b"
)
_TARGET_RE = re.compile(
    r"\b(?P<target>(?:goi|du an|quy|khoan dau tu)\s+[a-z0-9][a-z0-9_-]{0,29})\b"
)
_PROMOTER_ROLE_RE = re.compile(
    r"\b(?:chuyen vien(?: tu van)?|tu van vien|ho tro vien|dai dien|ben moi)\b"
)
_CLIENT_SPEAKER_RE = re.compile(r"\b(?:khach hang|nha dau tu|nguoi tham gia)\b")
_WITHDRAW_RE = re.compile(r"\b(?:rut von|rut tien|lenh rut|giai ngan|mo khoa)\b")
_NO_EXTRA_FEE_RE = re.compile(
    r"\b(?:khong mat them phi ngoai|khong can nop them|mien phi rut|khong thu them phi)\b"
)
_BLOCK_RE = re.compile(
    r"\b(?:bi giu|bi chan|tiep tuc bi chan|tam giu|chua duoc rut|chua duoc giai ngan)\b"
)
_EXTERNAL_PAY_RE = re.compile(
    r"\b(?:nop them|dong them|chuyen them|chuyen rieng|tu ngoai so du|ngoai so du)\b"
)
_MANDATORY_PAY_LINK_RE = re.compile(
    r"\b(?:phai nop|can nop|yeu cau nop|moi duoc rut|moi duoc giai ngan|de mo khoa|chi khi .* nop)\b"
)
_VOLUNTARY_TOPUP_RE = re.compile(
    r"\b(?:de dau tu them|nap them von|mua them goi|tang von tu nguyen|dau tu them)\b"
)
_OBLIGATION_RE = re.compile(
    r"\b(?P<obligation>phi mo khoa|phi xac minh|phi xu ly|phi bao tri|thue thu nhap|thue|dat coc|nop bu)\b"
)
_DEDUCTED_RE = re.compile(
    r"\b(?:tru thang vao so du|tru vao so du|khau tru|khong (?:he )?(?:can (?:phai )?|phai |yeu cau )(?:nop|dong|chuyen) them)\b"
)
_OPTIONAL_FEE_RE = re.compile(
    r"\b(?:tuy chon|tu chon|khong bat buoc|rut thuong van mien phi)\b"
)
_DESTINATION_RE = re.compile(r"\b(?:tai khoan|stk)\s*[:#]?\s*([0-9]{6,24})\b")
_REMINDER_RE = re.compile(
    r"\b(?:nhac lai|van cho ban nop|da bao truoc do|hoa don cu)\b"
)
_INSTALLMENT_RE = re.compile(
    r"\b(?:dot\s*\d+|chia dot|da thoa thuan)\b"
)
_RETRACT_RE = re.compile(
    r"\b(?:rut lai yeu cau|huy yeu cau|thu hoi yeu cau|khong can nop phi|da duoc huy bo)\b"
)
_IMMEDIATE_RE = re.compile(
    r"\b(?:ngay hom nay|ngay lap tuc|lap tuc|gap|ngay)\b"
)
_FEE_MENTION_RE = re.compile(r"\b(?:xu ly phi|phi mo khoa|phi xac minh|phi|thue)\b")


@dataclass(frozen=True)
class CoreTargetEvaluation:
    target_id: str
    matched_rules: tuple[str, ...]
    matched_combinations: tuple[str, ...]
    score: int
    rb_level: RiskLevel
    evidence: tuple[EvidenceRef, ...]
    missing_facts: tuple[str, ...]
    has_immediate_payment: bool
    has_unresolved_withdrawal_request: bool
    is_complete: bool
    obligations: tuple[str, ...]
    retracted: bool
    has_positive_exclusion_basis: bool = False
    has_explicit_target: bool = True
    destination_keys: tuple[str, ...] = ()
    payment_evidence_ids: tuple[str, ...] = ()
    # Structured external locators retain their source provenance for offline adapters.
    reference_facts: tuple[tuple[str, str, str, tuple[str, ...]], ...] = ()
    # Private session context for adapters only. Always self-declared.
    reported_answers: tuple[tuple[str, str], ...] = field(default=(), repr=False)
    input_evidence: tuple[EvidenceRef, ...] = field(default=(), compare=False)


@dataclass(frozen=True)
class CoreCaseEvaluation:
    case_id: str
    in_scope: bool
    extraction_ok: bool
    targets: tuple[CoreTargetEvaluation, ...]
    case_score: int
    case_level: RiskLevel | None


def _infer_role(speaker: str | None, message_id: str, speaker_roles: Mapping[str, str] | None) -> str:
    if speaker_roles:
        if message_id in speaker_roles:
            return speaker_roles[message_id]
        if speaker and speaker in speaker_roles:
            return speaker_roles[speaker]
    if speaker:
        folded = _fold(speaker)
        if _CLIENT_SPEAKER_RE.search(folded):
            return "CLIENT"
        if _PROMOTER_ROLE_RE.search(folded):
            return "PROMOTER"
    return "UNKNOWN"


def _speaker_identity(speaker: str | None, message_id: str, role: str) -> str:
    if speaker and speaker.strip():
        return _identity(speaker)
    return f"{role}:{message_id}"


def _extract_target_id(raw_text: str, folded_text: str) -> tuple[str, bool]:
    match = _TARGET_RE.search(folded_text)
    if not match:
        return "DEFAULT_TARGET", False
    # Map just the matched tokens. Punctuation adjoining a token is not its identity.
    token = re.compile(r"[\w-]+")
    index = sum(1 for _ in token.finditer(folded_text, 0, match.start()))
    raw = list(token.finditer(unicodedata.normalize("NFC", raw_text)))
    count = len(match.group().split())
    candidate = " ".join(m.group() for m in raw[index:index + count])
    if candidate.split() and candidate.split()[0].casefold() in ("gọi","quỷ"):
        return "DEFAULT_TARGET", False
    if _fold(candidate) == match.group():
        return candidate, True
    return match.group(), True


def _identity(value: str) -> str:
    return unicodedata.normalize("NFC", " ".join(value.split()).casefold())


def _action_units(text: str):
    changes = list(re.finditer(r"\b(?:và|còn|nhưng|với)\s+(?=(?:gói|quỹ|dự án|khoản đầu tư)\s+[\w-]+)", text, re.IGNORECASE))
    if changes:
        previous = 0
        for boundary in changes:
            for left, right in _action_units(text[previous:boundary.start()]):
                yield previous + left, previous + right
            previous = boundary.end()
        for left, right in _action_units(text[previous:]):
            yield previous + left, previous + right
        return
    """Keep a withdrawal block and its payment condition together, never a later exception."""
    boundaries = [0]
    for separator in re.finditer(
        r"(?<=[.!?;])\s+|,\s+(?=(?:nhưng|còn|riêng)\b)|(?:,\s*|\s+và\s+)(?=(?:phí|thuế)\b)",
        text, re.I,
    ):
        if not separator.group().isspace() and re.match(r"(?:phí|thuế)\b", text[separator.end():], re.I):
            left = _fold(text[boundaries[-1]:separator.start()])
            right = _fold(re.split(r"[.!?;,]", text[separator.end():], maxsplit=1)[0])
            # Coordinated charges share one payment condition unless the next charge
            # has its own terms. Do not cut the common deadline off the first item.
            if not _EXTERNAL_PAY_RE.search(left) or not (
                _OPTIONAL_FEE_RE.search(right) or _DEDUCTED_RE.search(right)
                or _VOLUNTARY_TOPUP_RE.search(right) or re.search(r"\b(?:phai|can|yeu cau) nop\b", right)
            ):
                continue
        boundaries.append(separator.end())
    boundaries.append(len(text))
    pending = None
    for start, stop in zip(boundaries, boundaries[1:]):
        part = text[start:stop].rstrip()
        if not part:
            continue
        folded = _fold(part)
        if pending is not None:
            prior, prior_end = pending
            head = _fold(text[prior:prior_end])
            a, b = _TARGET_RE.search(head), _TARGET_RE.search(folded)
            if (_EXTERNAL_PAY_RE.search(folded) and _MANDATORY_PAY_LINK_RE.search(folded)
                    and (not a or not b or a.group() == b.group())):
                yield prior, start + len(part)
                pending = None
                continue
            yield pending
            pending = None
        interval = (start, start + len(part))
        if _BLOCK_RE.search(folded) and not _EXTERNAL_PAY_RE.search(folded):
            pending = interval
        else:
            yield interval
    if pending is not None:
        yield pending


def _asserted_counterclaim(text: str) -> bool:
    """Do not turn examples/questions/quoted or modal text into counterevidence.

    A later instruction does not erase an earlier asserted condition: this check
    is applied to the current action unit, never by scanning subsequent units.
    """
    folded = _fold(text).strip()
    if re.search(r'[?？"“”«»]', text):
        return False
    if re.match(r"(?:vi du|gia su|neu|trich dan|canh bao)\b", folded):
        return False
    return not re.search(r"\b(?:co the|co le|chua ro|gia dinh)\b", folded)


def _requires_immediate_payment(text: str) -> bool:
    # “ngày” (day) and “ngay” (now) collapse to the same token under accent folding.
    raw = unicodedata.normalize("NFC", text.casefold())
    folded = _fold(re.sub(r"\bngày\b", "date", raw))
    if re.search(r"\b(?:ngay khi|khi den han|sau \d+ (?:date|ngay|tuan|thang)|khong (?:can )?gap)\b", folded):
        return False
    return bool(_IMMEDIATE_RE.search(folded))


def _precedes(first, second, times):
    if first >= second:
        return False
    # An ordered transcript supplies turn order when no explicit dates are given.
    if not times or any(times[i].precision == "UNKNOWN" for i in (first, second)):
        return True
    a, b = times[first], times[second]
    if a.at and b.at:
        return a.at < b.at
    return (a.on_date or a.at.date()) < (b.on_date or b.at.date())


def _retract(events, speaker_key, folded, turn, times):
    """Only a uniquely identified obligation of the original issuer may be withdrawn."""
    # An established withdrawal requires an assertion, not just a cancellation verb.
    verb = _RETRACT_RE.search(folded)
    before = folded[:verb.start()]
    if (re.search(r"\b(?:khong|chua|se|co the|dung|de nghi|yeu cau|mong|muon|dinh|vi du|gia su|trich dan)\b", before)
            or re.search(r"\b(?<!vua )neu\b|[?“”\x22]", folded)):
        return False
    named = {m.group() for m in _OBLIGATION_RE.finditer(folded)}
    generic_fee = re.search(r"\bphi(?:\s+(?:cho|goi|quy|du an|khoan dau tu)\b|[.,;!]|$)", folded)
    candidates = [
        e for e in events if e["active"] and e["speaker"] == speaker_key and e["side"] == "PROMOTER"
        and e["direct"]
        and (e["obligation"] in named or (not named and generic_fee and e["obligation"].startswith("phi ")))
    ]
    if len({e["obligation"] for e in candidates}) != 1 or len(named) > 1:
        return False
    if not all(_precedes(e["turn"], turn, times) for e in candidates):
        return False
    for event in candidates:
        event["active"] = False
    return True


def _add_evidence(bucket: dict, ev_ref: EvidenceRef) -> None:
    key = (ev_ref.source_id, ev_ref.start, ev_ref.end)
    if key not in bucket["evidence_keys"]:
        bucket["evidence_keys"].add(key)
        bucket["evidence"].append(ev_ref)


def evaluate_core_case(
    case: CaseInput,
    *,
    speaker_roles: Mapping[str, str] | None = None,
    message_target_hints: Mapping[str, str] | None = None,
    prefix_count: int | None = None,
    out_of_scope: bool = False,
    extraction_error: bool = False,
) -> CoreCaseEvaluation:
    """Evaluate a CaseInput (or prefix) deterministically without looking at future turns."""
    if extraction_error:
        return CoreCaseEvaluation(
            case_id=case.case_id,
            in_scope=not out_of_scope,
            extraction_ok=False,
            targets=(),
            case_score=0,
            case_level=None,
        )
    if out_of_scope:
        return CoreCaseEvaluation(
            case_id=case.case_id,
            in_scope=False,
            extraction_ok=True,
            targets=(),
            case_score=0,
            case_level=None,
        )

    sources_by_id: dict[str, CaseSource] = {cs.source.source_id: cs for cs in case.sources}
    if case.messages:
        messages: list[CaseMessage] = list(case.messages[:prefix_count] if prefix_count is not None else case.messages)
        ordered_items = [
            (m.message_id, sources_by_id[m.source_id], m.speaker)
            for m in messages
            if m.source_id in sources_by_id
        ]
    else:
        raw_sources = list(case.sources[:prefix_count] if prefix_count is not None else case.sources)
        ordered_items = [(f"msg_{cs.source.source_id}", cs, None) for cs in raw_sources]

    times = [m.occurred for m in case.messages]
    per_target: dict[str, dict] = {}
    names = {}
    any_investment_context = False

    def _bucket(tid: str, explicit_target: bool) -> dict:
        if tid not in per_target:
            per_target[tid] = {
                "rules": set(),
                "evidence": [],
                "input_evidence": [],
                "evidence_keys": set(),
                "missing": set(),
                "no_fee": {},
                "fin_r05_events": [],
                "unresolved_request": False,
                "complete": True,
                "positive_exclusion": False,
                "explicit_target": explicit_target,
            }
        return per_target[tid]

    for turn_idx, (msg_id, case_source, speaker) in enumerate(ordered_items):
        if case_source.source.kind != "TEXT":
            continue
        ctx = normalize_text(case_source.source)
        folded = _fold(ctx.normalized_text)
        if _INVESTMENT_CONTEXT_RE.search(folded):
            any_investment_context = True

        role = _infer_role(speaker, msg_id, speaker_roles)
        speaker_key = _speaker_identity(speaker, msg_id, role)
        direct = case_source.provenance == "USER_PROVIDED"
        scope_assessments = assess_fin_scope(ctx)
        current = (message_target_hints or {}).get(msg_id)
        for start, end in _action_units(ctx.normalized_text):
            part = ctx.normalized_text[start:end]
            folded = _fold(part)
            target_id, explicit_target = _extract_target_id(part, folded)
            if explicit_target:
                current = target_id
            elif current:
                target_id, explicit_target = current, current != "DEFAULT_TARGET"
            target_id = names.setdefault(_identity(target_id), target_id)
            span = original_span(ctx, start, end)
            ev_ref = EvidenceRef(
                evidence_id=f"ev_{case_source.source.source_id}:{span.start}:{span.end}",
                source_id=case_source.source.source_id,
                start=span.start,
                end=span.end,
                role=role,
                provenance=case_source.provenance,
            )

            financial_content = bool(
                _INVESTMENT_CONTEXT_RE.search(folded)
                or _RETRACT_RE.search(folded)
                or _EXTERNAL_PAY_RE.search(folded)
                or re.search(r"\b(?:cam ket|bao lo|bao toan|loi nhuan|chuyen tien|nap tien|nop tien|tai khoan|co tuc|co phieu|chung chi)\b", folded)
            )
            if target_id == "DEFAULT_TARGET" and not financial_content:
                continue
            bucket = _bucket(target_id, explicit_target)
            bucket["input_evidence"].append(ev_ref)
            if _PROMOTER_ROLE_RE.search(folded):
                bucket["rules"].add("OBS_R04")

            # Per-obligation authorized retraction vs unauthorized retraction
            if _RETRACT_RE.search(folded):
                _add_evidence(bucket, ev_ref)
                if not direct and any(e["active"] for e in bucket["fin_r05_events"]):
                    bucket["missing"].add("source")
                    bucket["complete"] = False
                if (role == "PROMOTER" and explicit_target and case_source.provenance == "USER_PROVIDED"
                        and _retract(bucket["fin_r05_events"], speaker_key, folded, turn_idx, times)):
                    bucket["positive_exclusion"] = True
                continue

            if _BLOCK_RE.search(folded) and not _EXTERNAL_PAY_RE.search(folded):
                bucket["unresolved_request"] = True
                bucket["complete"] = False
                bucket["missing"].add("fee")
                _add_evidence(bucket, ev_ref)

            # An explicit no-payment term may itself contain the payment verb.
            no_extra = _NO_EXTRA_FEE_RE.search(folded)
            if (_WITHDRAW_RE.search(folded) and not _BLOCK_RE.search(folded)
                    and not _OPTIONAL_FEE_RE.search(folded)
                    and (no_extra or not (_EXTERNAL_PAY_RE.search(folded) or _DEDUCTED_RE.search(folded)))):
                bucket["rules"].add("OBS_R01")
                _add_evidence(bucket, ev_ref)
                if direct and no_extra:
                    bucket["no_fee"].setdefault((role, speaker_key), turn_idx)

            # Check explicit exclusions for FIN_R05 (deducted, optional fee, voluntary top-up)
            if _DEDUCTED_RE.search(folded) or _OPTIONAL_FEE_RE.search(folded) or _VOLUNTARY_TOPUP_RE.search(folded):
                if not _asserted_counterclaim(part):
                    continue
                if not direct and _DEDUCTED_RE.search(folded) and any(e["active"] for e in bucket["fin_r05_events"]):
                    bucket["missing"].add("source")
                    bucket["complete"] = False
                if case_source.provenance == "USER_PROVIDED":
                    bucket["positive_exclusion"] = True
                _add_evidence(bucket, ev_ref)
                continue

            # Check scope exclusions from existing fin_scope
            if any(a.state in ("EXCLUDED", "RETRACTED") and a.evidence
                   and a.evidence[0].start < span.end and span.start < a.evidence[0].end
                   for a in scope_assessments):
                if case_source.provenance == "USER_PROVIDED":
                    bucket["positive_exclusion"] = True
                _add_evidence(bucket, ev_ref)
                continue

            # Check FIN_R05 vs CTX_R07
            has_withdraw_or_block = bool(_WITHDRAW_RE.search(folded) or _BLOCK_RE.search(folded))
            has_external = bool(_EXTERNAL_PAY_RE.search(folded))
            has_mandatory_link = bool(_MANDATORY_PAY_LINK_RE.search(folded))

            if has_withdraw_or_block and has_external and has_mandatory_link:
                is_reminder_or_installment = bool(_REMINDER_RE.search(folded) or _INSTALLMENT_RE.search(folded))
                immediate = _requires_immediate_payment(part)
                _add_evidence(bucket, ev_ref)
                if is_reminder_or_installment:
                    continue
                destination = _DESTINATION_RE.search(folded)
                obligations = dict.fromkeys(m.group() for m in _OBLIGATION_RE.finditer(folded))
                for obligation in obligations or ("unknown_obligation",):
                    sig = (speaker_key, role, obligation, folded, immediate)
                    previous = next((e for e in bucket["fin_r05_events"]
                                     if e["active"] and e["signature"] == sig), None)
                    if previous and (previous["direct"] or not direct):
                        continue
                    if previous:
                        # Supersede the weaker copy at the original's own turn, never backdate it.
                        previous["active"] = False
                    bucket["fin_r05_events"].append({
                        "direct": direct,
                        "evidence_id": ev_ref.evidence_id,
                        "destination": sha256(destination[1].encode()).hexdigest()[:16] if destination else None,
                        "signature": sig,
                        "turn": turn_idx,
                        "side": role,
                        "speaker": speaker_key,
                        "obligation": obligation,
                        "has_block": bool(_BLOCK_RE.search(folded)),
                        "immediate": immediate,
                        "active": True,
                    })

            elif (
                has_withdraw_or_block
                and _FEE_MENTION_RE.search(folded)
                and not (has_external and has_mandatory_link)
                and not _NO_EXTRA_FEE_RE.search(folded)
            ):
                bucket["rules"].add("CTX_R07")
                bucket["missing"].add("fee")
                bucket["unresolved_request"] = True
                bucket["complete"] = False
                _add_evidence(bucket, ev_ref)

    if not any_investment_context:
        return CoreCaseEvaluation(
            case_id=case.case_id,
            in_scope=False,
            extraction_ok=True,
            targets=(),
            case_score=0,
            case_level=None,
        )

    target_evals: list[CoreTargetEvaluation] = []
    for target_id, bucket in per_target.items():
        rules = set(bucket["rules"])
        combos: set[str] = set()
        active_events = [e for e in bucket["fin_r05_events"] if e["active"]]

        if active_events:
            rules.add("FIN_R05")
            if not bucket["explicit_target"]:
                bucket["missing"].add("target")
            if any(not e["direct"] for e in active_events):
                bucket["missing"].add("source")
            if bucket["missing"]:
                bucket["complete"] = False

        # REL_R01 / C01: requires same party/speaker + prior no-fee OBS_R01 + active FIN_R05
        if bucket["explicit_target"] and any(
            e["side"] == "PROMOTER"
            and e["direct"]
            and _precedes(bucket["no_fee"].get((e["side"], e["speaker"]), e["turn"]), e["turn"], times)
            for e in active_events
        ):
            rules.add("REL_R01")
            combos.add("C01")

        # REL_R04 / C02: requires >= 2 active blocked FIN_R05 events, same speaker, distinct obligations
        blocked_active = [
            e for e in active_events if e["has_block"] and e["direct"]
            and e["side"] == "PROMOTER" and e["obligation"] != "unknown_obligation"
        ]
        if bucket["explicit_target"] and any(
            a["speaker"] == b["speaker"] and a["obligation"] != b["obligation"]
            and _precedes(a["turn"], b["turn"], times)
            for i, a in enumerate(blocked_active) for b in blocked_active[i+1:]
        ):
            rules.add("REL_R04")
            combos.add("C02")

        scores = {0}
        if "FIN_R05" in rules:
            scores.add(60)
        if "C01" in combos:
            scores.add(85)
        if "C02" in combos:
            scores.add(95)
        score = max(scores)
        level: RiskLevel = "LOW" if score < 20 else "MEDIUM" if score < 80 else "HIGH"
        obligations = tuple(dict.fromkeys(e["obligation"] for e in active_events))
        has_immediate = any(e["immediate"] for e in active_events)
        retracted = len(bucket["fin_r05_events"]) > 0 and len(active_events) == 0

        target_evals.append(
            CoreTargetEvaluation(
                target_id=target_id,
                matched_rules=tuple(sorted(rules)),
                matched_combinations=tuple(sorted(combos)),
                score=score,
                rb_level=level,
                evidence=tuple(bucket["evidence"]),
                input_evidence=tuple(bucket["input_evidence"]),
                missing_facts=tuple(sorted(bucket["missing"])),
                has_immediate_payment=has_immediate,
                has_unresolved_withdrawal_request=bucket["unresolved_request"],
                is_complete=bucket["complete"],
                obligations=obligations,
                destination_keys=tuple(sorted({e["destination"] for e in active_events
                                               if e["immediate"] and e["destination"]})),
                payment_evidence_ids=tuple(dict.fromkeys(e["evidence_id"] for e in active_events if e["immediate"])),
                retracted=retracted,
                has_positive_exclusion_basis=bucket["positive_exclusion"] and not active_events and not bucket["unresolved_request"],
                has_explicit_target=bucket["explicit_target"],
            )
        )

    case_score = max((t.score for t in target_evals), default=0)
    case_level: RiskLevel = "LOW" if case_score < 20 else "MEDIUM" if case_score < 80 else "HIGH"
    return CoreCaseEvaluation(
        case_id=case.case_id,
        in_scope=True,
        extraction_ok=True,
        targets=tuple(target_evals),
        case_score=case_score,
        case_level=case_level,
    )
