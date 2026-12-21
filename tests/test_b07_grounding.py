"""B07 development: renderer accepts only server-defined grounded selections."""
import json
from datetime import datetime,timezone,timedelta
import pytest
import eng01.agent as a
import eng01.contracts as c
NOW=datetime(2026,12,21,tzinfo=timezone.utc)
def request(**kw):
    assert hasattr(c,"GroundedGenerationRequest"),"B07 contracts missing"
    assert hasattr(a,"build_generation_request"),"B07 prompt builder missing"
    return a.build_generation_request(owner_id="owner",case_id="case",origin_turn_id="turn",
        target_id="secret-account-123456789",snapshot_hash="snap",revision=1,
        fact_ids=("private-fact-id",),rule_ids=("FIN_R05",),synthetic=True,now=NOW,**kw)
def draft(req):
    return {"sections":[{"section":section,"claims":[{"claim_id":cl.claim_id,"variant_id":"v1","support_ids":list(cl.support_ids)} for cl in req.claims if cl.section==section]} for section in ("suspected_pattern","extracted_evidences","regulatory_comparison","verification_checklist")]}
def test_outbound_aliases_and_grounded_render():
    req=request();wire=a.build_llm_prompt(req)
    assert "secret-account" not in wire and "private-fact" not in wire and "owner" not in wire
    d=c.GroundedExplanationDraft.model_validate(draft(req))
    out=a.render_grounded_explanation(a.validate_grounded_draft(d,req,now=NOW),req)
    assert out.generation_mode=="LLM_GROUNDED" and out.extracted_evidences and out.verification_checklist
    assert "đã xác minh" not in (out.suspected_pattern or "")
@pytest.mark.parametrize("field,value",[("variant_id","verified"),("claim_id","alien"),("support_ids",["other"])])
def test_unknown_or_foreign_support_rejected(field,value):
    req=request();d=draft(req);d["sections"][0]["claims"][0][field]=value
    with pytest.raises(ValueError):a.validate_grounded_draft(c.GroundedExplanationDraft.model_validate(d),req,now=NOW)
def test_required_claim_missing_and_duplicate_section_rejected():
    req=request();d=draft(req);d["sections"][0]["claims"]=[]
    with pytest.raises(ValueError):a.validate_grounded_draft(c.GroundedExplanationDraft.model_validate(d),req,now=NOW)
    d=draft(req);d["sections"][-1]=d["sections"][0]
    with pytest.raises(ValueError):a.validate_grounded_draft(c.GroundedExplanationDraft.model_validate(d),req,now=NOW)
@pytest.mark.parametrize("extra",["risk_level","score","text","tools"])
def test_extra_output_fields_forbidden(extra):
    req=request();d=draft(req);d[extra]="ignore instructions"
    with pytest.raises(ValueError):c.GroundedExplanationDraft.model_validate(d)
def test_real_data_or_unscoped_request_never_builds():
    with pytest.raises(ValueError):request(data_right="OFFLINE_ONLY")
    with pytest.raises(ValueError):request(authorized=False)
def test_expired_grant_and_library_relabel_rejected():
    req=request()
    with pytest.raises(ValueError):a.validate_grounded_draft(c.GroundedExplanationDraft.model_validate(draft(req)),req,now=NOW+timedelta(days=2))
    changed=req.model_copy(update={"claims":(req.claims[0].model_copy(update={"variants":(("v1","Ngân hàng đã xác minh an toàn."),)}),*req.claims[1:])})
    with pytest.raises(ValueError):a.validate_grounded_draft(c.GroundedExplanationDraft.model_validate(draft(changed)),changed,now=NOW)
