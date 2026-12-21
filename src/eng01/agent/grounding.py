"""Exact claim/support/variant validation, not a general natural-language judge."""
from dataclasses import dataclass
from eng01.contracts import GroundedExplanationDraft,Explanation
from .explanation_claims import allowed_claims,SECTIONS
@dataclass(frozen=True)
class ValidatedClaimPlan:
    draft:GroundedExplanationDraft
    binding:tuple
def _binding(req):return (req.owner_id,req.case_id,req.target_id,req.snapshot_hash,req.revision,req.claims)
def validate_grounded_draft(draft,request,*,now):
    if now>=request.valid_until or request.claims!=allowed_claims(request.rule_ids,len(request.fact_ids)):
        raise ValueError("Expired or unreviewed request")
    if len({s.section for s in draft.sections})!=4 or {s.section for s in draft.sections}!=set(SECTIONS):
        raise ValueError("Section mismatch")
    catalog={c.claim_id:c for c in request.claims};seen=set()
    for section in draft.sections:
        for choice in section.claims:
            c=catalog.get(choice.claim_id)
            if (c is None or c.claim_id in seen or c.section!=section.section
                    or choice.support_ids!=c.support_ids or choice.variant_id not in dict(c.variants)):
                raise ValueError("Unsupported claim/variant/scope")
            seen.add(c.claim_id)
    if seen!={c.claim_id for c in request.claims if c.required}:raise ValueError("Required claim omitted")
    return ValidatedClaimPlan(draft,_binding(request))
def render_grounded_explanation(plan,request):
    if plan.binding!=_binding(request):raise ValueError("Foreign validated plan")
    claims={c.claim_id:c for c in request.claims}
    values={s.section:tuple(dict(claims[x.claim_id].variants)[x.variant_id] for x in s.claims) for s in plan.draft.sections}
    return Explanation(generation_mode="LLM_GROUNDED",suspected_pattern=" ".join(values[SECTIONS[0]]),
        extracted_evidences=values[SECTIONS[1]],regulatory_comparison=" ".join(values[SECTIONS[2]]),
        verification_checklist=values[SECTIONS[3]])
def validate_grounded_output(output:Explanation,request):
    for section in SECTIONS:
        raw=getattr(output,section)
        strings=raw if isinstance(raw,tuple) else (raw,)
        allowed={text for c in request.claims if c.section==section for _,text in c.variants}
        if not strings or any(s not in allowed for s in strings):raise ValueError("Unreviewed rendered text")
    return output
