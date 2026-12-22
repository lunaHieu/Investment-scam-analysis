"""Locked local API latency experiment; not model latency or production capacity."""
import os,json,random,math,platform
from pathlib import Path
from time import perf_counter
from concurrent.futures import ThreadPoolExecutor
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from eng01 import bootstrap
from eng01.infrastructure.config import Settings
from tests.test_core_021_postgres import db,owner_case
from tests.test_core_020_b2_b3 import _c01_case
from tests.test_b08_release_admin_postgres import operator
from tests.test_b08_batch_postgres import setup_batch
pytestmark=[pytest.mark.integration,pytest.mark.skipif(os.getenv('ENG01_B11_BENCHMARK')!='1' or not os.getenv('ENG01_CORE_TEST_RUNTIME_URL'),reason='Explicit locked B11 isolated API benchmark')]

def test_b12_locked_non_model_api_latency(db,monkeypatch,request):
    protocol=json.loads(Path('tests/fixtures/delivery_b11/latency_protocol.json').read_text('utf8'))
    u=db[1].url
    settings=Settings(_env_file=None,db_host=u.host,db_port=u.port,db_name=u.database,db_user=u.username,db_password=u.password,
        core_sessions=True,backend_admin_enabled=True,batch_enabled=True,agent_knowledge_preview=False)
    monkeypatch.setattr(bootstrap,'Settings',lambda:settings)
    app=bootstrap.create_application();row,owner_token,_=owner_case(db[0]);ops_token,actor=operator(db)
    _,batch_service,batch, batch_token,_=setup_batch(db)
    request.addfinalizer(lambda:batch_service.access(batch_token,batch.job_id,'CANCEL'))
    with db[0].begin() as c:c.execute(text("""INSERT INTO backend_request_traces(trace_id,principal_id,method,route,status,duration_ms)
      SELECT gen_random_uuid(),CAST(:p AS uuid),'GET','/benchmark-record',200,.25 FROM generate_series(1,1000)"""),{'p':actor})
    core=f"/internal/v1/core/cases/{row['request_id']}/session"
    from eng01.application import PilotOperationsService
    from eng01.infrastructure.pilot_operations_store import PostgresPilotOperationsStore
    from eng01.contracts import PilotControl
    pilot=PilotOperationsService(PostgresPilotOperationsStore(db[1]))
    with db[0].begin() as c:c.exec_driver_sql('DELETE FROM pilot_events; DELETE FROM pilot_state')
    pilot.control(ops_token,'benchmark-resume',PilotControl(action='RESUME',expected_epoch=0,reason_code='BENCHMARK'))
    def cleanup_pilot():
        with db[0].begin() as c:c.exec_driver_sql('DELETE FROM pilot_events; DELETE FROM pilot_state')
    request.addfinalizer(cleanup_pilot)
    with TestClient(app) as client:
        opened=client.post(core,headers={'Authorization':'Bearer '+owner_token,'Idempotency-Key':'benchmark-start'},json={'expected_version':0,'case_input':_c01_case().model_dump(mode='json')})
        assert opened.status_code==200,opened.text
        routes={'capabilities':('/api/v1/scam/capabilities',None),'core_read':(core,owner_token),'core_timeline':(core+'/timeline',owner_token),
            'batch_read':('/api/v1/scam/batches/'+batch.job_id,batch_token),'batch_list':('/api/v1/scam/batches',batch_token),
            'ops_summary':('/internal/v1/ops/requests/summary?route=/benchmark-record',ops_token),'admin_summary':('/internal/v1/admin/workspace',ops_token),'invalid_input':('/api/v1/scam/analyze',owner_token)}
        mix=[kind for kind,count in protocol['mix'].items() for _ in range(count)];random.Random(protocol['seed']).shuffle(mix)
        def invoke(kind):
            url,token=routes[kind];headers={'Authorization':'Bearer '+token} if token else {}
            started=perf_counter()
            response=client.post(url,json={'text':{'invalid':'SYNTHETIC'}},headers=headers) if kind=='invalid_input' else client.get(url,params={'section':'ops','search':'b11-empty-locked'},headers=headers) if kind=='admin_summary' else client.get(url,headers=headers)
            return {'kind':kind,'elapsed_ms':(perf_counter()-started)*1000,'status':response.status_code,'expected_status':422 if kind=='invalid_input' else 200,'trace_id':response.headers.get('X-Request-ID'),'trace_unavailable':response.headers.get('X-Trace-Status')=='UNAVAILABLE'}
        for kind in mix[:protocol['warmup']]:invoke(kind)
        rows=[];clusters=[]
        with ThreadPoolExecutor(protocol['concurrency']) as pool:
            for offset in range(0,len(mix),protocol['per_batch']):
                batch_rows=list(pool.map(invoke,mix[offset:offset+protocol['per_batch']]))
                rows.extend(batch_rows);clusters.append([r['elapsed_ms'] for r in batch_rows])
    def percentile(values,p):return sorted(values)[math.ceil(p*len(values))-1]
    rng=random.Random(protocol['seed']);bounds=[]
    for _ in range(protocol['bootstrap_resamples']):bounds.append(percentile([v for group in rng.choices(clusters,k=len(clusters)) for v in group],.95))
    p95=percentile([r['elapsed_ms'] for r in rows],.95);upper=percentile(bounds,.95)
    mismatches=[i for i,r in enumerate(rows) if r['status']!=(422 if r['kind']=='invalid_input' else 200)]
    trace_losses=sum(r['trace_unavailable'] for r in rows)
    result={'source_commit':os.getenv('ENG01_B11_SOURCE_COMMIT','DEVELOPMENT_NOT_ACCEPTANCE'),'protocol':protocol,'sample_count':len(rows),'unexpected_errors':len(mismatches),'error_upper95':1-.05**(1/len(rows)) if not mismatches else 1.,'protocol_sha256':__import__('hashlib').sha256(Path('tests/fixtures/delivery_b11/latency_protocol.json').read_bytes()).hexdigest(),'p95_ms':p95,'upper_95_ms':upper,
        'max_ms':max(r['elapsed_ms'] for r in rows),'status_mismatch_indices':mismatches,'trace_unavailable':trace_losses,'hardware':{'platform':platform.platform(),'processor':platform.processor(),'logical_cpus':os.cpu_count()},
        'rows':rows,'status':'PASS' if not mismatches and not trace_losses and upper<=protocol['threshold_ms'] else 'NOT_QUALIFIED'}
    path=Path(os.getenv('ENG01_B11_EVIDENCE_DIR','reports/local/b11'));path.mkdir(parents=True,exist_ok=True)
    (path/'performance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    assert len(rows)==1000 and len(clusters)==100 and not mismatches
    assert 1-.05**(1/len(rows))<=.01
    assert not trace_losses and upper<=protocol['threshold_ms'],{'p95_ms':p95,'upper_95_ms':upper,'trace_unavailable':trace_losses}
