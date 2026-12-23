"""Verify B12 receipts against a committed source and locked scenarios."""
import hashlib,json,re
from pathlib import Path
import xml.etree.ElementTree as ET

def file_hash(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check_bundle(root,manifest,source_commit):
    root=Path(root).resolve()
    if not re.fullmatch('[a-f0-9]{40}',source_commit) or manifest.get('source_commit')!=source_commit:raise ValueError('Source mismatch')
    if manifest.get('production_eligible') is not False or manifest.get('external_api_calls')!=0:raise ValueError('Invalid eligibility')
    if manifest.get('ai_flags')!={'rules':False,'classifier':False,'dense_index':False,'llm':False}:raise ValueError('AI defaults mismatch')
    files=manifest.get('files',{})
    required={'unit','postgres','browser','frontend','performance','restore1','restore2','rehearsal','cases'}
    if set(files)!=required:raise ValueError('Required evidence missing')
    documents={}
    for key,item in files.items():
        path=(root/item['path']).resolve()
        if not path.is_relative_to(root) or path.is_symlink() or file_hash(path)!=item['sha256']:raise ValueError('Evidence integrity mismatch')
        doc=json.loads(path.read_text('utf8'))
        if doc.get('source_commit')!=source_commit or doc.get('status')!='PASS':raise ValueError('Receipt mismatch')
        documents[key]=doc
    repo=Path(__file__).resolve().parents[1]
    inventory=json.loads((repo/'tests/fixtures/delivery_b12/required_tests.json').read_text('utf8'))
    allowed=json.loads((repo/'tests/fixtures/delivery_b11/allowed_skips.json').read_text('utf8'))
    def checked(path,checksum):
        target=(root/path).resolve()
        if not target.is_relative_to(root) or target.is_symlink() or file_hash(target)!=checksum:raise ValueError('Raw evidence mismatch')
        return target
    def verify_execution(name,receipt):
        if receipt.get('exit_code')!=0 or not receipt.get('command'):raise ValueError('Missing successful command')
        checked(receipt['log'],receipt['log_sha256'])
        tree=ET.parse(checked(receipt['junit'],receipt['junit_sha256']))
        tests=tree.findall('.//testcase');ids=[t.get('classname','')+'::'+t.get('name','') for t in tests]
        if set(ids)!=set(inventory[name]) or len(ids)!=len(set(ids)):raise ValueError('Required identities mismatch')
        if tree.findall('.//failure') or tree.findall('.//error'):raise ValueError('Failed raw tests')
        if any(t.find('skipped') is not None and t.get('classname','')+'::'+t.get('name','') not in allowed.get(name,[]) for t in tests):raise ValueError('Required test skipped')
        return tree
    for name in ('unit','postgres','browser'):verify_execution(name,documents[name])
    raw_cases=verify_execution('cases',documents['cases'])
    for name in ('restore','performance','rehearsal'):
        receipt=json.loads((root/(name+'-receipt.json')).read_text('utf8'))
        if receipt.get('source_commit')!=source_commit or receipt.get('status')!='PASS':raise ValueError('Missing stage receipt')
        verify_execution(name,receipt)
    frontend=documents['frontend']
    checked('frontend.log',frontend['log_sha256'])
    if frontend.get('count')!=45:raise ValueError('Frontend execution incomplete')
    cases=documents['cases'].get('cases',[])
    locked=json.loads((Path(__file__).resolve().parents[1]/'tests/fixtures/delivery_b12/cases.json').read_text('utf8'))
    if {r['id'] for r in cases}!={r['id'] for r in locked} or len(cases)!=60 or any(r['status']!='PASS' or not r.get('evidence') for r in cases):raise ValueError('Incomplete cases')
    case_names={t.get('name') for t in raw_cases.findall('.//testcase') if t.find('skipped') is None}
    if any(r['evidence']!='cases.xml::test_locked_b12_case['+r['id']+']' or 'test_locked_b12_case['+r['id']+']' not in case_names for r in cases):raise ValueError('Case evidence does not resolve')
    rehearsal=documents['rehearsal']
    if rehearsal.get('elapsed_s',0)<1200 or rehearsal.get('end_state')!='PAUSED' or rehearsal.get('phases')!=[300,300,600]:raise ValueError('Incomplete rehearsal')
    if len(rehearsal.get('rows',[]))!=121 or any(not r.get('trace') for r in rehearsal['rows']):raise ValueError('Missing rehearsal probes')
    for i,row in enumerate(rehearsal['rows']):
        expected_phase=0 if i<30 else 1 if i<60 else 2
        if row.get('phase')!=expected_phase or not i*10<=row.get('elapsed_s',-1)<i*10+30:raise ValueError('Rehearsal schedule mismatch')
    required_actions={'INTAKE_CORE_CONTEXT_HISTORY','PAUSED_ADMISSION_DENIED','BROWSER_PAUSE_RESUME','FEEDBACK_QUARANTINED','WORKER_COMMITTED','OLD_BACKUP_RESTORE_AFTER_DELETE_AND_TOKEN_REVOKE'}
    if not required_actions<={op.get('action') for op in rehearsal.get('operations',[])}:raise ValueError('Missing recovery lifecycle')
    for operation in rehearsal['operations']:
        if operation.get('action') in required_actions:
            if operation['action']=='BROWSER_PAUSE_RESUME':
                browser=json.loads(checked(operation['evidence'],operation['sha256']).read_text('utf8'))
                if browser.get('status')!='PASS' or len(browser.get('observations',[]))!=5:raise ValueError('Missing live browser evidence')
            elapsed=operation.get('elapsed_s',-1)
            if operation.get('action')=='OLD_BACKUP_RESTORE_AFTER_DELETE_AND_TOKEN_REVOKE':
                if len(operation.get('evidence',[]))!=2:raise ValueError('Missing recovery restore evidence')
                for item in operation['evidence']:
                    doc=json.loads(checked(item['path'],item['sha256']).read_text('utf8'))
                    if doc.get('status')!='PASS' or doc.get('source_commit')!=source_commit or doc.get('state')!='PAUSED':raise ValueError('Recovery restore mismatch')
                if not 600<=elapsed<1200 or operation.get('phase')!=2:raise ValueError('Recovery outside scheduled phase')
            elif operation.get('action')=='PAUSED_ADMISSION_DENIED':
                if not 300<=elapsed<600 or operation.get('phase')!=1 or operation.get('status')!=503 or not operation.get('trace'):raise ValueError('Missing actual admission failure')
            elif not 0<=elapsed<300 or operation.get('phase')!=0:raise ValueError('Normal operation outside scheduled phase')
    from scripts.check_product_release import performance_valid
    perf=documents['performance']
    if not performance_valid(perf):raise ValueError('Raw performance does not reproduce')
    if perf.get('sample_count')!=1000 or perf.get('upper_95_ms',float('inf'))>500 or perf.get('unexpected_errors',1)!=0:raise ValueError('Performance gate')
    for key in ('restore1','restore2'):
        if documents[key].get('state')!='PAUSED' or documents[key].get('elapsed_s',float('inf'))>1800:raise ValueError('Restore gate')
    return {'status':'PASS','source_commit':source_commit,'production_eligible':False}
