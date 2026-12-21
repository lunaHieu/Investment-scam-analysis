from fastapi.testclient import TestClient
from eng01.application import HealthService,AnalysisService
from eng01.interfaces.http import create_app
def test_ingress_trace_id_survives_validation_and_records_no_payload():
    class Trace:
        rows=[]
        def observe(self,**row):self.rows.append(row)
    trace=Trace();app=create_app(HealthService(lambda:{'ready':True},'test'),AnalysisService(),operations_service=trace)
    client=TestClient(app);response=client.post('/api/v1/scam/analyze',json={'text':{'private':'do not log'}})
    assert response.status_code==422 and response.headers['X-Request-ID']
    assert trace.rows[0]['trace_id']==response.headers['X-Request-ID']
    assert trace.rows[0]['duration_ms']>0 and 'private' not in str(trace.rows)
    assert trace.rows[0]['stop_code']=='VALIDATION_ERROR'

def test_trace_uses_remaining_half_second_instead_of_fixed_tenth():
    from time import sleep,monotonic
    class Trace:
        def observe(self,**row):sleep(.12)
    app=create_app(HealthService(lambda:{'ready':True},'test'),AnalysisService(),operations_service=Trace())
    before=monotonic();response=TestClient(app).get('/api/v1/scam/health')
    assert response.status_code==200 and response.headers.get('X-Trace-Status') is None
    assert monotonic()-before<.6

def test_core_postcommit_consumes_server_deadline_without_reset():
    from time import monotonic
    from datetime import datetime,timezone
    from eng01.application import b06_service
    from eng01.application.operation_budget import operation_deadline
    from eng01.contracts import CoreEvaluate,CoreExplain,Explanation
    from tests.test_core_021_service import Store
    from tests.test_core_020_b2_b3 import _c01_case
    core=b06_service(Store());first=core.execute('EVALUATE','req','token','start',CoreEvaluate(expected_version=0,case_input=_c01_case()))
    observed=[]
    class Runtime:
        def now(self):return datetime.now(timezone.utc)
        def explain(self,request,**kw):observed.append(kw['timeout_s']);return Explanation(generation_mode='DETERMINISTIC_FALLBACK')
    core.explanation_factory=lambda *args:Runtime();core.explanation_data_grant=lambda case:True
    token=operation_deadline.set(monotonic()+.7)
    try:core.explain('req','token',CoreExplain(expected_version=1,target_id=first.result.targets[0].target_id))
    finally:operation_deadline.reset(token)
    assert len(observed)==1 and 0<observed[0]<.7
