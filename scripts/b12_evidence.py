"""Verify B12 receipts against a committed source and locked scenarios."""
import hashlib,json,re
from pathlib import Path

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
    cases=documents['cases'].get('cases',[])
    locked=json.loads((Path(__file__).resolve().parents[1]/'tests/fixtures/delivery_b12/cases.json').read_text('utf8'))
    if {r['id'] for r in cases}!={r['id'] for r in locked} or len(cases)!=60 or any(r['status']!='PASS' or not r.get('evidence') for r in cases):raise ValueError('Incomplete cases')
    rehearsal=documents['rehearsal']
    if rehearsal.get('elapsed_s',0)<1200 or rehearsal.get('end_state')!='PAUSED' or rehearsal.get('phases')!=[300,300,600]:raise ValueError('Incomplete rehearsal')
    if len(rehearsal.get('rows',[]))!=121 or any(not r.get('trace') for r in rehearsal['rows']):raise ValueError('Missing rehearsal probes')
    perf=documents['performance']
    if perf.get('sample_count')!=1000 or perf.get('upper_95_ms',float('inf'))>500 or perf.get('unexpected_errors',1)!=0:raise ValueError('Performance gate')
    for key in ('restore1','restore2'):
        if documents[key].get('state')!='PAUSED' or documents[key].get('elapsed_s',float('inf'))>1800:raise ValueError('Restore gate')
    return {'status':'PASS','source_commit':source_commit,'production_eligible':False}
