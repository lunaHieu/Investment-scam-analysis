from scripts.b12_evidence import check_bundle
import pytest
@pytest.mark.parametrize('patch',[{}, {'source_commit':'b'*40},{'production_eligible':True},{'external_api_calls':1},{'ai_flags':{'rules':True}}])
def test_incomplete_or_unsafe_bundle_rejected(tmp_path,patch):
    with pytest.raises((ValueError,KeyError)):check_bundle(tmp_path,patch,'a'*40)


import json
from pathlib import Path
from scripts.b12_evidence import file_hash

def valid_bundle(root):
    import xml.etree.ElementTree as ET
    from scripts.b11_statistics import statistics
    sha='a'*40
    inventory=json.loads(Path('tests/fixtures/delivery_b12/required_tests.json').read_text('utf8'))
    locked=json.loads(Path('tests/fixtures/delivery_b12/cases.json').read_text('utf8'))
    files={};receipts={}
    def put(name,value):
        path=root/(name+'.json');path.write_text(json.dumps(value));return {'path':path.name,'sha256':file_hash(path)}
    for name in ('unit','postgres','browser','cases','rehearsal','restore','performance'):
        tree=ET.Element('testsuites');suite=ET.SubElement(tree,'testsuite')
        for identity in inventory[name]:
            cls,test=identity.split('::',1);ET.SubElement(suite,'testcase',classname=cls,name=test)
        xml=root/(name+'.xml');ET.ElementTree(tree).write(xml)
        log=root/(name+'.log');log.write_text('Synthetic verifier unit fixture')
        value=dict(source_commit=sha,status='PASS',exit_code=0,command=['synthetic_unit_fixture'],junit=xml.name,junit_sha256=file_hash(xml),log=log.name,log_sha256=file_hash(log))
        receipts[name]=value;put(name+'-receipt',value)
    for name in ('unit','postgres','browser'):files[name]=put(name,receipts[name])
    files['cases']=put('cases',{**receipts['cases'],'cases':[dict(id=c['id'],status='PASS',evidence='cases.xml::test_locked_b12_case['+c['id']+']') for c in locked]})
    operations=[dict(action=a,phase=0 if a!='OLD_BACKUP_RESTORE_AFTER_DELETE_AND_TOKEN_REVOKE' else 2,elapsed_s=1 if a!='OLD_BACKUP_RESTORE_AFTER_DELETE_AND_TOKEN_REVOKE' else 605) for a in ('BROWSER_PAUSE_RESUME','FEEDBACK_QUARANTINED','WORKER_COMMITTED','OLD_BACKUP_RESTORE_AFTER_DELETE_AND_TOKEN_REVOKE')]
    browser_path=root/'live-browser.json';browser_path.write_text(json.dumps(dict(status='PASS',observations=list(range(5)))))
    operations.extend([dict(action='INTAKE_CORE_CONTEXT_HISTORY',elapsed_s=1,phase=0),dict(action='PAUSED_ADMISSION_DENIED',elapsed_s=301,phase=1,status=503,trace='fixture')])
    operations[0].update(evidence=browser_path.name,sha256=file_hash(browser_path))
    recovery=[]
    for i in (1,2):
        proof=root/f'recovery-{i}.json';proof.write_text(json.dumps(dict(source_commit=sha,status='PASS',state='PAUSED')))
        recovery.append({'path':proof.name,'sha256':file_hash(proof)})
    operations[3]['evidence']=recovery
    files['rehearsal']=put('rehearsal' ,dict(source_commit=sha,status='PASS',elapsed_s=1200,end_state='PAUSED',phases=[300,300,600],operations=operations,rows=[dict(trace=str(i),elapsed_s=i*10,phase=0 if i<30 else 1 if i<60 else 2) for i in range(121)]))
    protocol_path=Path('tests/fixtures/delivery_b11/latency_protocol.json');protocol=json.loads(protocol_path.read_text('utf8'))
    rows=[dict(kind=k,elapsed_ms=1,status=protocol['expected_status'].get(k,protocol['expected_status']['other']),expected_status=protocol['expected_status'].get(k,protocol['expected_status']['other']),trace_unavailable=False) for k,n in protocol['mix'].items() for _ in range(n)]
    files['performance']=put('performance',dict(source_commit=sha,status='PASS',sample_count=1000,rows=rows,protocol=protocol,protocol_sha256=file_hash(protocol_path),**statistics(rows,protocol)))
    for name in ('restore1','restore2'):files[name]=put(name,dict(source_commit=sha,status='PASS',state='PAUSED',elapsed_s=2))
    (root/'frontend.log').write_text('Synthetic frontend receipt')
    files['frontend']=put('frontend',dict(source_commit=sha,status='PASS',count=45,log_sha256=file_hash(root/'frontend.log')))
    return dict(source_commit=sha,production_eligible=False,external_api_calls=0,ai_flags=dict(rules=False,classifier=False,dense_index=False,llm=False),files=files)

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


@pytest.mark.parametrize('mutation',['missing_xml','skipped_case','duplicate_identity','wrong_case_locator'])
def test_b12_raw_execution_mutation_rejected(tmp_path,mutation):
    import xml.etree.ElementTree as ET
    manifest=valid_bundle(tmp_path)
    if mutation=='wrong_case_locator':
        p=tmp_path/'cases.json';r=json.loads(p.read_text());r['cases'][0]['evidence']='missing.xml';p.write_text(json.dumps(r));manifest['files']['cases']['sha256']=file_hash(p)
    else:
        p=tmp_path/'cases.xml'
        if mutation=='missing_xml':p.unlink()
        else:
            tree=ET.parse(p)
            if mutation=='skipped_case':ET.SubElement(tree.find('.//testcase'),'skipped')
            else:
                import copy
                tree.find('testsuite').append(copy.deepcopy(tree.find('.//testcase')))
            tree.write(p)
            r=json.loads((tmp_path/'cases.json').read_text());r['junit_sha256']=file_hash(p);(tmp_path/'cases.json').write_text(json.dumps(r));manifest['files']['cases']['sha256']=file_hash(tmp_path/'cases.json')
    with pytest.raises((ValueError,OSError)):check_bundle(tmp_path,manifest,'a'*40)
