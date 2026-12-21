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
