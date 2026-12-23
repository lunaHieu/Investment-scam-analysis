from fastapi import HTTPException
from eng01.application import BackendError
from .verification import authenticate_bearer
def run_backend(call):
    try:return call()
    except BackendError as exc:
        status={'UNAUTHENTICATED':401,'FORBIDDEN':403,'NOT_FOUND':404,'CONFLICT':409,'INVALID':422,'RIGHTS_EXPIRED':409,'QUOTA':429}.get(exc.code,503)
        raise HTTPException(status,{'code':exc.code,'message':'Operation unavailable for this request.'}) from None
