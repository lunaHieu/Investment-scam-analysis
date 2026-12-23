"""Admin browser against actual local API/PostgreSQL; no provider."""
import json,os,shutil,socket,subprocess,time,urllib.request
from pathlib import Path
from threading import Thread
from uuid import uuid4
import pytest,uvicorn
from eng01.bootstrap import create_application
from eng01.infrastructure.config import Settings
from eng01.application import AdminWorkbenchService
from eng01.infrastructure.admin_workbench_store import PostgresAdminWorkbenchStore
from tests.test_core_021_postgres import db,owner_case
from tests.test_b08_release_admin_postgres import operator
pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Dedicated B10 browser')]
def run_pilot_browser(db,*,preserve_pilot=False):
    root=Path.cwd();token,actor=operator(db)
    svc=AdminWorkbenchService(PostgresAdminWorkbenchStore(db[1]))
    for kind in ('model','data','integration'):
        svc.register(token,dict(kind=kind,id='browser-'+kind,provenance='SYNTHETIC',rights_record='Own fixture',metadata={'status':'NOT_RUN'}))
    for name,threshold in [('one',60),('two',80)]:
        svc.register(token,dict(kind='policy',id=name,provenance='SYNTHETIC',rights_record='Own fixture',metadata={'medium':30,'high':threshold}))
    _,batch_owner,_=owner_case(db[0])
    other,_=operator(db)
    from tests.test_b10_review_regressions import feedback_case
    row,reviewer,review_token,feedback=feedback_case(db)
    u=db[1].url
    cfg=Settings(_env_file=None,db_host=u.host,db_port=u.port,db_name=u.database,db_user=u.username,db_password=u.password,
        backend_admin_enabled=True,batch_enabled=True,agent_verification=True,core_sessions=True,agent_knowledge_preview=False,internal_pilot_enabled=True)
    app=create_application(settings_override=cfg)
    sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    server=uvicorn.Server(uvicorn.Config(app,log_level='error',access_log=False));thread=Thread(target=lambda:server.run(sockets=[sock]),daemon=True);thread.start()
    with socket.socket() as s:s.bind(('127.0.0.1',0));feport=s.getsockname()[1]
    output=root/'reports/local/b11-browser'/uuid4().hex;output.mkdir(parents=True)
    env={k:v for k,v in os.environ.items() if k.upper() in {'PATH','PATHEXT','SYSTEMROOT','WINDIR','COMSPEC','USERPROFILE','LOCALAPPDATA','APPDATA','TEMP','TMP','HOMEDRIVE','HOMEPATH','PROGRAMFILES','PROGRAMFILES(X86)','SYSTEMDRIVE'}}
    env.update(ENG01_API_TARGET=f'http://127.0.0.1:{port}',ENG01_VITE_CACHE=str(output/'cache'),ENG01_WORKBENCH_URL=f'http://127.0.0.1:{feport}',ENG01_BROWSER_ARTIFACTS=str(output),ENG01_B10_TOKEN=token,ENG01_B10_BATCH_OWNER=batch_owner,ENG01_B10_REVIEWER=other,ENG01_B10_FEEDBACK_TOKEN=review_token,
        ENG01_B10_FEEDBACK_ID=feedback['feedback_id'],ENG01_B10_SUBJECT='ui-'+uuid4().hex)
    process=None
    try:
        with (output/'vite.log').open('w') as log:
            process=subprocess.Popen([shutil.which('node'),'node_modules/vite/bin/vite.js','--host','127.0.0.1','--port',str(feport),'--strictPort','--configLoader','native'],cwd=root/'frontend',env=env,stdout=log,stderr=log)
            for _ in range(100):
                try:urllib.request.urlopen(env['ENG01_WORKBENCH_URL'],timeout=.3);break
                except OSError:time.sleep(.05)
            run=subprocess.run([shutil.which('node'),'tests/pilot-browser.mjs'],cwd=root/'frontend',env=env,capture_output=True,text=True,encoding='utf8',timeout=100)
        (output/'browser.log').write_text(run.stdout+run.stderr,'utf8')
        assert run.returncode==0,run.stdout+run.stderr
        result=json.loads((output/'results.json').read_text('utf8'))
        assert result['status']=='PASS' and len(result['observations'])==5
    finally:
        if process:process.terminate();process.wait(timeout=10)
        server.should_exit=True;thread.join(timeout=10);sock.close()
        if not preserve_pilot:
            with db[0].begin() as c:c.exec_driver_sql('DELETE FROM pilot_events; DELETE FROM pilot_state')

    return {'artifact':str(output/'results.json'),'sha256':__import__('hashlib').sha256((output/'results.json').read_bytes()).hexdigest()}

def test_b12_pilot_browser(db):run_pilot_browser(db)
