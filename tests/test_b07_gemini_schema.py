"""Provider grammar can be smaller; authoritative server rejection stays intact."""
import copy,json
import pytest
from eng01.agent import draft_schema
from eng01.infrastructure import RestLanguageModelProvider
from tests.test_b07_grounding import request,draft
from tests.test_b07_service import service,Ledger

def test_gemini_wire_omits_costly_bounds_but_preserves_closed_structure_and_server_schema():
    original=copy.deepcopy(draft_schema())
    p=RestLanguageModelProvider('GEMINI',api_key='test',paid_confirmed=True)
    wire=p.payload(request())['generationConfig']['responseJsonSchema']
    encoded=json.dumps(wire)
    for keyword in ('maxLength','minLength','maxItems','minItems','title'):
        assert '"'+keyword+'"' not in encoded
    assert wire['required']==['sections'] and wire['additionalProperties'] is False
    section=wire['$defs']['DraftSection']
    assert section['required']==['section','claims'] and section['additionalProperties'] is False
    assert section['properties']['section']['enum']==original['$defs']['DraftSection']['properties']['section']['enum']
    assert wire['$defs']['ClaimSelection']['required']==['claim_id','variant_id','support_ids']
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
    def transport(*args):
        return {'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':json.dumps(data)}]}}]},{}
    p=RestLanguageModelProvider('GEMINI',api_key='test',paid_confirmed=True,transport=transport)
    out=service(p,Ledger(),enabled=True).explain(req)
    assert out.generation_mode=='DETERMINISTIC_FALLBACK'
