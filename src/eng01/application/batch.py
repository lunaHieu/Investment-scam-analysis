"""Bounded CSV intake and one-row durable processing; never generate explanations."""
import csv,io,json
from unicodedata import category
from hashlib import sha256
from eng01.contracts import AssessmentCreate,BatchReceipt,CaseInput,CaseSource,CoreEvaluate,Source
from .backend_errors import BackendError,checked

def parse_csv(body):
    if not isinstance(body,bytes) or not 0<len(body)<=1000000:raise BackendError('INVALID')
    try:
        reader=csv.reader(io.StringIO(body.decode('utf-8-sig'),newline=''),strict=True)
        if next(reader,None)!=['row_id','text','url']:raise BackendError('INVALID')
        result=[];seen=set()
        for row in reader:
            if len(row)!=3 or len(result)>=100:raise BackendError('INVALID')
            key,text,url=row
            if not 1<=len(key)<=64 or any(ord(c)<32 for c in key) or key in seen:raise BackendError('INVALID')
            seen.add(key);payload=None;error=None
            try:payload=AssessmentCreate(text=text or None,url=url or None,include_explanation=False).model_dump(mode='json')
            except ValueError:error='VALIDATION_ERROR'
            result.append({'row_id':key,'payload':payload,'error_code':error})
        if not result:raise BackendError('INVALID')
        return result
    except (UnicodeDecodeError,csv.Error):raise BackendError('INVALID') from None

def export_csv(rows):
    out=io.StringIO(newline='');writer=csv.writer(out);writer.writerow(('row_id','status','error_code','request_id'))
    def safe(value):
        value=str(value or '')
        index=0
        while index<len(value) and (value[index].isspace() or category(value[index]) in ('Cf','Cc')):index+=1
        stripped=value[index:]
        return "'"+value if stripped.startswith(('=','+','-','@')) or value.startswith(('\t','\r','\n')) else value
    for row in rows:
        result=row.get('result') or {}
        writer.writerow(tuple(safe(v) for v in (row['row_id'],row['status'],row.get('error_code'),result.get('request_id'))))
    return out.getvalue()

class BatchService:
    def __init__(self,store,binding):self.store,self.binding=store,dict(binding)
    def create(self,credential,csv_bytes,idempotency_key):
        if not isinstance(idempotency_key,str) or not 1<=len(idempotency_key)<=128:raise BackendError('INVALID')
        rows=parse_csv(csv_bytes)
        return BatchReceipt.model_validate(checked(self.store.create(credential,idempotency_key,csv_bytes,rows,self.binding)))
    def access(self,credential,job_id=None,action='READ'):return checked(self.store.access(credential,job_id,action))
    def export(self,credential,job_id,status=None):
        data=self.access(credential,job_id)
        if data['status']=='EXPIRED':raise BackendError('NOT_FOUND')
        if status is not None and status not in ('QUEUED','RUNNING','COMPLETED','INVALID','UNAVAILABLE','FAILED','CANCELLED','EXPIRED'):raise BackendError('INVALID')
        return export_csv([r for r in data['rows'] if status is None or r['status']==status])

class BatchWorker:
    def __init__(self,store,assessment,*,binding,core=None):
        self.store,self.assessment,self.binding,self.core=store,assessment,dict(binding),core
    def tick(self):
        claim=checked(self.store.claim())
        if claim.get('empty'):return False
        status,error,result,request_id='FAILED','PROCESSING_UNAVAILABLE',None,None
        try:
            if claim['binding']!=self.binding:raise BackendError('RELEASE_UNAVAILABLE')
            key='batch-'+sha256((claim['job_id']+'\0'+claim['row_id']).encode()).hexdigest()
            payload=AssessmentCreate.model_validate({**claim['payload'],'include_explanation':False})
            receipt=self.assessment.for_batch(claim).execute_hashed(claim['credential_hash'],payload,key)
            request_id=receipt['request_id'];result={'request_id':request_id,'intake_state':receipt['state'],'release_id':self.binding['release_id']}
            status,error='UNAVAILABLE','COMPONENT_UNAVAILABLE'
            if self.core is not None:
                sources=[]
                for name,value,kind in [('text',payload.text,'TEXT'),('url',payload.url,'URL')]:
                    if value:sources.append(CaseSource(source=Source(source_id=name,kind=kind,content=value),provenance='USER_PROVIDED'))
                case=CaseInput(case_id=request_id,sources=tuple(sources))
                evaluated=self.core.execute_hashed('EVALUATE',request_id,claim['credential_hash'],key,CoreEvaluate(expected_version=0,case_input=case))
                result['assessment_id']=evaluated.result.assessment_id
                result['targets']=[{'target_id':t.target_id,'risk_level':t.risk_level,'processing_status':t.processing_status,'risk_maturity':t.risk_maturity} for t in evaluated.result.targets]
                if all(t.processing_status=='COMPLETED' for t in evaluated.result.targets):status,error='COMPLETED',None
        except Exception as exc:
            status,error='FAILED','PROCESSING_UNAVAILABLE'
            if isinstance(exc,BackendError) and exc.code=='RELEASE_UNAVAILABLE':error='RELEASE_UNAVAILABLE'
        self.store.finish(claim,status,error,result,request_id)
        return True
