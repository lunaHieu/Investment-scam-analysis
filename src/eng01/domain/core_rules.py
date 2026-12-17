"""Pure v0.3 domain evaluation for FIN_R05, OBS_R01, OBS_R04, REL_R01, REL_R04, CTX_R07, C01, C02."""
from collections.abc import Mapping
from dataclasses import dataclass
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
    r"\b(?:tru thang vao so du|tru vao so du|khau tru|khong phai nop them tu ngoai)\b"
)
_OPTIONAL_FEE_RE = re.compile(
    r"\b(?:tu chon|khong bat buoc|rut thuong van mien phi)\b"
)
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
        return _fold(speaker)
    return f"{role}:{message_id}"


def _extract_target_id(raw_text: str, folded_text: str) -> tuple[str, bool]:
    match = _TARGET_RE.search(folded_text)
    if not match:
        return "DEFAULT_TARGET", False
    start, _ = match.span("target")
    prefix_words = len(folded_text[:start].split())
    target_words = len(match.group("target").split())
    raw_words = raw_text.split()
    if prefix_words + target_words <= len(raw_words):
        candidate = " ".join(raw_words[prefix_words:prefix_words + target_words]).rstrip(".,;!?")
        return candidate, True
    return match.group("target"), True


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

    per_target: dict[str, dict] = {}
    any_investment_context = False

    def _bucket(tid: str, explicit_target: bool) -> dict:
        if tid not in per_target:
            per_target[tid] = {
                "rules": set(),
                "evidence": [],
                "evidence_keys": set(),
                "missing": set(),
                "obs_r01_no_fee_turn": None,
                "obs_r01_side": None,
                "obs_r01_speaker": None,
                "fin_r05_events": [],
                "seen_signatures": set(),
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

        target_id, explicit_target = _extract_target_id(ctx.normalized_text, folded)
        if not explicit_target and message_target_hints and msg_id in message_target_hints:
            target_id, explicit_target = message_target_hints[msg_id], True
        role = _infer_role(speaker or ctx.normalized_text, msg_id, speaker_roles)
        speaker_key = _speaker_identity(speaker, msg_id, role)
        scope_assessments = assess_fin_scope(ctx)
        span = original_span(ctx, 0, len(ctx.normalized_text))
        ev_ref = EvidenceRef(
            evidence_id=f"ev_{case_source.source.source_id}",
            source_id=case_source.source.source_id,
            start=span.start,
            end=span.end,
            role=role,
            provenance=case_source.provenance,
        )

        bucket = _bucket(target_id, explicit_target)
        if _PROMOTER_ROLE_RE.search(folded):
            bucket["rules"].add("OBS_R04")

        # Per-obligation authorized retraction vs unauthorized retraction
        if _RETRACT_RE.search(folded):
            _add_evidence(bucket, ev_ref)
            if role == "PROMOTER" and case_source.provenance != "USER_REPORTED":
                retract_ob_match = _OBLIGATION_RE.search(folded)
                retract_ob = retract_ob_match.group("obligation") if retract_ob_match else None
                for ev in bucket["fin_r05_events"]:
                    if ev["active"] and (retract_ob is None or ev["obligation"] == retract_ob):
                        ev["active"] = False
                bucket["positive_exclusion"] = True
            continue

        # Check OBS_R01 (withdrawal right)
        if _WITHDRAW_RE.search(folded) and not _BLOCK_RE.search(folded) and not _EXTERNAL_PAY_RE.search(folded):
            if not _DEDUCTED_RE.search(folded) and not _OPTIONAL_FEE_RE.search(folded):
                bucket["rules"].add("OBS_R01")
                _add_evidence(bucket, ev_ref)
                if _NO_EXTRA_FEE_RE.search(folded):
                    bucket["obs_r01_no_fee_turn"] = turn_idx
                    bucket["obs_r01_side"] = role
                    bucket["obs_r01_speaker"] = speaker_key

        # Check explicit exclusions for FIN_R05 (deducted, optional fee, voluntary top-up)
        if _DEDUCTED_RE.search(folded) or _OPTIONAL_FEE_RE.search(folded) or _VOLUNTARY_TOPUP_RE.search(folded):
            bucket["positive_exclusion"] = True
            _add_evidence(bucket, ev_ref)
            continue

        # Check scope exclusions from existing fin_scope
        if any(a.state in ("EXCLUDED", "RETRACTED") for a in scope_assessments):
            bucket["positive_exclusion"] = True
            _add_evidence(bucket, ev_ref)
            continue

        # Check FIN_R05 vs CTX_R07
        has_withdraw_or_block = bool(_WITHDRAW_RE.search(folded) or _BLOCK_RE.search(folded))
        has_external = bool(_EXTERNAL_PAY_RE.search(folded))
        has_mandatory_link = bool(_MANDATORY_PAY_LINK_RE.search(folded) or _BLOCK_RE.search(folded))
        ob_match = _OBLIGATION_RE.search(folded)
        obligation = ob_match.group("obligation") if ob_match else "unknown_obligation"

        if has_withdraw_or_block and has_external and has_mandatory_link:
            is_reminder_or_installment = bool(_REMINDER_RE.search(folded) or _INSTALLMENT_RE.search(folded))
            sig = (target_id, obligation, folded)
            if sig in bucket["seen_signatures"] or is_reminder_or_installment:
                _add_evidence(bucket, ev_ref)
                continue
            bucket["seen_signatures"].add(sig)

            _add_evidence(bucket, ev_ref)
            bucket["fin_r05_events"].append({
                "turn": turn_idx,
                "side": role,
                "speaker": speaker_key,
                "obligation": obligation,
                "has_block": bool(_BLOCK_RE.search(folded)),
                "immediate": bool(_IMMEDIATE_RE.search(folded)),
                "active": True,
            })

        elif (
            has_withdraw_or_block
            and _FEE_MENTION_RE.search(folded)
            and not has_external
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

        # REL_R01 / C01: requires same party/speaker + prior no-fee OBS_R01 + active FIN_R05
        if (
            bucket["obs_r01_no_fee_turn"] is not None
            and bucket["obs_r01_speaker"] is not None
            and any(
                e["turn"] > bucket["obs_r01_no_fee_turn"]
                and e["side"] == bucket["obs_r01_side"]
                and e["speaker"] == bucket["obs_r01_speaker"]
                for e in active_events
            )
        ):
            rules.add("REL_R01")
            combos.add("C01")

        # REL_R04 / C02: requires >= 2 active blocked FIN_R05 events, same speaker, distinct obligations
        blocked_active = [e for e in active_events if e["has_block"]]
        by_speaker: dict[str, set[str]] = {}
        for e in blocked_active:
            if e["obligation"] != "unknown_obligation":
                by_speaker.setdefault(e["speaker"], set()).add(e["obligation"])
        if any(len(obs) >= 2 for obs in by_speaker.values()) and len(blocked_active) >= 2:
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
                missing_facts=tuple(sorted(bucket["missing"])),
                has_immediate_payment=has_immediate,
                has_unresolved_withdrawal_request=bucket["unresolved_request"],
                is_complete=bucket["complete"],
                obligations=obligations,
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
