"""Versioned deterministic askability policy. No scoring or verification."""
from dataclasses import replace
from .core_context import CoreContextReview, review_core_context, _PROMPTS
CONTEXT_POLICY_VERSION="b06-context-1"
_FIELDS=("target","source","fee","actor","time","recipient","obligation")
def information_kind(field):
    if field in _FIELDS:return "USER_ASKABLE"
    if field.startswith("internal_"):return "INTERNAL_ERROR"
    if field in ("bank_verified","independent_authority") or field.startswith("verified_"):
        return "INDEPENDENT_VERIFICATION"
    if field in ("legal_reference","legal_basis"):return "REFERENCE_ONLY"
    return "UNSUPPORTED_MAPPING"

def select_context_need(target, *, state, asked_fields, turns_remaining, now, case=None):
    if type(turns_remaining) is not int or not 0<=turns_remaining<=3:
        raise ValueError("Invalid global budget")
    active=tuple(f for f in state.active_facts(now=now) if f.target_id==target.target_id)
    supplied={f.field for f in active}
    conflict_fields=state.conflict_fields(target.target_id,now=now)
    # Reuse existing quote/claim semantics when a CaseInput is supplied.
    base=review_core_context(target,case=case,asked_fields=asked_fields|supplied,
                             turns_remaining=turns_remaining) if case is not None else None
    reasons=list(base.reasons if base else ())
    if active:reasons.append("SELF_DECLARED_UNVERIFIED")
    missing=tuple(dict.fromkeys(target.missing_facts))
    conflicts=tuple(dict.fromkeys((*(base.conflicts if base else ()),
        *(f"CONTRADICTORY_DECLARATIONS:{f}" for f in conflict_fields))))
    for f in missing:
        kind=information_kind(f)
        if kind!="USER_ASKABLE":reasons.append(kind)
    # Target/source identity gaps precede conflicts; all ties are stable.
    needs=tuple(f for f in _FIELDS[:2] if f in missing)
    needs+=tuple(f for f in _FIELDS if f in conflict_fields or any(c.endswith(":"+f) for c in conflicts))
    needs+=tuple(f for f in _FIELDS[2:] if f in missing)
    conflicting=set(conflict_fields)|{c.rsplit(":",1)[-1] for c in conflicts}
    chosen=next((f for f in needs if f not in asked_fields and (f not in supplied or f in conflicting)),None)
    if chosen is not None and turns_remaining:
        return CoreContextReview("NEEDS_INPUT",chosen,f"Khoản {target.target_id}: "+_PROMPTS[chosen],
                                 missing,conflicts,tuple(reasons)+("NEED_SELECTED:"+chosen,))
    if conflicts:return CoreContextReview("CONFLICT",missing=missing,conflicts=conflicts,reasons=tuple(reasons)+("REVIEW_REQUIRED_CONFLICT",))
    if missing or not target.is_complete:
        return CoreContextReview("INSUFFICIENT",missing=missing,reasons=tuple(reasons)+("REVIEW_REQUIRED_MISSING",))
    return CoreContextReview("SUFFICIENT",reasons=tuple(reasons)+("STRUCTURED_CONTEXT_SUFFICIENT",))
