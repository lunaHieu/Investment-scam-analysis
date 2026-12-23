from functools import cached_property
from hashlib import sha256
import json
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from eng01.application import BackendError

class PostgresBatchStore:
    def __init__(self,engine,worker_engine=None):self._engine,self._worker=engine,worker_engine
    @cached_property
    def engine(self):return self._engine() if callable(self._engine) else self._engine
    @cached_property
    def worker_engine(self):return self._worker() if callable(self._worker) else self._worker
    def query(self,sql,params,*,worker=False):
        try:
            with (self.worker_engine if worker else self.engine).begin() as c:
                c.exec_driver_sql("SET LOCAL statement_timeout='500ms'")
                return c.execute(text(sql),params).scalar_one()
        except (SQLAlchemyError,ValueError,AttributeError):raise BackendError('UNAVAILABLE') from None
    def create(self,credential,key,body,rows,binding):
        return self.query('SELECT eng01_batch_create(:c,:k,:h,CAST(:rows AS jsonb),CAST(:binding AS jsonb))',
            {'c':sha256(credential.encode()).hexdigest(),'k':sha256(key.encode()).hexdigest(),'h':sha256(body).hexdigest(),'rows':json.dumps(rows),'binding':json.dumps(binding)})
    def access(self,credential,job_id,action):return self.query('SELECT eng01_batch_access(:c,CAST(:j AS uuid),:a)',{'c':sha256(credential.encode()).hexdigest(),'j':job_id,'a':action})
    def claim(self):return self.query('SELECT eng01_batch_claim()',{},worker=True)
    def finish(self,claim,status,error,result,request_id):
        return self.query('SELECT eng01_batch_finish(CAST(:j AS uuid),:r,CAST(:t AS uuid),:s,:e,CAST(:result AS jsonb),:request)',
            {'j':claim['job_id'],'r':claim['row_id'],'t':claim['lease_token'],'s':status,'e':error,'result':json.dumps(result),'request':request_id},worker=True)
