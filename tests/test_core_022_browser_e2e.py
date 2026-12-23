"""Actual frontend → Vite proxy → FastAPI → PostgreSQL with explicit test-only Agent."""
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
from threading import Thread
import time
import urllib.request
from uuid import uuid4

import pytest
import uvicorn
from dataclasses import asdict
from sqlalchemy import text

from eng01.application import (AnalysisService, HealthService, CoreSessionService, CoreSession,
    RoutingConfig, AgentOutput, CaseAssessmentService, CaseAccessService)
from eng01.infrastructure.config import Settings
from eng01.infrastructure.postgres import check_database, make_rule_extractor
from eng01.infrastructure.verification_pilot import PilotVerificationStore
from eng01.infrastructure.core_session_store import PostgresCoreSessionStore
from eng01.interfaces.http import create_app
from tests.test_core_021_postgres import db
from tests.test_verification_api import make_principal

pytestmark=[pytest.mark.integration,pytest.mark.skipif(not os.getenv("ENG01_CORE_TEST_RUNTIME_URL"),reason="Dedicated browser+PostgreSQL harness")]


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        return sock.getsockname()[1]


@pytest.mark.parametrize("provider",["scripted","context","reference","b09","b09-facts"])
def test_browser_through_real_api_and_postgres(db,provider,monkeypatch):
    admin,runtime=db
    root=Path(__file__).resolve().parents[1]
    vite=root/"frontend/node_modules/vite/bin/vite.js"
    assert vite.is_file(),"Use the existing approved node_modules; do not install packages"
    node=shutil.which("node")
    assert node
    output=root/"reports/local/core022/real-browser"/uuid4().hex
    output.mkdir(parents=True)
    class Followup:
        def review(self,target,**kw):
            field=next((x for x in ("source","time","recipient") if x not in kw["asked_fields"]),"recipient")
            return AgentOutput("NEEDS_INPUT",proposed_question_field=field)
    def session(case_id,owner_id):
        return CoreSession(case_id,owner_id,config=RoutingConfig(ml_enabled=False),agent_port=Followup())
    if provider=="context":
        from eng01.application import context_session
        session=context_session
    if provider=="reference":
        from eng01.application.core_reference_agent import reference_factory
        from eng01.application import AgentKnowledgeService
        from tests.test_core_024_postgres import retriever
        session=reference_factory(AgentKnowledgeService(retriever(runtime)))
    store=PilotVerificationStore(lambda:runtime)
    settings=Settings(_env_file=None)
    extractor=make_rule_extractor()
    analysis=AnalysisService(engine_version="core022-e2e",extractor=extractor)
    app=create_app(health_service=HealthService(engine_version="core022-e2e",
        database_probe=lambda:check_database(settings),rule_coverage=tuple(asdict(v) for v in extractor.readiness)),
        analysis_service=analysis,case_access_service=CaseAccessService(store),
        assessment_service=CaseAssessmentService(store,analysis),
        core_session_service=CoreSessionService(PostgresCoreSessionStore(runtime),session))
    if provider.startswith("b09"):
        from eng01.bootstrap import create_application
        if provider == "b09-facts":
            from eng01.application import b06_service
            monkeypatch.setattr("eng01.bootstrap.reference_service",
                                lambda store, knowledge, **options: b06_service(store,knowledge=knowledge))
        u=runtime.url
        app=create_application(settings_override=Settings(_env_file=None,db_host=u.host,db_port=u.port,
            db_user=u.username,db_name=u.database,db_password=u.password,core_sessions=True,
            agent_verification=True,agent_knowledge_preview=False))
    sock=socket.socket();sock.bind(("127.0.0.1",0))
    api_port=sock.getsockname()[1]
    server=uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=api_port,log_level="error",access_log=False))
    thread=Thread(target=lambda:server.run(sockets=[sock]),daemon=True);thread.start()
    process=None
    try:
        for _ in range(100):
            if server.started:break
            time.sleep(.05)
        assert server.started
        owner,credential=make_principal(admin)
        body=json.dumps({"text":"😀 Chuyên viên tư vấn A mời đầu tư gói Alpha-01. Bên mời nói có thể rút vốn sau kỳ hạn. Xin kiểm tra thêm điều kiện rút và người nhận."}).encode()
        request=urllib.request.Request(f"http://127.0.0.1:{api_port}/api/v1/scam/case-assessments",data=body,
            headers={"Content-Type":"application/json","Authorization":"Bearer "+credential,"Idempotency-Key":"browser-intake"},method="POST")
        with urllib.request.urlopen(request,timeout=10) as response:
            intake=json.load(response)
        request_id=intake["request_id"]
        vite_port=free_port()
        system_keys={"PATH","PATHEXT","SYSTEMROOT","WINDIR","COMSPEC","USERPROFILE","LOCALAPPDATA","APPDATA",
                     "TEMP","TMP","HOMEDRIVE","HOMEPATH","PROGRAMFILES","PROGRAMFILES(X86)","SYSTEMDRIVE"}
        env={k:v for k,v in os.environ.items() if k.upper() in system_keys}
        env.update(ENG01_B09_FACTS=str(provider=="b09-facts").lower(),ENG01_API_TARGET=f"http://127.0.0.1:{api_port}",
                   ENG01_VITE_CACHE=str(output/"vite-cache"),
                   ENG01_WORKBENCH_URL=f"http://127.0.0.1:{vite_port}",
                   ENG01_BROWSER_ARTIFACTS=str(output),ENG01_E2E_TOKEN=credential,ENG01_E2E_REQUEST=request_id,ENG01_E2E_CONTEXT=str(provider in ("context","reference")).lower(),ENG01_E2E_REFERENCE=str(provider=="reference").lower())
        with (output/"vite.txt").open("w",encoding="utf8") as log:
            process=subprocess.Popen([node,str(vite),"--host","127.0.0.1","--port",str(vite_port),"--strictPort","--configLoader","native"],
                cwd=root/"frontend",env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0)
            for _ in range(150):
                try:
                    with urllib.request.urlopen(env["ENG01_WORKBENCH_URL"],timeout=.3):break
                except OSError:
                    assert process.poll() is None,"Vite failed; see private harness log"
                    time.sleep(.05)
            else:raise AssertionError("Vite did not become ready")
            run=subprocess.run([node,"tests/delivery-user-browser.mjs" if provider.startswith("b09") else "tests/core-real-browser.mjs"],cwd=root/"frontend",env=env,
                capture_output=True,text=True,encoding="utf8",timeout=70)
        (output/"browser.txt").write_text(run.stdout+run.stderr,encoding="utf8")
        assert run.returncode==0,run.stdout+run.stderr
        if provider.startswith("b09"):
            report=json.loads((output/"observations.json").read_text("utf8"))
            if provider=="b09-facts":
                assert report["fact_changed"]
                return
            with admin.connect() as c:
                assert c.execute(text("SELECT count(*) FROM case_assessments WHERE principal_id=CAST(:owner AS uuid)"),{"owner":owner}).scalar_one()==3
                assert c.execute(text("SELECT count(*) FROM core_commands WHERE request_id=:r"),{"r":report["request"]}).scalar_one()==2
            return
        with admin.connect() as c:
            assert c.execute(text("SELECT count(*) FROM core_commands WHERE request_id=:r"),{"r":request_id}).scalar_one()==3
            snapshot=c.execute(text("SELECT snapshot FROM core_sessions WHERE request_id=:r"),{"r":request_id}).scalar_one()
            assert snapshot["context"]["config"]["ml_enabled"] is False
            if provider in ("context","reference"):
                assert snapshot["context"]["config"]["agent_version"]==("core-context-kn-1" if provider=="reference" else "core-context-1")
                assert any(e["event_type"]=="CONTEXT_REVIEW" for e in snapshot["state"]["trace"])
            assert snapshot["state"]["turns_used"]<=3
    finally:
        if process is not None:
            process.terminate()
            try:process.wait(timeout=5)
            except subprocess.TimeoutExpired:process.kill();process.wait(timeout=5)
        server.should_exit=True;thread.join(timeout=10);sock.close()
