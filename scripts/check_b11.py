"""Reproduce the internal software candidate from git archive, using cached tools only."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import time
from uuid import uuid4
import xml.etree.ElementTree as ET
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.check_product_release import REQUIRED_GATES, check_release, file_hash, policy_digest


def dump(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def write_receipt(output,name,value):
    path=output/(name+'-receipt.json')
    dump(path,value)
    return {'gate':name,'path':path.name,'sha256':file_hash(path)}


def environment():
    allowed={'PATH','PATHEXT','SYSTEMROOT','WINDIR','COMSPEC','USERPROFILE','LOCALAPPDATA','APPDATA',
             'TEMP','TMP','HOMEDRIVE','HOMEPATH','PROGRAMFILES','PROGRAMFILES(X86)','SYSTEMDRIVE'}
    return {k:v for k,v in os.environ.items() if k.upper() in allowed}


def junit_commands(path,results):
    root=ET.Element('testsuites');suite=ET.SubElement(root,'testsuite',name='b11-commands')
    for name,code in results:
        case=ET.SubElement(suite,'testcase',classname='b11.commands',name=name)
        if code:ET.SubElement(case,'failure',message='Command failed; inspect bounded private log')
    ET.ElementTree(root).write(path,encoding='utf8',xml_declaration=True)


def frontend_names(tap):
    return re.findall(r'^# Subtest: (.+)$',tap,re.M)


def preflight(root):
    if platform.python_version()!='3.13.2':raise RuntimeError('B11 verified interpreter pin is Python 3.13.2')
    versions={}
    for line in (root/'requirements.lock.txt').read_text('utf8').splitlines():
        if '==' not in line:continue
        name,pin=line.split('==',1);actual=importlib.metadata.version(name)
        if actual!=pin:raise RuntimeError('Pinned dependency mismatch: '+name)
        versions[name]=actual
    return {'python':platform.python_version(),'platform':platform.platform(),'packages':versions,
            'dependency_environment':'REUSED_PIN_MATCHED_NOT_FRESH_INSTALL',
            'frontend_dependencies':'REUSED_NODE_MODULES_JUNCTION','remote_ci':'CONFIGURED_NOT_RUN'}


def execute(root,output,sha):
    env=environment()
    env.update(PYTHONPATH=os.pathsep.join((str(root/'src'),str(root))),PYTHONUTF8='1',
        ENG01_PROJECT_ROOT=str(root),ENG01_B11_SOURCE_COMMIT=sha,ENG01_B11_EVIDENCE_DIR=str(output),
        ENG01_LLM_EXPLANATIONS='false',ENG01_AGENT_KNOWLEDGE_PREVIEW='false')
    info=preflight(root);node=shutil.which('node')
    if node is None:raise RuntimeError('Existing Node required')
    info['node']=subprocess.check_output([node,'--version'],text=True).strip()
    expected_node='v22.20.0'
    if info['node']!=expected_node:raise RuntimeError('B11 benchmark Node pin mismatch')
    info['container_image']=json.loads((root/'infrastructure/images.lock.json').read_text('utf8'))
    docker=['docker','--host','npipe:////./pipe/dockerDesktopLinuxEngine']
    image=subprocess.check_output(docker+['inspect','--format','{{.Config.Image}}','eng01-local-postgres-1'],text=True,timeout=20).strip()
    if image!=info['container_image']['postgres_image']:raise RuntimeError('Cached PostgreSQL image pin mismatch')
    info['resolved_image_id']=subprocess.check_output(docker+['image','inspect','--format','{{.Id}}',image],text=True,timeout=20).strip()
    dump(output/'environment.json',info)
    python=[sys.executable,'-B'];receipts=[]
    def gate(name,commands,*,pytest_xml=False,extra_env=None,frontend=False):
        results=[];start=time.monotonic();gate_env={**env,**(extra_env or {})}
        with (output/(name+'.log')).open('w',encoding='utf8') as stream:
            for argv in commands:
                result=subprocess.run(argv,cwd=root/'frontend' if frontend else root,env=gate_env,
                    stdout=stream,stderr=subprocess.STDOUT,timeout=1800)
                results.append((' '.join(argv[1:]),result.returncode))
                if result.returncode:break
        code=results[-1][1]
        if not pytest_xml:junit_commands(output/(name+'.xml'),results)
        receipt={'source_commit':sha,'gate':name,'exit_code':code,'argv':commands[0],
            'commands':commands,'elapsed_s':time.monotonic()-start,'junit':name+'.xml',
            'junit_sha256':file_hash(output/(name+'.xml')) if (output/(name+'.xml')).is_file() else '0'*64,
            'log':name+'.log','log_sha256':file_hash(output/(name+'.log'))}
        if name=='performance' and (output/'performance.json').is_file():
            receipt['performance']={'path':'performance.json','sha256':file_hash(output/'performance.json')}
        receipts.append(write_receipt(output,name,receipt))
        print(name,'exit',code,flush=True)
        if code:raise RuntimeError('Gate failed: '+name+'; inspect '+str(output/(name+'.log')))
    def pytest_command(name,arguments,db=False):
        args=arguments+['--junitxml='+str(output/(name+'.xml')),'-o','junit_family=xunit1']
        return python+(['scripts/check_core021.py','--log-dir',str(output/(name+'-db')),'--'] if db else [])+(['-m','pytest'] if not db else [])+args
    contracts_before={p.name:p.read_text('utf8') for p in (root/'contracts').glob('*.json')}
    gate('static',[python+['-m','eng01.architecture_check'],python+['-m','eng01.export_contracts'],python+['scripts/sync_doc_tables.py','--check']])
    if contracts_before!={p.name:p.read_text('utf8') for p in (root/'contracts').glob('*.json')}:raise RuntimeError('Generated contracts differ from source commit')
    gate('unit',[pytest_command('unit',['-q','-m','not integration'])],pytest_xml=True)
    gate('postgres',[pytest_command('postgres',['-q','-m','integration'],True)],pytest_xml=True)
    frontend_tests=json.loads((root/'frontend/package.json').read_text('utf8'))['scripts']['test'].split()[1:]
    # Node TAP remains in its log; JUnit conversion uses actual TAP test totals below.
    gate('frontend',[[node,*frontend_tests],[node,'node_modules/typescript/bin/tsc','--noEmit'],[node,'node_modules/vite/bin/vite.js','build']],frontend=True)
    tap=(output/'frontend.log').read_text('utf8')
    total=re.search(r'^# tests (\d+)$',tap,re.M);passed=re.search(r'^# pass (\d+)$',tap,re.M)
    if total is None or passed is None or int(total[1])!=int(passed[1]) or int(passed[1])<45:raise RuntimeError('Frontend TAP incomplete')
    names=frontend_names(tap)
    if len(names)!=int(passed[1]) or len(set(names))!=len(names):raise RuntimeError('Missing or duplicate frontend test identities')
    junit_commands(output/'frontend.xml',[(name,0) for name in names]+[('typecheck',0),('build',0)])
    frontend_receipt=json.loads((output/'frontend-receipt.json').read_text('utf8'));frontend_receipt['junit_sha256']=file_hash(output/'frontend.xml')
    next(r for r in receipts if r['gate']=='frontend').update(write_receipt(output,'frontend',frontend_receipt))
    gate('browser',[pytest_command('browser',['tests/test_core_022_browser_e2e.py','tests/test_b10_browser.py','tests/test_b11_system_browser.py','tests/test_b11_legacy_browser.py','-q'],True)],pytest_xml=True)
    gate('trajectories',[pytest_command('trajectories',['tests/test_delivery_b11.py','-q'],True)],pytest_xml=True)
    gate('performance',[pytest_command('performance',['tests/test_b11_performance_postgres.py','-q'],True)],pytest_xml=True,extra_env={'ENG01_B11_BENCHMARK':'1'})
    gate('restore',[pytest_command('restore',['tests/test_b11_restore_postgres.py','-q'],True)],pytest_xml=True)
    gate('smoke',[pytest_command('smoke',['tests/test_b11_smoke_postgres.py','-q'],True)],pytest_xml=True)
    pins=['tests/fixtures/delivery_b11/cases.json','tests/fixtures/delivery_b11/lock.json',
          'tests/fixtures/delivery_b11/required_tests.json',
          'tests/fixtures/delivery_b11/latency_protocol.json','tests/fixtures/delivery_b11/allowed_skips.json',
          'requirements.lock.txt','frontend/package-lock.json','contracts/ReleaseEvidence.schema.json','infrastructure/images.lock.json']
    pins += [p.relative_to(root).as_posix() for p in (root/'migrations/versions').glob('*') if p.is_file()]
    package(root,output,sha)
    manifest={'schema_version':'b11-evidence-1','source_commit':sha,'profile':'SOFTWARE_INTERNAL',
        'policy_sha256':policy_digest(),'flags':{'rules':False,'classifier':False,'dense':False,'llm':False},
        'gates':receipts,'pins':{p:file_hash(root/p) for p in pins},'environment':info,
        'artifacts':{name:file_hash(output/name) for name in ('runtime-source.zip','package.json')},
        'remote_ci':'CONFIGURED_NOT_RUN','production_eligible':False}
    dump(output/'manifest.json',manifest)
    result=check_release(manifest,output,expected_commit=sha)
    dump(output/'gate-result.json',result)
    if result['status']!='PASS':raise RuntimeError('Evidence gate blocked: '+str(result['errors']))
    return result


def package(root,output,sha):
    """Runtime source only. Evaluation texts, credentials, dumps and artifacts excluded."""
    files=[]
    for prefix in ('src','migrations','contracts','frontend/src','frontend/public','requirements'):
        base=root/prefix
        if base.exists():files += [p for p in base.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc','.pyo')]
    for name in ('pyproject.toml','requirements.lock.txt','alembic.ini','frontend/package.json','frontend/package-lock.json','frontend/index.html','frontend/tsconfig.json','frontend/vite.config.ts'):
        if (root/name).is_file():files.append(root/name)
    with zipfile.ZipFile(output/'runtime-source.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(set(files)):archive.write(path,path.relative_to(root).as_posix())
        archive.writestr('CANDIDATE.txt',f'Internal source candidate {sha}\nAI components OFF. Not production qualified.\nReproduce using scripts/check_b11.py from this git commit with the pinned existing environment.\n')
    dump(output/'package.json',{'source_commit':sha,'sha256':file_hash(output/'runtime-source.zip'),
         'files':len(set(files)),'dependencies_included':False,'deployment_ready':False})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'reports/local'/('b11-'+uuid4().hex))
    args=parser.parse_args();output=args.output.resolve()
    if not output.is_relative_to(ROOT/'reports/local') or output.exists():raise SystemExit('Use a new reports/local directory')
    sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    if subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=ROOT,text=True).strip():raise SystemExit('Commit tracked changes before verification')
    if os.getenv('GITHUB_SHA') and os.environ['GITHUB_SHA']!=sha:raise SystemExit('Prepared runner checkout differs from requested GitHub SHA')
    output.mkdir(parents=True);source=output/'source';source.mkdir()
    archive=output/'source.tar'
    subprocess.run(['git','archive','--format=tar','--output',str(archive),sha],cwd=ROOT,check=True,timeout=60)
    with tarfile.open(archive) as tar:tar.extractall(source,filter='data')
    modules=(ROOT/'frontend/node_modules').resolve();link=source/'frontend/node_modules'
    if not modules.is_dir():raise SystemExit('Existing frontend dependency cache required')
    # Native PowerShell creates only a junction inside the new owned archive.
    subprocess.run(['powershell.exe','-NoProfile','-Command',
        "New-Item -ItemType Junction -Path $env:B11_LINK -Target $env:B11_TARGET | Out-Null"],
        env={**environment(),'B11_LINK':str(link),'B11_TARGET':str(modules)},check=True,capture_output=True)
    child_env=environment();child_env['PYTHONPATH']=str(source/'src')+os.pathsep+str(source)
    # The child imports checker/policy from the archived commit, never this mutable checkout.
    run=subprocess.run([sys.executable,'-B',str(source/'scripts/check_b11.py'),'--execute-archive',str(output),sha],cwd=source,env=child_env,timeout=10800)
    return run.returncode


if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[1]=='--execute-archive':
        try:print(json.dumps(execute(ROOT,Path(sys.argv[2]),sys.argv[3]),indent=2))
        except Exception as error:print(str(error),file=sys.stderr);raise SystemExit(1)
    else:raise SystemExit(main())
