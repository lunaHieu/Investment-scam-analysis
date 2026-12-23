"""Provider grammar can be smaller; authoritative server rejection stays intact."""
import copy,json
import pytest
from eng01.agent import draft_schema,validate_grounded_draft
from eng01.contracts import GroundedExplanationDraft
from eng01.infrastructure import RestLanguageModelProvider
from tests.test_b07_grounding import request,draft,NOW
from tests.test_b07_service import service,Ledger

def test_gemini_wire_has_four_required_variant_choices_and_server_schema_is_unchanged():
    original=copy.deepcopy(draft_schema())
    p=RestLanguageModelProvider('GEMINI',api_key='test',paid_confirmed=True)
    wire=p.payload(request())['generationConfig']['responseJsonSchema']
    encoded=json.dumps(wire)
    for keyword in ('maxLength','minLength','maxItems','minItems','title'):
        assert '"'+keyword+'"' not in encoded
    assert wire['additionalProperties'] is False and wire['type']=='object'
    assert wire['required']==[c.claim_id for c in request().claims]
    assert set(wire)=={'type','properties','required','additionalProperties'}
    assert wire['properties']=={c.claim_id:{'type':'string','enum':[v for v,_ in c.variants]} for c in request().claims}
    assert draft_schema()==original
    assert original['properties']['sections']['minItems']==original['properties']['sections']['maxItems']==4
    assert original['$defs']['ClaimSelection']['properties']['claim_id']['maxLength']==160

def test_openai_schema_unchanged_and_count_uses_identical_gemini_generation_config():
    original=draft_schema();records=[]
    def transport(url,headers,body,timeout):
        records.append(body);return {'totalTokens':100},{}
    p=RestLanguageModelProvider('GEMINI',api_key='test',paid_confirmed=True,transport=transport)
    assert p.count_tokens(request(),timeout_s=1)==100
    assert records[0]['generateContentRequest']['generationConfig']==p.payload(request())['generationConfig']
    other=RestLanguageModelProvider('OPENAI',api_key='test',paid_confirmed=True)
    assert other.payload(request())['text']['format']['schema']==original

@pytest.mark.parametrize('mutation',[
    'missing_section','extra_section','empty_id','long_id','long_variant','too_many_claims',
    'empty_claims','foreign_support','unknown_variant','duplicate_section','extra_score','free_text',
])
def test_compact_wire_never_bypasses_server_validation_or_grounding(mutation):
    req=request();data=draft(req)
    first=data['sections'][0]['claims'][0]
    if mutation=='missing_section':data['sections'].pop()
    elif mutation=='extra_section':data['sections'].append(copy.deepcopy(data['sections'][0]))
    elif mutation=='empty_id':first['claim_id']=''
    elif mutation=='long_id':first['claim_id']='x'*161
    elif mutation=='long_variant':first['variant_id']='x'*161
    elif mutation=='too_many_claims':data['sections'][0]['claims']=[copy.deepcopy(first) for _ in range(17)]
    elif mutation=='empty_claims':data['sections'][0]['claims']=[]
    elif mutation=='foreign_support':first['support_ids']=['other-target']
    elif mutation=='unknown_variant':first['variant_id']='bank_verified_safe'
    elif mutation=='duplicate_section':data['sections'][-1]=copy.deepcopy(data['sections'][0])
    elif mutation=='extra_score':data['risk_score']=0
    elif mutation=='free_text':first['text']='Bank independently verified safety'
    with pytest.raises(ValueError):
        validate_grounded_draft(GroundedExplanationDraft.model_validate(data),req,now=NOW)
    def transport(*args):
        if args[0].endswith(':countTokens'):return {'totalTokens':100},{}
        return {'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':json.dumps(data)}]}}]},{}
    p=RestLanguageModelProvider('GEMINI',api_key='test',paid_confirmed=True,transport=transport)
    out=service(p,Ledger(),enabled=True).explain(req)
    assert out.generation_mode=='DETERMINISTIC_FALLBACK'

@pytest.mark.parametrize('mutation',['missing_choice','extra_key','invalid_variant','empty_variant','non_string'])
def test_flat_selection_never_fills_or_repairs_invalid_choices(mutation):
    req=request();data={c.claim_id:'v1' for c in req.claims};key=req.claims[0].claim_id
    if mutation=='missing_choice':data.pop(key)
    elif mutation=='extra_key':data['risk_score']=0
    elif mutation=='invalid_variant':data[key]='verified_safe'
    elif mutation=='empty_variant':data[key]=''
    elif mutation=='non_string':data[key]=['v1']
    def transport(*args):
        if args[0].endswith(':countTokens'):return {'totalTokens':100},{}
        return {'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':json.dumps(data)}]}}]},{}
    p=RestLanguageModelProvider('GEMINI',api_key='test',paid_confirmed=True,transport=transport)
    assert service(p,Ledger(),enabled=True).explain(req).generation_mode=='DETERMINISTIC_FALLBACK'

def test_complete_flat_selection_is_rebuilt_as_the_exact_full_draft():
    req=request();data={c.claim_id:'v1' for c in req.claims}
    def transport(*args):
        if args[0].endswith(':countTokens'):return {'totalTokens':100},{}
        return {'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':json.dumps(data)}]}}]},{}
    p=RestLanguageModelProvider('GEMINI',api_key='test',paid_confirmed=True,transport=transport)
    out=p.generate(req,idempotency_key='a',timeout_s=1)
    assert out.status=='OK' and out.draft==GroundedExplanationDraft.model_validate(draft(req))
    assert service(p,Ledger(),enabled=True).explain(req).generation_mode=='LLM_GROUNDED'

def test_duplicate_flat_key_is_rejected_instead_of_repaired():
    req=request();text=json.dumps({c.claim_id:'v1' for c in req.claims})
    text=text[:-1]+','+json.dumps(req.claims[0].claim_id)+':"v2"}'
    def transport(*args):return {'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':text}]}}]},{}
    p=RestLanguageModelProvider('GEMINI',api_key='test',paid_confirmed=True,transport=transport)
    assert p.generate(req,idempotency_key='a',timeout_s=1).status=='ERROR'
