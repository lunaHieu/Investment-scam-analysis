from uuid import UUID
from typing import Annotated
from fastapi import Header,Request,HTTPException
from fastapi.responses import Response
from .verification import Bearer,authenticate_bearer
from .backend_support import run_backend

def register_batch(app,service):
    base='/api/v1/scam/batches'
    @app.post(base,status_code=202)
    async def create(request:Request,credential:Bearer,key:Annotated[str,Header(alias='Idempotency-Key',min_length=1,max_length=128)]):
        token=authenticate_bearer(credential)
        body=bytearray()
        async for chunk in request.stream():
            body.extend(chunk)
            if len(body)>1000000:raise HTTPException(413,'Batch exceeds byte limit')
        from fastapi.concurrency import run_in_threadpool
        return await run_in_threadpool(lambda:run_backend(lambda:service.create(token,bytes(body),key)))
    @app.get(base)
    def listing(credential:Bearer):return run_backend(lambda:service.access(authenticate_bearer(credential),action='LIST'))
    @app.get(base+'/{job_id}')
    def read(job_id:UUID,credential:Bearer):return run_backend(lambda:service.access(authenticate_bearer(credential),str(job_id)))
    @app.post(base+'/{job_id}/cancellation')
    def cancel(job_id:UUID,credential:Bearer):return run_backend(lambda:service.access(authenticate_bearer(credential),str(job_id),'CANCEL'))
    @app.get(base+'/{job_id}/results.csv')
    def export(job_id:UUID,credential:Bearer):
        result=run_backend(lambda:service.export(authenticate_bearer(credential),str(job_id)))
        return Response(result,media_type='text/csv; charset=utf-8',headers={'Content-Disposition':'attachment; filename="batch-results.csv"'})
