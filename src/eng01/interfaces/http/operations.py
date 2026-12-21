import csv,io
from datetime import datetime
from typing import Annotated
from fastapi import Query
from fastapi.responses import Response
from .verification import Bearer,authenticate_bearer
from .backend_support import run_backend

def register_operations(app,service):
    base='/internal/v1/ops/requests'
    def query(credential,route,status,from_,until):
        values={k:v for k,v in {'route':route,'status':status,'from':from_.isoformat() if from_ else None,'until':until.isoformat() if until else None}.items() if v is not None}
        return run_backend(lambda:service.execute(authenticate_bearer(credential),values))
    @app.get(base)
    @app.get(base+'/summary')
    @app.get(base+'/export')
    def operations(credential:Bearer,route:Annotated[str|None,Query(max_length=160,pattern=r'^[A-Za-z0-9/{}/_.:-]+$')]=None,
        status:Annotated[int|None,Query(ge=100,le=599)]=None,from_:Annotated[datetime|None,Query(alias='from')]=None,until:datetime|None=None):
        return query(credential,route,status,from_,until)
