"""Real model-disabled intake, CORE, context and history for the rehearsal."""
from eng01.contracts import CoreEvaluate
from tests.test_core_020_b2_b3 import _c01_case

def run_case_flow(client,token):
    headers={'Authorization':'Bearer '+token,'Idempotency-Key':'rehearsal-intake'}
    payload={'text':'Synthetic investment offer for internal software rehearsal. '*20}
    intake=client.post('/api/v1/scam/case-assessments',headers=headers,json=payload)
    assert intake.status_code==200,intake.text
    row=intake.json();request_id=row['request_id']
    case=_c01_case().model_copy(update={'case_id':request_id})
    route='/internal/v1/core/cases/'+request_id+'/session'
    core=client.post(route,headers={**headers,'Idempotency-Key':'rehearsal-core'},json=CoreEvaluate(expected_version=0,case_input=case).model_dump(mode='json'))
    assert core.status_code==200,core.text
    result=core.json()
    question=next((t.get('pending_question_id') for t in result['result']['targets'] if t.get('pending_question_id')),None)
    if question:
        answered=client.post(route+'/answers',headers={**headers,'Idempotency-Key':'rehearsal-answer'},json={'expected_version':result['state_version'],'question_id':question,'answer_value':'UNKNOWN'})
        assert answered.status_code==200,answered.text
    history=client.get(route+'/timeline',headers=headers)
    assert history.status_code==200,history.text
    return {'request_id':request_id,'intake_status':row['state'],'core_status':core.status_code,'history_status':history.status_code,'context_answered':question is not None}
