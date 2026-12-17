"""Bounded runtime context review. No scoring, I/O, or independent verification.

Explicit customer declarations are contradictions of reports, not fraud findings.
Unrecognized prose is never interpreted as proof that a missing fact was supplied.
"""
from dataclasses import dataclass
from hashlib import sha256
import unicodedata

from eng01.contracts import CaseInput
from eng01.domain import CoreTargetEvaluation

CORE_CONTEXT_VERSION = "core-context-1"
_ORDER = ("target","source","fee","actor","time","recipient","obligation")
_PROMPTS = {
    "target":"Khoản đầu tư này có tên hoặc mã nào? Hãy cung cấp tin gốc xác định đúng khoản.",
    "source":"Bạn có nguyên văn tin của bên mời không? Hãy bổ sung tin gốc và người gửi; lời kể chưa phải xác minh độc lập.",
    "fee":"Bạn có phải nộp thêm tiền từ ngoài số dư để rút không? Có thể trả lời Có, Không hoặc Không biết; nếu có hãy bổ sung tin yêu cầu.",
    "actor":"Ai đưa ra yêu cầu này? Hãy cung cấp tên vai trò và tin gốc, nếu có.",
    "time":"Yêu cầu này xuất hiện khi nào? Nếu chưa biết, hãy chọn Không biết.",
    "recipient":"Bên yêu cầu bạn chuyển cho ai? Chỉ cung cấp thông tin bạn biết.",
    "obligation":"Khoản tiền được yêu cầu là bắt buộc hay tùy chọn? Hãy bổ sung điều kiện trong tin gốc.",
}
# Full, literal declarations only. Quotation, hypotheticals, instructions and extra
# clauses fail to match. Expanding this grammar needs its own contrast evaluation.
_DECLARATIONS = {
    "tôi phải nộp thêm tiền từ ngoài số dư để rút":("fee",True),
    "tôi không phải nộp thêm tiền từ ngoài số dư để rút":("fee",False),
    "đây là nguyên văn tin nhắn bên mời":("source",True),
    "đây chỉ là lời tôi kể lại":("source",False),
}
_YES = {"có","đúng","yes"}
_NO = {"không","không đúng","no"}

def _normal(text):
    return " ".join(unicodedata.normalize("NFC",text).casefold().split())

@dataclass(frozen=True)
class CoreContextReview:
    status: str
    field: str | None = None
    prompt: str | None = None
    missing: tuple[str,...] = ()
    conflicts: tuple[str,...] = ()
    reasons: tuple[str,...] = ()

def review_core_context(target: CoreTargetEvaluation, *, case: CaseInput,
                        asked_fields: frozenset[str], turns_remaining: int) -> CoreContextReview:
    if type(turns_remaining) is not int or turns_remaining<0:
        raise ValueError("Invalid context budget")
    reasons=[]
    values={}
    for field,answer in target.reported_answers:
        if field not in _ORDER:
            continue
        normalized=_normal(answer).rstrip(".!?")
        value=True if normalized in _YES else False if normalized in _NO else None
        fingerprint=sha256((field+"\0"+answer).encode("utf8")).hexdigest()[:20]
        state="POSITIVE" if value is True else "NEGATIVE" if value is False else "UNPARSED"
        reasons.append(f"ANSWER:{field}:{state}:{fingerprint}")
        if value is not None:
            values.setdefault(field,set()).add(value)
    sources={s.source.source_id:s for s in case.sources}
    prefix=_normal(target.target_id)+": "
    for message in case.messages:
        source=sources.get(message.source_id)
        if (source is None or source.source.kind!="TEXT"
                or source.provenance not in ("USER_PROVIDED","USER_REPORTED")
                or _normal(message.speaker or "")!="khách hàng"):
            continue
        content=_normal(source.source.content)
        if not content.startswith(prefix):
            continue
        claim=_DECLARATIONS.get(content[len(prefix):].removesuffix("."))
        if claim is None:
            continue
        field,value=claim
        values.setdefault(field,set()).add(value)
        reasons.append(f"DECLARED:{field}:{'POSITIVE' if value else 'NEGATIVE'}:{source.source.source_id}")
    if reasons:
        reasons.append("SELF_DECLARED_UNVERIFIED")
    conflict_fields=tuple(f for f in _ORDER if len(values.get(f,()))>1)
    conflicts=tuple(f"CONTRADICTORY_DECLARATIONS:{f}" for f in conflict_fields)
    reasons.extend(conflicts)
    missing=tuple(dict.fromkeys(target.missing_facts))
    reasons.extend(f"MISSING:{f}" for f in missing)
    candidates=conflict_fields+tuple(f for f in _ORDER if f in missing and f not in conflict_fields)
    available=next((f for f in candidates if f not in asked_fields),None)
    if available is not None and turns_remaining:
        return CoreContextReview("NEEDS_INPUT",available,
            f"Khoản {target.target_id}: "+("Thông tin về khoản này đang chưa thống nhất. " if conflicts else "")+_PROMPTS[available],
            missing,conflicts,tuple(reasons))
    if conflicts:
        return CoreContextReview("CONFLICT",missing=missing,conflicts=conflicts,
            reasons=tuple(reasons)+("CONFLICT_REQUIRES_CORROBORATION",))
    if missing or not target.is_complete:
        return CoreContextReview("INSUFFICIENT",missing=missing,
            reasons=tuple(reasons)+("UNRESOLVED_CONTEXT_NO_REPEAT",))
    return CoreContextReview("SUFFICIENT",reasons=tuple(reasons)+("STRUCTURED_CONTEXT_SUFFICIENT",))
