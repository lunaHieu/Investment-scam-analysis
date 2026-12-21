from uuid import UUID
from typing import Annotated
from fastapi import Header,Request,HTTPException
from fastapi.responses import Response
from eng01.contracts import BatchReceipt,BatchDetail,BatchList
from .verification import Bearer,authenticate_bearer
from .backend_support import run_backend

def register_batch(app,service):
    base='/api/v1/scam/batches'
    @app.post(base,status_code=202,response_model=BatchReceipt,openapi_extra={'requestBody':{'required':True,'content':{'text/csv':{'schema':{'type':'string','description':'UTF-8 CSV, at most 100 data rows and 1000000 bytes.'}}}}})
    async def create(request:Request,credential:Bearer,key:Annotated[str,Header(alias='Idempotency-Key',min_length=1,max_length=128)]):
        token=authenticate_bearer(credential)
        body=bytearray()
        async for chunk in request.stream():
            if len(body)+len(chunk)>1000000:raise HTTPException(413,'Batch exceeds byte limit')
            body.extend(chunk)
        from fastapi.concurrency import run_in_threadpool
        return await run_in_threadpool(lambda:run_backend(lambda:service.create(token,bytes(body),key)))
    @app.get(base,response_model=BatchList)
    def listing(credential:Bearer):return run_backend(lambda:service.access(authenticate_bearer(credential),action='LIST'))
    @app.get(base+'/{job_id}',response_model=BatchDetail)
    def read(job_id:UUID,credential:Bearer):return run_backend(lambda:service.access(authenticate_bearer(credential),str(job_id)))
    @app.post(base+'/{job_id}/cancellation',response_model=BatchDetail)
    def cancel(job_id:UUID,credential:Bearer):return run_backend(lambda:service.access(authenticate_bearer(credential),str(job_id),'CANCEL'))
    @app.get(base+'/{job_id}/results.csv')
    def export(job_id:UUID,credential:Bearer,status:str|None=None):
        result=run_backend(lambda:service.export(authenticate_bearer(credential),str(job_id),status))
        return Response(result,media_type='text/csv; charset=utf-8',headers={'Content-Disposition':'attachment; filename="batch-results.csv"'})
