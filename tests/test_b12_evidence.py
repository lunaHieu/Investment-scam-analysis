from scripts.b12_evidence import check_bundle
import pytest
@pytest.mark.parametrize('patch',[{}, {'source_commit':'b'*40},{'production_eligible':True},{'external_api_calls':1},{'ai_flags':{'rules':True}}])
def test_incomplete_or_unsafe_bundle_rejected(tmp_path,patch):
    with pytest.raises((ValueError,KeyError)):check_bundle(tmp_path,patch,'a'*40)


import json
from pathlib import Path
from scripts.b12_evidence import file_hash

def valid_bundle(root):
    sha='a'*40
    locked=json.loads(Path('tests/fixtures/delivery_b12/cases.json').read_text('utf8'))
    names=['unit','postgres','browser','frontend','performance','restore1','restore2','rehearsal','cases']
    files={}
    for name in names:
        value={'source_commit':sha,'status':'PASS'}
        if name=='cases':value['cases']=[dict(id=c['id'],status='PASS',evidence='cases.xml::'+c['id']) for c in locked]
        if name=='rehearsal':value.update(elapsed_s=1200,end_state='PAUSED',phases=[300,300,600],rows=[dict(trace=str(i),elapsed_s=i*10,phase=0 if i<30 else 1 if i<60 else 2) for i in range(121)])
        if name=='performance':value.update(sample_count=1000,upper_95_ms=42,unexpected_errors=0)
        if name.startswith('restore'):value.update(state='PAUSED',elapsed_s=2)
        path=root/(name+'.json');path.write_text(json.dumps(value));files[name]={'path':path.name,'sha256':file_hash(path)}
    manifest=dict(source_commit=sha,production_eligible=False,external_api_calls=0,ai_flags=dict(rules=False,classifier=False,dense_index=False,llm=False),files=files)
    return manifest

def test_b12_valid_complete_bundle(tmp_path):
    manifest=valid_bundle(tmp_path)
    assert check_bundle(tmp_path,manifest,'a'*40)['status']=='PASS'

@pytest.mark.parametrize('mutation',['source','hash','missing_case'])
def test_b12_specific_integrity_mutation(tmp_path,mutation):
    manifest=valid_bundle(tmp_path)
    assert check_bundle(tmp_path,manifest,'a'*40)['status']=='PASS'
    if mutation=='source':manifest['source_commit']='b'*40
    elif mutation=='hash':manifest['files']['cases']['sha256']='0'*64
    else:
        p=tmp_path/'cases.json';r=json.loads(p.read_text());r['cases'].pop();p.write_text(json.dumps(r));manifest['files']['cases']['sha256']=file_hash(p)
    with pytest.raises(ValueError):check_bundle(tmp_path,manifest,'a'*40)
