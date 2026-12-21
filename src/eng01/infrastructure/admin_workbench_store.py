from hashlib import sha256
import json
from .batch_store import PostgresBatchStore
class PostgresAdminWorkbenchStore(PostgresBatchStore):
    def execute(self,credential,action,params):
        return self.query('SELECT eng01_admin_workbench(:c,:a,CAST(:p AS jsonb))',
            {'c':sha256(credential.encode()).hexdigest(),'a':action,'p':json.dumps(params)})
