import csv,io
from datetime import datetime
from uuid import UUID
from typing import Annotated
from fastapi import Query
from fastapi.responses import Response
from eng01.contracts import OperationsPage
from .verification import Bearer,authenticate_bearer
from .backend_support import run_backend

def register_operations(app,service):
    base='/internal/v1/ops/requests'
    def query(credential,route,status,from_,until,trace_id):
        values={k:v for k,v in {'route':route,'status':status,'trace_id':str(trace_id) if trace_id else None,'from':from_.isoformat() if from_ else None,'until':until.isoformat() if until else None}.items() if v is not None}
        return run_backend(lambda:service.execute(authenticate_bearer(credential),values))
    @app.get('/api/v1/scam/cases/{request_id}/reference-status')
    def source_status(request_id:str,credential:Bearer):return run_backend(lambda:service.reference_status(authenticate_bearer(credential),request_id))
    @app.get(base,response_model=OperationsPage)
    @app.get(base+'/summary',response_model=OperationsPage)
    @app.get(base+'/export',response_model=OperationsPage)
    def operations(credential:Bearer,route:Annotated[str|None,Query(max_length=160,pattern=r'^[A-Za-z0-9/{}/_.:-]+$')]=None,
        status:Annotated[int|None,Query(ge=100,le=599)]=None,from_:Annotated[datetime|None,Query(alias='from')]=None,until:datetime|None=None,trace_id:UUID|None=None):
        return query(credential,route,status,from_,until,trace_id)
