"""Executable assertions for the pre-implementation safety matrix (not ML quality)."""
import json
from hashlib import sha256
from datetime import datetime,timedelta,timezone
from uuid import uuid4
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import pytest
from sqlalchemy import text
from eng01.application import BackendError

def capability(n,db):
    from tests.test_b08_capabilities import registry,manifest,H
    from eng01.application import CapabilityService,RuntimeRegistry,ComponentRuntime,HealthService
    if n in ('off_no_construct','missing_unavailable','experimental_scoped','hash_mismatch','ready_profile'):
        kw,state={'off_no_construct':({'enabled':False},'OFF'),'missing_unavailable':({'adapter':False},'UNAVAILABLE'),
            'experimental_scoped':({'experimental':True},'EXPERIMENT_ONLY'),'hash_mismatch':({'digest':'b'*64},'UNAVAILABLE'),'ready_profile':({},'READY')}[n]
        out=CapabilityService(registry(**kw)).get_capabilities(manifest())[0];assert out.state==state;return out.state
    if n=='lexical_not_dense':
        from eng01.contracts import ComponentPin
        m=manifest().model_copy(update={'components':(*manifest().components,ComponentPin(name='dense',version='v1',profile='internal',sha256=H))})
        r=RuntimeRegistry();r.register(m,{'lexical':ComponentRuntime(True,object(),H),'dense':ComponentRuntime(False)},approved=True)
        out=CapabilityService(r).get_capabilities(m);assert [c.state for c in out]==['READY','OFF'];return 'LEXICAL_READY_DENSE_OFF'
    if n=='defaults_off':
        from eng01.infrastructure.config import Settings
        from eng01.infrastructure.fin_url_extractor import FinUrlExtractor
        s=Settings(_env_file=None);assert not s.llm_explanations and not s.batch_enabled and not s.backend_admin_enabled
        assert not any(r.enabled for r in FinUrlExtractor().readiness);return 'DEFAULTS_OFF'
    if n=='readonly_health':
        r=registry();before=dict(r._bindings);s=HealthService(lambda:{'ready':True},'test',capability_service=CapabilityService(r,manifest()))
        assert s.execute()['capabilities']['capabilities'][0]['state']=='READY' and r._bindings==before;return 'READ_ONLY'
    r=registry(approved=n!='missing_approval')
    with pytest.raises(ValueError):
        if n=='missing_approval':r.resolve('SOFTWARE_INTERNAL','test')
        elif n=='manifest_mismatch':r.resolve('SOFTWARE_INTERNAL','test','f'*64)
        elif n=='unknown_component':RuntimeRegistry().register(manifest(),{'foreign':ComponentRuntime(True)},approved=True)
        elif n=='duplicate_profile':r.register(manifest(),{},approved=True)
        else:raise AssertionError(n)
    return 'REJECTED'

def runtime(n,db):
    from tests.test_b08_runtime_postgres import bound
    from tests.test_core_021_postgres import owner_case
    from tests.test_core_020_b2_b3 import _c01_case
    from eng01.contracts import CoreEvaluate
    from eng01.application import CoreMissing,CoreConflict,b06_session,CoreSessionService
    if n=='medium_ml_off':
        from tests.test_core_020_b2_b3 import test_g04c_g04d_medium_off_ml_has_zero_ml_and_fusion_calls_and_policy_pending
        test_g04c_g04d_medium_off_ml_has_zero_ml_and_fusion_calls_and_policy_pending();return 'MEDIUM_AGENT_ML_NOT_RUN'
    if n=='high_agent':
        r=b06_session('c-c01','owner').evaluate_case(_c01_case(),owner_id='owner')
        assert r.targets[0].risk_level=='HIGH' and any(e.event_type=='AGENT' for e in r.trace);return 'HIGH_AGENT'
    if n=='reference_not_proof':
        from tests.test_core_024_reference import test_general_kn_cannot_replace_required_independent_kn_port
        test_general_kn_cannot_replace_required_independent_kn_port();return 'REFERENCE_NOT_INDEPENDENT_PROOF'
    row,token,_=owner_case(db[0]);svc=bound(db[1]);body=CoreEvaluate(expected_version=0,case_input=_c01_case())
    first=svc.execute('EVALUATE',row['request_id'],token,'start',body)
    if n=='restart_replay':assert bound(db[1]).execute('EVALUATE',row['request_id'],token,'start',body)==first;return 'EXACT_REPLAY'
    if n=='concurrent_write':
        row,token,_=owner_case(db[0])
        barrier=Barrier(2)
        def task(i):
            barrier.wait(3)
            try:return bound(db[1]).execute('EVALUATE',row['request_id'],token,'write'+str(i),body).state_version
            except CoreConflict:return 'CONFLICT'
        with ThreadPoolExecutor(2) as pool:out=list(pool.map(task,range(2)))
        assert sorted(map(str,out))==['1','CONFLICT'],out;return 'ONE_CAS_WINNER'
    if n in ('expired_token','revoked_token'):
        with db[0].begin() as c:c.execute(text('UPDATE case_principals SET '+("expires_at=clock_timestamp()-interval '1 second'" if n=='expired_token' else 'revoked=true')+' WHERE credential_sha256=:h'),{'h':sha256(token.encode()).hexdigest()})
        with pytest.raises(CoreMissing):svc.execute('READ',row['request_id'],token)
    elif n=='foreign_owner':
        _,other,_=owner_case(db[0])
        with pytest.raises(CoreMissing):svc.execute('READ',row['request_id'],other)
    elif n=='stale_revision':
        with pytest.raises(CoreConflict):svc.execute('EVALUATE',row['request_id'],token,'stale',body)
    elif n=='binding_changed':
        from tests.test_b08_capabilities import manifest
        changed=bound(db[1],manifest().model_copy(update={'policy_version':'changed'}));assert changed.execute('READ',row['request_id'],token)==first
        with pytest.raises(CoreConflict):changed.execute('EVALUATE',row['request_id'],token,'changed',body)
    elif n=='target_scope':
        data=svc.timeline(row['request_id'],token)
        assert all(t.target_id!='foreign' for t in data.targets)
    elif n=='missing_dependency':
        broken=CoreSessionService(svc.store,lambda *args:(_ for _ in ()).throw(ValueError('Missing artifact')))
        from eng01.application import CoreUnavailable
        with pytest.raises(CoreUnavailable):broken.execute('EVALUATE',row['request_id'],token,'missing',body.model_copy(update={'expected_version':1}))
    else:raise AssertionError(n)
    return 'DENIED_OR_UNAVAILABLE'

def admin(n,db):
    from tests.test_b08_release_admin_postgres import operator,knowledge_document
    from tests.test_b08_capabilities import manifest
    from eng01.application import ReleaseAdminService
    from eng01.infrastructure.release_admin_store import PostgresReleaseAdminStore
    raw=PostgresReleaseAdminStore(db[1]);svc=ReleaseAdminService(raw);a,actor=operator(db,() if n=='no_grant' else ('KN_PREPARE','KN_REVIEW','RELEASE_ADMIN','OPS_READ'));b,_=operator(db)
    subject='case-'+uuid4().hex;kind='KN' if n in ('rights_expired','revoke_published','rollback_revoked') else 'PRODUCT'
    doc=knowledge_document() if kind=='KN' else manifest().model_copy(update={'release_id':subject}).model_dump(mode='json')
    payload={'document':doc,'expected_revision':0,'reason_code':'TEST'}
    if n=='fake_actor':
        with pytest.raises(ValueError):svc.execute('CREATE',a,kind,subject,{**payload,'actor':str(uuid4())})
        return 'CLIENT_ACTOR_REJECTED'
    if n=='product_no_activate':
        doc['activation_record_id']='client-record'
        with pytest.raises(BackendError):svc.execute('CREATE',a,kind,subject,payload)
        return 'ACTIVATION_REJECTED'
    if n=='rights_expired':
        doc['rights_until']=(datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat()
        with pytest.raises(BackendError,match='RIGHTS_EXPIRED'):svc.execute('CREATE',a,kind,subject,payload)
        return 'RIGHTS_EXPIRED'
    if n=='no_grant':
        with pytest.raises(BackendError,match='FORBIDDEN'):svc.execute('CREATE',a,kind,subject,payload)
        return 'FORBIDDEN'
    row=svc.execute('CREATE',a,kind,subject,payload)
    def command(action,who,**kw):return svc.execute(action,who,kind,subject,{'expected_revision':row['revision'],'expected_digest':row['digest'],'reason_code':'TEST',**kw})
    if n=='stale_revision':
        with pytest.raises(BackendError,match='CONFLICT'):command('SUBMIT',a,expected_revision=0)
        return 'CONFLICT'
    row=command('SUBMIT',a)
    if n=='self_review':
        with pytest.raises(BackendError,match='FORBIDDEN'):command('APPROVE',a)
        return 'SELF_REVIEW_FORBIDDEN'
    if n=='reject_candidate':
        row=command('REJECT',b);assert row['state']=='REJECTED'
        with pytest.raises(BackendError):command('PUBLISH',b)
        return 'REJECTED_NOT_PUBLISHED'
    if n=='concurrent_review':
        c,_=operator(db);barrier=Barrier(2)
        def attempt(who):
            barrier.wait(3)
            try:return command('APPROVE',who)['state']
            except BackendError as exc:return exc.code
        with ThreadPoolExecutor(2) as pool:values=list(pool.map(attempt,(b,c)))
        assert sorted(values)==['APPROVED','CONFLICT'];return 'ONE_REVIEW_WINNER'
    row=command('APPROVE',b)
    if n=='changed_digest':
        previous=dict(row);doc['policy_version']='changed';row=command('EDIT',a,document=doc);assert row['state']=='DRAFT'
        with pytest.raises(BackendError,match='CONFLICT'):svc.execute('PUBLISH',b,kind,subject,{'expected_revision':previous['revision'],'expected_digest':previous['digest'],'reason_code':'TEST'})
        return 'STALE_APPROVAL_REJECTED'
    row=command('PUBLISH',b);assert row['state']=='PUBLISHED'
    if n=='approve_publish':
        loaded=raw.resolve(subject,row['digest']);assert loaded['release_id']==subject and loaded['activation_record_id'] is None;return 'PUBLISHED_NOT_ACTIVATED'
    row=command('REVOKE',b);assert row['state']=='REVOKED' and raw.ticket(subject) is None
    if n=='rollback_revoked':
        with pytest.raises(BackendError):command('ROLLBACK',b)
    else:assert n=='revoke_published'
    return 'REVOKED_UNREADABLE'

def batch(n,db):
    from eng01.application.batch import parse_csv,export_csv
    from tests.test_b08_batch_postgres import setup_batch,worker,CSV
    if n=='valid_bom':assert len(parse_csv(b'\xef\xbb\xbf'+CSV))==1;return 'BOM_ACCEPTED'
    if n=='row_boundary':
        body=b'row_id,text,url\n'+b''.join(f'{i},hello,\n'.encode() for i in range(100));assert len(parse_csv(body))==100
        with pytest.raises(BackendError):parse_csv(body+b'101,hello,\n')
        return '100_ACCEPT_101_REJECT'
    if n=='byte_boundary':
        body=b'row_id,text,url\n'+b''.join(f'{i},'.encode()+b'x'*9990+b',\n' for i in range(100))
        body=body.replace(b'0,',b'0,'+b'x'*(1000000-len(body)),1);assert len(body)==1000000 and len(parse_csv(body))==100
        with pytest.raises(BackendError):parse_csv(body+b' ')
        return '1000000_ACCEPT_OVER_REJECT'
    if n in ('invalid_header','duplicate_row'):
        body=b'wrong,text,url\n1,hi,\n' if n=='invalid_header' else b'row_id,text,url\n1,a,\n1,b,\n'
        with pytest.raises(BackendError):parse_csv(body)
        return 'INVALID'
    if n=='formula_escape':
        rows=[{'row_id':p+'=1','status':'INVALID','error_code':None,'result':None} for p in ('',' ','\t','\r')]
        value=export_csv(rows);assert value.count("'")==4;return 'ESCAPED'
    store,svc,receipt,token,owner=setup_batch(db,CSV+b'2,,\n' if n=='row_invalid' else CSV)
    try:
        if n=='row_invalid':
            worker(db,store).tick();rows=svc.access(token,receipt.job_id)['rows'];assert rows[1]['status']=='INVALID' and rows[0]['result']['request_id'];return 'ROW_ISOLATION'
        if n=='idempotent':assert svc.create(token,CSV,'upload').job_id==receipt.job_id;return 'SAME_JOB'
        if n=='key_conflict':
            with pytest.raises(BackendError,match='CONFLICT'):svc.create(token,CSV+b'2,hello,\n','upload')
            return 'CONFLICT'
        if n=='quota':
            svc.create(token,CSV,'second')
            with pytest.raises(BackendError,match='QUOTA'):svc.create(token,CSV,'third')
            return 'OWNER_QUOTA_TWO'
        if n=='cancel_restart':
            claim=store.claim();assert claim['job_id']==receipt.job_id
            assert svc.access(token,receipt.job_id,'CANCEL')['status']=='CANCELLED'
            assert store.finish(claim,'FAILED','PROCESSING_UNAVAILABLE',None,None)
            assert store.claim().get('empty') and svc.access(token,receipt.job_id)['status']=='CANCELLED';return 'CANCEL_PRESERVED'
        assert n=='expired_export'
        with db[0].begin() as c:c.execute(text("UPDATE batch_jobs SET expires_at=clock_timestamp()-interval '1 second' WHERE job_id=CAST(:j AS uuid)"),{'j':receipt.job_id})
        with pytest.raises(BackendError):svc.export(token,receipt.job_id)
        return 'EXPIRED_NO_EXPORT'
    finally:
        with db[0].begin() as c:
            c.execute(text("UPDATE batch_jobs SET expires_at=clock_timestamp()-interval '1 second' WHERE principal_id=CAST(:p AS uuid)"),{'p':owner});c.execute(text('SELECT eng01_backend_purge(100)'))

def operations(n,db):
    from tests.test_b08_release_admin_postgres import operator
    from tests.test_b08_batch_postgres import setup_batch,worker
    from eng01.application import OperationsService,CaseAccessService
    from eng01.infrastructure.operation_store import PostgresOperationStore
    from eng01.infrastructure.verification_pilot import PilotVerificationStore
    if n=='restore_expired':
        from tests.b08_restore_drill import restore_drill
        return restore_drill(db)
    if n in ('expired_read','purge_raw','cancel_inflight','delete_read','no_raw_export'):
        store,svc,r,token,owner=setup_batch(db)
        if n=='delete_read':
            worker(db,store).tick();rid=svc.access(token,r.job_id)['rows'][0]['result']['request_id']
            CaseAccessService(PilotVerificationStore(lambda:db[1])).execute('DELETE',token,rid)
            assert svc.access(token,r.job_id)['rows'][0]['result'] is None;return 'DELETED_NO_CACHED_RESULT'
        if n=='cancel_inflight':
            claim=store.claim();svc.access(token,r.job_id,'CANCEL');store.finish(claim,'FAILED','PROCESSING_UNAVAILABLE',None,None)
            assert svc.access(token,r.job_id)['status']=='CANCELLED';return 'CANCELLED'
        with db[0].begin() as c:
            c.execute(text("UPDATE batch_jobs SET expires_at=clock_timestamp()-interval '1 second' WHERE job_id=CAST(:j AS uuid)"),{'j':r.job_id})
            if n in ('purge_raw','restore_expired'):c.execute(text('SELECT eng01_backend_purge(100)'))
        assert svc.access(token,r.job_id)['rows']==[]
        with pytest.raises(BackendError):svc.export(token,r.job_id)
        return 'RAW_UNREADABLE'
    token,_=operator(db);route='/matrix-'+uuid4().hex;store=PostgresOperationStore(db[1]);svc=OperationsService(store)
    if n=='unauthorized':
        with pytest.raises(BackendError):svc.execute('bad',{})
        return 'FORBIDDEN'
    if n=='empty_rate':assert svc.execute(token,{'route':route})['error_rate'] is None;return 'NULL_DENOMINATOR'
    trace=str(uuid4());store.observe(credential=token,trace_id=trace,method='GET',route=route,status=200,duration_ms=1.25)
    data=svc.execute(token,{'route':route})
    if n=='filters_equal':assert data['total']==len(data['items'])==1 and data['errors']==0;return 'FILTERS_EQUAL'
    if n=='trace_sanitized':assert 'credential' not in json.dumps(data) and data['items'][0]['phase']=='HTTP_HANDLER';return 'NO_RAW_METADATA'
    if n=='duration_real':
        from time import sleep
        from fastapi.testclient import TestClient
        from eng01.application import HealthService,AnalysisService
        from eng01.interfaces.http import create_app
        def probe():sleep(.01);return {'ready':True}
        app=create_app(HealthService(probe,'test'),AnalysisService(),operations_service=svc)
        response=TestClient(app).get('/api/v1/scam/health')
        with db[0].connect() as c:actual=c.execute(text('SELECT duration_ms FROM backend_request_traces WHERE trace_id=CAST(:id AS uuid)'),{'id':response.headers['X-Request-ID']}).scalar_one()
        assert actual>=10;return 'HTTP_HANDLER_MEASURED'
    assert n=='metadata_ttl'
    with db[0].begin() as c:
        c.execute(text("UPDATE backend_request_traces SET created_at=clock_timestamp()-interval '8 days' WHERE trace_id=CAST(:id AS uuid)"),{'id':trace});c.execute(text('SELECT eng01_backend_purge(1000)'))
    assert svc.execute(token,{'route':route})['total']==0;return 'TRACE_EXPIRED'

def mfi(n,db):
    from tests.test_b08_mfi import response,context
    from eng01.contracts import EngineResponse,Source,AnalysisChannel
    from eng01.integrations.mfi import to_analysis_channel,MfiEng01Adapter
    r=response();ctx=context()
    if n in ('completed','degraded'):
        if n=='degraded':r=r.model_copy(update={'status':'DEGRADED'})
        out=to_analysis_channel(r,context=ctx);assert out.score==r.p1_assessment.calibrated_risk_score and out.priority=='MEDIUM';return out.status
    if n=='abstained':
        raw=r.model_dump(mode='json');raw.update(status='ABSTAINED',abstention_guidance={'reason_code':'MODEL_UNCERTAINTY','explanation':'More context is needed.'})
        raw['p1_assessment']['decision_status']='ABSTAINED'
        out=to_analysis_channel(EngineResponse.model_validate(raw),context=ctx)
        assert all(getattr(out,k) is None for k in ('score','score_type','priority','threshold')) and not out.evidence and not out.attributions;return 'ABSTAINED_NULL_PROJECTION'
    if n in ('emoji','combining','bad_span','missing_source','source_mapping'):
        raw=r.model_dump(mode='json');text='😀 promise' if n!='combining' else 'e\u0301 promise';start=text.index('promise')
        raw['xai_tier1']['evidence_spans']=[dict(span_id='e',source_id='text',rule_id='FIN_R01',rulebase_version='r1',type='FINANCIAL_CLAIM',matched_text='promise',start_idx=start,end_idx=start+7,severity='MEDIUM')]
        ctx=context(sources=(Source(source_id='text',kind='TEXT',content='wrong' if n=='bad_span' else text),),source_map=() if n=='missing_source' else (('text','mapped'),))
        out=to_analysis_channel(EngineResponse.model_validate(raw),context=ctx)
        if n in ('bad_span','missing_source'):assert not out.evidence and 'INVALID_LOCATOR' in out.warnings
        else:assert out.evidence[0].source_id=='mapped' and out.evidence[0].loc.start_char==len(text[:start].encode('utf-16-le'))//2
        return 'LOCATOR_VALIDATED'
    if n in ('missing_probability','foreign_scope','closed_schema'):
        with pytest.raises(ValueError):
            if n=='missing_probability':EngineResponse.model_validate({**r.model_dump(mode='json'),'p1_assessment':{'decision_status':'WARNING','decision_reason':'TEST'}})
            elif n=='foreign_scope':to_analysis_channel(r,context=context(scope='eng02'))
            else:AnalysisChannel.model_validate({**to_analysis_channel(r,context=ctx).model_dump(mode='json'),'agent':{}})
        return 'INVALID_PROJECTION_REJECTED'
    if n=='no_llm':
        class Client:
            calls=0
            def execute(self,payload):assert payload.include_explanation is False;self.calls+=1;return r
        client=Client();out=MfiEng01Adapter(client).analyze_with_metadata('test',None,context=ctx)
        assert client.calls==1 and out.internal_response==r and out.channel.score==r.p1_assessment.calibrated_risk_score;return 'NO_EXPLANATION_CALL'
    raise AssertionError(n)

RUNNERS={'capability':capability,'runtime':runtime,'admin':admin,'batch':batch,'operations':operations,'mfi':mfi}
def run(case,db):return RUNNERS[case['family']](case['scenario'],db)
