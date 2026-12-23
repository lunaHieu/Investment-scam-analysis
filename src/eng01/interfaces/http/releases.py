from typing import Literal,Annotated
from fastapi import Path,Header
from eng01.contracts import ReleaseMutation,ReleaseReceipt
from .verification import Bearer,authenticate_bearer
from .backend_support import run_backend

def register_releases(app,service):
    base='/internal/v1/admin/releases/{kind}/{subject_id}'
    @app.get(base,response_model=ReleaseReceipt)
    def read(kind:Literal['KN','PRODUCT'],subject_id:Annotated[str,Path(max_length=160,pattern='^[A-Za-z0-9_.:-]+$')],credential:Bearer):
        return run_backend(lambda:service.execute('READ',authenticate_bearer(credential),kind,subject_id))
    @app.post(base+'/{action}',response_model=ReleaseReceipt)
    def mutate(kind:Literal['KN','PRODUCT'],subject_id:Annotated[str,Path(max_length=160,pattern='^[A-Za-z0-9_.:-]+$')],action:Literal['CREATE','EDIT','SUBMIT','APPROVE','REJECT','PUBLISH','REVOKE','ROLLBACK'],payload:ReleaseMutation,credential:Bearer,key:Annotated[str|None,Header(alias="Idempotency-Key",min_length=1,max_length=128)]=None):
        return run_backend(lambda:(service.replayable(key) if key else service).execute(action,authenticate_bearer(credential),kind,subject_id,payload))
