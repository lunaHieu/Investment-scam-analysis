"""Authenticated admin composition; never loads or calls an inference model."""
import hashlib,json
from eng01.contracts import AdminQuery,CatalogRecord,PolicyComparison
from .backend_errors import BackendError,checked
def validate_catalog(record):
    return CatalogRecord.model_validate(record).model_dump(mode='json')
class AdminWorkbenchService:
    def __init__(self,store):self.store=store
    def query(self,credential,values):
        try:query=AdminQuery.model_validate(values)
        except ValueError:raise BackendError('INVALID') from None
        return checked(self.store.execute(credential,'READ',query.model_dump(mode='json',exclude_none=True,by_alias=True)))
    def register(self,credential,values):
        record=validate_catalog(values)
        try:return checked(self.store.register(credential,record))
        except ValueError:raise BackendError('INVALID') from None
    def compare(self,credential,values):
        value=PolicyComparison.model_validate(values)
        return checked(self.store.execute(credential,'COMPARE',value.model_dump(mode='json')))
    def quarantine(self,credential,subject,revision):
        return checked(self.store.execute(credential,'QUARANTINE',{'subject':subject,'revision':revision}))
