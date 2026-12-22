"""Bound SQL functions are the only runtime access to pilot metadata."""
import json
from hashlib import sha256
from .batch_store import PostgresBatchStore

class PostgresPilotOperationsStore(PostgresBatchStore):
    def initialize(self):return self.query('SELECT eng01_pilot_initialize()',{})
    def execute(self,credential,action,key,payload):
        return self.query('SELECT eng01_pilot_operation(:c,:a,:k,CAST(:p AS jsonb))',
            {'c':sha256(credential.encode()).hexdigest(),'a':action,'k':sha256(key.encode()).hexdigest() if key else None,'p':json.dumps(payload)})
