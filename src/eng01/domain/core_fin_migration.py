"""Read-only offline migration observations from existing FIN extractors.

A finding is an observation with original evidence, never a decision or activated rule.
"""
from dataclasses import dataclass

from eng01.contracts import CaseInput, EvidenceRef
from .core_rules import _extract_target_id, _fold, _infer_role
from .fin_candidates import assess_fin_scope, detect_fin_candidates
from .fin_return import FinReturnContext, extract_fin_return_context
from .normalization import normalize_text


@dataclass(frozen=True)
class MigratedFinObservation:
    rule_id: str
    state: str
    target_id: str | None
    party: str | None
    message_id: str
    evidence: tuple[EvidenceRef, ...]
    missing_facts: tuple[str, ...]
    provenance: str
    return_context: FinReturnContext | None = None


def migrate_fin_observations(case: CaseInput, *, prefix_count=None, speaker_roles=None):
    if prefix_count is not None and (type(prefix_count) is not int or not 1 <= prefix_count <= len(case.messages or case.sources)):
        raise ValueError("Invalid observed prefix")
    sources = {cs.source.source_id: cs for cs in case.sources}
    items = ([(m.message_id, sources[m.source_id], m.speaker) for m in case.messages[:prefix_count]]
             if case.messages else [(f"msg_{cs.source.source_id}",cs,None) for cs in case.sources[:prefix_count]])
    out=[]
    for mid,cs,speaker in items:
        if cs.source.kind!="TEXT":continue
        ctx=normalize_text(cs.source)
        role=_infer_role(speaker,mid,speaker_roles)
        raw=[]
        claim=extract_fin_return_context(ctx)
        if claim:
            ob=claim.observation
            raw.append(("FIN_R01",claim.status,list(dict.fromkeys([(ob.start,ob.end), *((e.start,e.end) for e in claim.evidence)])),(*claim.missing_fields,*claim.conflicting_fields)))
        claim_context = claim
        for candidate in detect_fin_candidates(ctx):
            if candidate.rule_id=="FIN_R02":
                raw.append((candidate.rule_id,"PRESENT",[(candidate.start,candidate.end)],()))
        for claim in assess_fin_scope(ctx):
            if claim.rule_id in ("FIN_R03","FIN_R04"):
                raw.append((claim.rule_id,claim.state,[(e.start,e.end) for e in claim.evidence],claim.missing_fields))
        for rid,state,spans,missing in raw:
            refs=tuple(EvidenceRef(evidence_id=f"migration_{cs.source.source_id}:{a}:{b}",
                        source_id=cs.source.source_id,start=a,end=b,role=role,provenance=cs.provenance)
                       for a,b in spans)
            text=" ".join(cs.source.content[a:b] for a,b in spans)
            target,explicit=_extract_target_id(text,_fold(text))
            gaps=set(missing)
            if not explicit:gaps.add("target")
            if role!="PROMOTER":gaps.add("party_role")
            if cs.provenance!="USER_PROVIDED":gaps.add("independent_source")
            mapped={"PRESENT":"MATCHED","EXCLUDED":"EXCLUDED","RETRACTED":"EXCLUDED","UNKNOWN":"UNKNOWN"}[state]
            if mapped=="MATCHED" and gaps:mapped="UNKNOWN"
            out.append(MigratedFinObservation(rid,mapped,target if explicit else None,speaker,mid,refs,tuple(sorted(gaps)),cs.provenance,claim_context if rid=="FIN_R01" else None))
    return tuple(out)
