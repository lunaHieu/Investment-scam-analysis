from hashlib import sha256
import json
from .batch_store import PostgresBatchStore
class PostgresOperationStore(PostgresBatchStore):
    def observe(self,*,credential,trace_id,method,route,status,duration_ms):
        return self.query('SELECT eng01_trace_observe(:c,CAST(:id AS uuid),:m,:r,:s,:d)',
            {'c':sha256(credential.encode()).hexdigest() if credential else None,'id':trace_id,'m':method if method in ('GET','POST','PATCH','DELETE','PUT') else 'OTHER',
             'r':route if len(route)<=160 else 'UNMATCHED','s':status,'d':duration_ms})
    def operations(self,credential,filters):
        return self.query('SELECT eng01_operations(:c,CAST(:f AS jsonb))',{'c':sha256(credential.encode()).hexdigest(),'f':json.dumps(filters)})
