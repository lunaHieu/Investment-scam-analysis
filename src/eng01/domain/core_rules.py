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


def _extract_target_id(raw_text: str, folded_text: str) -> str:
    match = _TARGET_RE.search(folded_text)
    if not match:
        return "DEFAULT_TARGET"
    start, end = match.span("target")
    # Map approximate folded target back to normalized words by position of token count.
    prefix_words = len(folded_text[:start].split())
    target_words = len(match.group("target").split())
    raw_words = raw_text.split()
    if prefix_words + target_words <= len(raw_words):
        candidate = " ".join(raw_words[prefix_words:prefix_words + target_words]).rstrip(".,;!?")
        return candidate
    return match.group("target")


def evaluate_core_case(
    case: CaseInput,
    *,
    speaker_roles: Mapping[str, str] | None = None,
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

    def _bucket(tid: str) -> dict:
        if tid not in per_target:
            per_target[tid] = {
                "rules": set(),
                "combos": set(),
                "evidence": [],
                "missing": set(),
                "obs_r01_no_fee_turn": None,
                "obs_r01_side": None,
                "fin_r05_events": [],
                "seen_signatures": set(),
                "immediate": False,
                "unresolved_request": False,
                "retracted": False,
                "complete": True,
            }
        return per_target[tid]

    for turn_idx, (msg_id, case_source, speaker) in enumerate(ordered_items):
        if case_source.source.kind != "TEXT":
            continue
        ctx = normalize_text(case_source.source)
        folded = _fold(ctx.normalized_text)
        target_id = _extract_target_id(ctx.normalized_text, folded)
        role = _infer_role(speaker or ctx.normalized_text, msg_id, speaker_roles)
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

        bucket = _bucket(target_id)
        if _PROMOTER_ROLE_RE.search(folded):
            bucket["rules"].add("OBS_R04")

        # Check authorized retraction vs unauthorized retraction
        if _RETRACT_RE.search(folded):
            if role == "PROMOTER" and case_source.provenance != "USER_REPORTED":
                bucket["retracted"] = True
                bucket["fin_r05_events"].clear()
                bucket["rules"].discard("FIN_R05")
                bucket["rules"].discard("REL_R01")
                bucket["rules"].discard("REL_R04")
                bucket["combos"].discard("C01")
                bucket["combos"].discard("C02")
                bucket["immediate"] = False
                bucket["evidence"].append(ev_ref)
            else:
                # Unauthorized / self-declared retraction does not cancel promoter obligations
                bucket["evidence"].append(ev_ref)
            continue

        # Check OBS_R01 (withdrawal right)
        if _WITHDRAW_RE.search(folded) and not _BLOCK_RE.search(folded) and not _EXTERNAL_PAY_RE.search(folded):
            if not _DEDUCTED_RE.search(folded) and not _OPTIONAL_FEE_RE.search(folded):
                bucket["rules"].add("OBS_R01")
                bucket["evidence"].append(ev_ref)
                if _NO_EXTRA_FEE_RE.search(folded):
                    bucket["obs_r01_no_fee_turn"] = turn_idx
                    bucket["obs_r01_side"] = role

        # Check exclusions for FIN_R05
        if _DEDUCTED_RE.search(folded) or _OPTIONAL_FEE_RE.search(folded):
            bucket["evidence"].append(ev_ref)
            continue

        # Check scope exclusions from existing fin_scope
        if any(a.state in ("EXCLUDED", "RETRACTED") for a in scope_assessments):
            bucket["evidence"].append(ev_ref)
            continue

        # Check FIN_R05 vs CTX_R07
        has_withdraw_or_block = bool(_WITHDRAW_RE.search(folded) or _BLOCK_RE.search(folded))
        has_external = bool(_EXTERNAL_PAY_RE.search(folded))
        ob_match = _OBLIGATION_RE.search(folded)
        obligation = ob_match.group("obligation") if ob_match else "unknown_obligation"

        if has_withdraw_or_block and has_external:
            # Deduplicate exact copies, reminders, or installments of an existing obligation
            is_reminder_or_installment = bool(_REMINDER_RE.search(folded) or _INSTALLMENT_RE.search(folded))
            sig = (target_id, obligation, folded)
            if sig in bucket["seen_signatures"] or is_reminder_or_installment:
                bucket["evidence"].append(ev_ref)
                continue
            bucket["seen_signatures"].add(sig)

            has_block = bool(_BLOCK_RE.search(folded))
            bucket["rules"].add("FIN_R05")
            bucket["evidence"].append(ev_ref)
            bucket["fin_r05_events"].append({
                "turn": turn_idx,
                "side": role,
                "obligation": obligation,
                "has_block": has_block,
            })
            if _IMMEDIATE_RE.search(folded):
                bucket["immediate"] = True

            # Check REL_R01 / C01
            if (
                bucket["obs_r01_no_fee_turn"] is not None
                and bucket["obs_r01_no_fee_turn"] < turn_idx
                and bucket["obs_r01_side"] == role
            ):
                bucket["rules"].add("REL_R01")
                bucket["combos"].add("C01")

            # Check REL_R04 / C02
            blocked_events = [e for e in bucket["fin_r05_events"] if e["has_block"]]
            distinct_obligations = {e["obligation"] for e in blocked_events if e["obligation"] != "unknown_obligation"}
            if len(blocked_events) >= 2 and len(distinct_obligations) >= 2:
                bucket["rules"].add("REL_R04")
                bucket["combos"].add("C02")

        elif has_withdraw_or_block and _FEE_MENTION_RE.search(folded) and not has_external:
            # Fee mentioned on blocked withdrawal without external vs deducted clarity -> CTX_R07
            bucket["rules"].add("CTX_R07")
            bucket["missing"].add("fee")
            bucket["unresolved_request"] = True
            bucket["complete"] = False
            bucket["evidence"].append(ev_ref)

    target_evals: list[CoreTargetEvaluation] = []
    for target_id, bucket in per_target.items():
        scores = {0}
        if "FIN_R05" in bucket["rules"]:
            scores.add(60)
        if "C01" in bucket["combos"]:
            scores.add(85)
        if "C02" in bucket["combos"]:
            scores.add(95)
        score = max(scores)
        level: RiskLevel = "LOW" if score < 20 else "MEDIUM" if score < 80 else "HIGH"
        obligations = tuple(dict.fromkeys(e["obligation"] for e in bucket["fin_r05_events"]))
        target_evals.append(
            CoreTargetEvaluation(
                target_id=target_id,
                matched_rules=tuple(sorted(bucket["rules"])),
                matched_combinations=tuple(sorted(bucket["combos"])),
                score=score,
                rb_level=level,
                evidence=tuple(bucket["evidence"]),
                missing_facts=tuple(sorted(bucket["missing"])),
                has_immediate_payment=bucket["immediate"],
                has_unresolved_withdrawal_request=bucket["unresolved_request"],
                is_complete=bucket["complete"],
                obligations=obligations,
                retracted=bucket["retracted"],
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
