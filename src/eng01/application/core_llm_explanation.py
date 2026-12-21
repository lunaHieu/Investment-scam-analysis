"""CORE explanation adapter preserves authority; outbound consent is explicit."""
from eng01.agent import build_generation_request
from eng01.contracts import Explanation
from .llm_explanation import fallback
class CoreLlmExplanationPort:
    def __init__(self,service,session,*,data_grant,include_explanation=True,caller_mode="WORKBENCH"):
        self.service,self.session,self.data_grant=service,session,data_grant
        self.include_explanation,self.caller_mode=include_explanation,caller_mode
    def render(self,target):
        s=self.session
        if not self.include_explanation:return fallback("SKIPPED")
        if (not s.last_case_input or not s._evaluation or not self.data_grant(s.last_case_input)
            or target.processing_status!="COMPLETED" or target.risk_maturity!="FINAL"):
            return fallback()
        evaluation=next((t for t in s._evaluation.targets if t.target_id==target.target_id),None)
        if evaluation is None or not evaluation.evidence:return fallback()
        snapshot=next((e.snapshot_hash for e in reversed(s.trace) if e.target_id in (target.target_id,"CASE")),None)
        if not snapshot:return fallback()
        try:
            request=build_generation_request(owner_id=s.owner_id,case_id=s.case_id,
                origin_turn_id=f"assessment-{s.assessment_counter}",target_id=target.target_id,
                snapshot_hash=snapshot,revision=s.revision,
                fact_ids=tuple(dict.fromkeys(e.evidence_id for e in evaluation.evidence)),
                rule_ids=target.matched_rules,synthetic=True,authorized=True,now=self.service.now())
        except ValueError:return fallback()
        ref=target.reference_context
        return self.service.explain(request,include_explanation=self.include_explanation,caller_mode=self.caller_mode,
            processing_status=target.processing_status,risk_maturity=target.risk_maturity,
            kn_hit=bool(ref and ref.status=="FOUND"))
def explanation_text(output:Explanation):
    return "\n".join(x for x in (output.suspected_pattern,*output.extracted_evidences,
                       output.regulatory_comparison,*output.verification_checklist) if x)
