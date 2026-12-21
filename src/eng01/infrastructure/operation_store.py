from hashlib import sha256
import json
from .batch_store import PostgresBatchStore
class PostgresOperationStore(PostgresBatchStore):
    def __init__(self,engine,release_id=None):super().__init__(engine);self.release_id=release_id
    def observe(self,*,credential,trace_id,method,route,status,duration_ms,request_id=None,stop_code=None):
        return self.query('SELECT eng01_trace_observe(:c,CAST(:id AS uuid),:m,:r,:s,:d,CAST(:meta AS jsonb))',
            {'c':sha256(credential.encode()).hexdigest() if credential else None,'id':trace_id,'m':method if method in ('GET','POST','PATCH','DELETE','PUT') else 'OTHER',
             'r':route if len(route)<=160 else 'UNMATCHED','s':status,'d':duration_ms,'meta':json.dumps({'release_id':self.release_id,'request_id':request_id,'stop_code':stop_code})})
    def operations(self,credential,filters):
        return self.query('SELECT eng01_operations(:c,CAST(:f AS jsonb))',{'c':sha256(credential.encode()).hexdigest(),'f':json.dumps(filters)})
    def reference_status(self,credential,request_id):return self.query('SELECT eng01_reference_status(:c,:r)',{'c':sha256(credential.encode()).hexdigest(),'r':request_id})
