"""Run B12 from git archive with local cached tools and isolated databases."""
import argparse,hashlib,json,os,shutil,subprocess,sys,tarfile,time
from pathlib import Path
from uuid import uuid4
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'src'))
from scripts.check_b11 import environment,preflight,frontend_names
from scripts.b12_evidence import check_bundle,file_hash

def dump(path,value):Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf8')
DATABASE_STAGES=frozenset({'rehearsal','restore','performance','cases','postgres','browser'})
def stage_command(python,name,args,output):
    if name not in DATABASE_STAGES|{'unit'}:raise ValueError('Unknown test stage')
    prefix=['scripts/check_core021.py','--log-dir',str(output/(name+'-db')),'--'] if name in DATABASE_STAGES else ['-m','pytest']
    return python+prefix+args

def execute(output,sha):
    env=environment();env.update(PYTHONPATH=os.pathsep.join((str(ROOT/'src'),str(ROOT))),PYTHONUTF8='1',ENG01_PROJECT_ROOT=str(ROOT),ENG01_B12_SOURCE_COMMIT=sha,ENG01_B12_EVIDENCE_DIR=str(output),ENG01_B11_SOURCE_COMMIT=sha,ENG01_B11_EVIDENCE_DIR=str(output),ENG01_LLM_EXPLANATIONS='false')
    dump(output/'environment.json',preflight(ROOT))
    lock=json.loads((ROOT/'tests/fixtures/delivery_b12/lock.json').read_text('utf8'))
    if file_hash(ROOT/'tests/fixtures/delivery_b12/cases.json')!=lock['sha256']:raise ValueError('Scenario lock mismatch')
    python=[sys.executable,'-B'];receipts={}
    def run(name,args,*,extra=None):
        xml=output/(name+'.xml');log=output/(name+'.log');started=time.monotonic()
        command=stage_command(python,name,args,output)+['--basetemp='+str(output/('tmp-'+name)),'--junitxml='+str(xml),'-o','junit_family=xunit1']
        with log.open('w',encoding='utf8') as f:r=subprocess.run(command,cwd=ROOT,env={**env,**(extra or {})},stdout=f,stderr=subprocess.STDOUT,timeout=2400)
        if r.returncode:raise RuntimeError(name+' failed; inspect '+str(log))
        tree=ET.parse(xml);cases=tree.findall('.//testcase')
        if not cases or tree.findall('.//failure') or tree.findall('.//error'):raise ValueError('Invalid test receipt '+name)
        allowed=json.loads((ROOT/'tests/fixtures/delivery_b11/allowed_skips.json').read_text('utf8')).get(name,[])
        if any(c.find('skipped') is not None and c.attrib.get('classname','')+'::'+c.attrib['name'] not in allowed for c in cases):raise ValueError('Required test skipped in '+name)
        identities=[c.attrib.get('classname','')+'::'+c.attrib['name'] for c in cases]
        if len(identities)!=len(set(identities)):raise ValueError('Duplicate test identity')
        doc=dict(status='PASS',exit_code=0,source_commit=sha,elapsed_s=time.monotonic()-started,count=len(cases),skipped=len(tree.findall('.//skipped')),test_identities=identities,junit=xml.name,junit_sha256=file_hash(xml),log=log.name,log_sha256=file_hash(log),command=command)
        dump(output/(name+'-receipt.json'),doc);receipts[name]=doc;print(name,'PASS',len(cases),flush=True)
        return doc
    # The real-time stage runs first so the final locked case checks can inspect it.
    run('rehearsal',['tests/test_b12_rehearsal_postgres.py','-q'],extra={'ENG01_B12_REHEARSAL':'1'})
    run('restore',['tests/test_b12_restore_postgres.py','-q'])
    run('performance',['tests/test_b12_performance_postgres.py','-q'],extra={'ENG01_B11_BENCHMARK':'1'})
    run('cases',['tests/test_delivery_b12.py','-q'],extra={'ENG01_B12_ACCEPTANCE':'1'})
    run('unit',['-q','-m','not integration'])
    run('postgres',['-q','-m','integration','--ignore=tests/test_delivery_b12.py','--ignore=tests/test_b12_rehearsal_postgres.py','--ignore=tests/test_b12_performance_postgres.py'])
    run('browser',['tests/test_b12_pilot_browser.py','-q'])
    node=shutil.which('node')
    if subprocess.check_output([node,'--version'],text=True).strip()!='v22.20.0':raise ValueError('Node pin mismatch')
    commands=[['-m','eng01.architecture_check'],['-m','eng01.export_contracts'],['scripts/sync_doc_tables.py','--check']]
    before={p.name:p.read_text('utf8') for p in (ROOT/'contracts').glob('*.json')}
    for args in commands:subprocess.run(python+args,cwd=ROOT,env=env,check=True,timeout=60)
    if before!={p.name:p.read_text('utf8') for p in (ROOT/'contracts').glob('*.json')}:raise ValueError('Generated contract mismatch')
    frontend=json.loads((ROOT/'frontend/package.json').read_text('utf8'))['scripts']['test'].split()[1:]
    with (output/'frontend.log').open('w',encoding='utf8') as f:
        for args in (frontend,['node_modules/typescript/bin/tsc','--noEmit'],['node_modules/vite/bin/vite.js','build']):
            subprocess.run([node,*args],cwd=ROOT/'frontend',env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=120)
    names=frontend_names((output/'frontend.log').read_text('utf8'))
    if len(names)!=45 or len(set(names))!=45:raise ValueError('Frontend inventory mismatch')
    dump(output/'frontend-receipt.json',dict(status='PASS',source_commit=sha,count=45,log_sha256=file_hash(output/'frontend.log')))
    cases_xml=ET.parse(output/'cases.xml')
    observed=[t for t in cases_xml.findall('.//testcase') if t.find('skipped') is None]
    locked=json.loads((ROOT/'tests/fixtures/delivery_b12/cases.json').read_text('utf8'))
    case_rows=[]
    for case in locked:
        matches=[t for t in observed if t.attrib['name'].endswith('['+case['id']+']')]
        if len(matches)!=1:raise ValueError('Missing required case '+case['id'])
        case_rows.append(dict(id=case['id'],status='PASS',evidence='cases.xml::'+matches[0].attrib['name']))
    dump(output/'cases.json',{**receipts['cases'],'cases':case_rows})
    files={}
    for name,path in dict(unit='unit-receipt.json',postgres='postgres-receipt.json',browser='browser-receipt.json',frontend='frontend-receipt.json',performance='performance.json',restore1='restore-1.json',restore2='restore-2.json',rehearsal='rehearsal.json',cases='cases.json').items():
        files[name]={'path':path,'sha256':file_hash(output/path)}
    manifest=dict(source_commit=sha,production_eligible=False,external_api_calls=0,ai_flags=dict(rules=False,classifier=False,dense_index=False,llm=False),files=files)
    dump(output/'manifest.json',manifest);dump(output/'gate.json',check_bundle(output,manifest,sha))
    return 0

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();output=a.output.resolve()
    if not output.is_relative_to(ROOT/'reports/local') or output.exists():raise ValueError('Use a new local evidence directory')
    sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    if subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=ROOT,text=True).strip():raise ValueError('Commit tracked edits first')
    output.mkdir(parents=True);source=output/'source';source.mkdir();archive=output/'source.tar'
    subprocess.run(['git','archive','--format=tar','--output',str(archive),sha],cwd=ROOT,check=True)
    with tarfile.open(archive) as t:t.extractall(source,filter='data')
    subprocess.run(['powershell.exe','-NoProfile','-Command','New-Item -ItemType Junction -Path $env:B12_LINK -Target $env:B12_TARGET | Out-Null'],env={**environment(),'B12_LINK':str(source/'frontend/node_modules'),'B12_TARGET':str(ROOT/'frontend/node_modules')},capture_output=True,check=True)
    child=environment();child['PYTHONPATH']=str(source/'src')+os.pathsep+str(source)
    return subprocess.run([sys.executable,'-B',str(source/'scripts/check_b12.py'),'--execute-archive',str(output),sha],cwd=source,env=child,timeout=10800).returncode
if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[1]=='--execute-archive':raise SystemExit(execute(Path(sys.argv[2]),sys.argv[3]))
    raise SystemExit(main())
