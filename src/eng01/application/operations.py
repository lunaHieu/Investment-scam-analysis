"""Operational views share exactly the same query and do not collect request bodies."""
from .backend_errors import checked,BackendError
from eng01.contracts import OperationsFilter
class OperationsService:
    def __init__(self,store):self.store=store
    def observe(self,**metadata):return self.store.observe(**metadata)
    def reference_status(self,credential,request_id):return checked(self.store.reference_status(credential,request_id))
    def execute(self,credential,filters):
        try:values=OperationsFilter.model_validate(filters).model_dump(mode='json',by_alias=True,exclude_none=True)
        except ValueError:raise BackendError('INVALID') from None
        return checked(self.store.operations(credential,values))
