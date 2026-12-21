import hashlib
import json
from uuid import uuid4
from sqlalchemy import text


def release_fixture(conn):
    version='test_'+uuid4().hex
    conn.execute(text("INSERT INTO knowledge_releases(kb_version,prepared_by) VALUES (:v,'fixture-preparer')"),{'v':version})
    questions=[]
    for index in range(1,4):
        question='q_'+uuid4().hex;questions.append(question)
        conn.execute(text("""INSERT INTO question_bank(q_id,kb_version,ctx_rule_code,fact_id,trigger_pattern,question_vi,options)
          VALUES (:q,:v,:ctx,:fact,'{}'::jsonb,'Synthetic test question','["YES","NO","UNKNOWN","SKIPPED"]'::jsonb)"""),
          {'q':question,'v':version,'ctx':f'CTX_R{index:02}','fact':f'FACT_{index}'})
    digest=conn.execute(text('SELECT eng01_release_digest(:v)'),{'v':version}).scalar_one()
    conn.execute(text("SELECT eng01_publish_knowledge(:v,'fixture-reviewer',:h)"),{'v':version,'h':digest})
    return version,questions


def request_fixture(conn,score=.5,status='WARNING',*,make_session=True,ttl_seconds=590,caller_mode="kltn_workbench"):
    request='test_'+uuid4().hex;p1=str(uuid4());prediction=str(uuid4());source='src_'+uuid4().hex
    content='Synthetic investment content for transactional database tests only.'
    conn.execute(text("INSERT INTO analysis_requests(request_id,caller_mode,expires_at) VALUES (:r,:mode,clock_timestamp()+make_interval(secs=>:ttl))"),{'r':request,'ttl':ttl_seconds,'mode':caller_mode})
    expires=conn.execute(text('SELECT expires_at FROM analysis_requests WHERE request_id=:r'),{'r':request}).scalar_one()
    conn.execute(text("""INSERT INTO analysis_sources(source_id,request_id,kind,content,content_sha256,provenance,expires_at) VALUES (:s,:r,'TEXT',:text,:h,'["raw_text"]'::jsonb,:e)"""),
      {'s':source,'r':request,'text':content,'h':hashlib.sha256(content.encode()).hexdigest(),'e':expires})
    lineage=json.dumps({'model_sha256':'a'*64,'calibrator_sha256':'b'*64,'data_manifest_id':'synthetic-only','split_manifest_id':'synthetic-only'})
    if score is not None:
        conn.execute(text("""INSERT INTO model_predictions(prediction_id,request_id,p_calibrated,model_version,calibration_version,
          rulebase_version,preprocessor_version,extractor_version,lineage)
          VALUES (:p,:r,:v,'fixture-model','fixture-cal','fixture-rules','fixture-pre','fixture-extractor',CAST(:l AS JSONB))"""),
          {'p':prediction,'r':request,'v':score,'l':lineage})
    conn.execute(text("""INSERT INTO p1_assessments(p1_id,request_id,prediction_id,decision_status,decision_reason,calibrated_risk_score,
       policy_version,model_version,calibration_version,rulebase_version,preprocessor_version,extractor_version,provenance_snapshot)
       VALUES (:p,:r,:pred,:status,'SYNTHETIC_TEST',:v,'eng01-policy-1.0',:m,:c,'fixture-rules','fixture-pre','fixture-extractor',CAST(:snapshot AS JSONB))"""),
       {'p':p1,'r':request,'pred':prediction if score is not None else None,'status':status,'v':score,
        'm':'fixture-model' if score is not None else None,'c':'fixture-cal' if score is not None else None,
        'snapshot':json.dumps({'schema_version':1,'source_ids':[source]})})
    version,questions=release_fixture(conn) if make_session else (None,[])
    session=str(uuid4()) if make_session else None
    if session:
        conn.execute(text("""INSERT INTO verification_sessions(session_id,request_id,p1_id,ctx_policy_version,idempotency_key,payload_sha256,kb_version,question_snapshot)
         VALUES (:s,:r,:p,'fixture-ctx','fixture',:hash,:v,CAST(:q AS JSONB))"""),
         {'s':session,'r':request,'p':p1,'hash':'c'*64,'v':version,'q':json.dumps(questions)})
    return {'request_id':request,'p1_id':p1,'prediction_id':prediction,'source_id':source,'session_id':session,'kb_version':version,'questions':questions}


def insert_p1(conn,score=.5,status='WARNING'):
    row=request_fixture(conn,score,status)
    return row['request_id'],row['p1_id'],row['session_id']
