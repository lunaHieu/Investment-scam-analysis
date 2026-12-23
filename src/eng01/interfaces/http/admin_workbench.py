from fastapi import Query,Header
from typing import Annotated
from eng01.contracts import AdminPage,PolicyComparison,CatalogRecord
from .backend_support import run_backend
from .verification import Bearer,authenticate_bearer
def register_admin_workbench(app,service):
    base='/internal/v1/admin'
    @app.get(base+'/workspace',response_model=AdminPage)
    def query(credential:Bearer,section:str='session',subject:str|None=None,kind:str|None=None,state:str|None=None,
              search:str|None=None,offset:int=0,as_of:str|None=None,snapshot_id:str|None=None,from_:str|None=Query(None,alias='from'),until:str|None=None,cohort:str|None=None):
        return run_backend(lambda:service.query(authenticate_bearer(credential),
            {k:v for k,v in dict(locals_values(section,subject,kind,state,search,offset,as_of,snapshot_id),**{'from':from_,'until':until,'cohort':cohort}).items() if v is not None}))
    @app.post(base+'/catalog')
    def register(credential:Bearer,payload:CatalogRecord):
        return run_backend(lambda:service.register(authenticate_bearer(credential),payload.model_dump(mode='json')))
    @app.post(base+'/policy-comparisons')
    def compare(credential:Bearer,payload:PolicyComparison):
        return run_backend(lambda:service.compare(authenticate_bearer(credential),payload))
    @app.post(base+'/feedback/{subject}/quarantine')
    def quarantine(subject:str,revision:int,credential:Bearer):
        return run_backend(lambda:service.quarantine(authenticate_bearer(credential),subject,revision))
def locals_values(section,subject,kind,state,search,offset,as_of,snapshot_id):
    return dict(section=section,subject=subject,kind=kind,state=state,search=search,offset=offset,as_of=as_of,snapshot_id=snapshot_id)
