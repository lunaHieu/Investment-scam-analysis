"""Only bound SQL functions are exposed to the runtime DB role."""
from hashlib import sha256
from functools import cached_property
import json
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from eng01.application import BackendError
class PostgresReleaseAdminStore:
    def __init__(self,engine):self._engine=engine
    @cached_property
    def engine(self):return self._engine() if callable(self._engine) else self._engine
    def execute(self,action,credential,kind,subject_id,payload):
        try:
            with self.engine.begin() as c:
                c.exec_driver_sql("SET LOCAL statement_timeout='500ms'")
                return c.execute(text('SELECT eng01_backend_release(:credential,:action,:kind,:subject,CAST(:payload AS jsonb))'),
                    {'credential':sha256(credential.encode()).hexdigest(),'action':action,'kind':kind,'subject':subject_id,'payload':json.dumps(payload)}).scalar_one()
        except (SQLAlchemyError,ValueError):raise BackendError('UNAVAILABLE') from None
    def replayable(self,key):
        parent=self
        class Bound:
            def execute(self,action,credential,kind,subject_id,payload):
                from .batch_store import PostgresBatchStore
                return PostgresBatchStore(parent.engine).query(
                    'SELECT eng01_admin_release(:c,:k,:a,:t,:s,CAST(:p AS jsonb))',
                    {'c':sha256(credential.encode()).hexdigest(),'k':key,'a':action,'t':kind,'s':subject_id,'p':json.dumps(payload)})
        return Bound()
    def ticket(self,release):
        try:
            with self.engine.begin() as c:
                c.exec_driver_sql("SET LOCAL statement_timeout='500ms'")
                if c.execute(text("SELECT to_regprocedure('public.eng01_knowledge_ticket(text)')")).scalar_one() is None:
                    return {'policy':'UNMANAGED','release':release}
                return c.execute(text('SELECT eng01_knowledge_ticket(:r)'),{'r':release}).scalar_one()
        except (SQLAlchemyError,ValueError):raise BackendError('UNAVAILABLE') from None
    def resolve(self,release,digest):
        from .batch_store import PostgresBatchStore
        row=PostgresBatchStore(self.engine).query('SELECT eng01_runtime_release(:r,:h)',{'r':release,'h':digest})
        if row is None:raise BackendError('UNAVAILABLE')
        return row
