from hashlib import sha256
import json
from .batch_store import PostgresBatchStore
class PostgresAdminWorkbenchStore(PostgresBatchStore):
    def __init__(self,engine,artifact_root=None):
        from .config import PROJECT_ROOT
        from pathlib import Path
        super().__init__(engine)
        self.artifact_root=Path(artifact_root) if artifact_root is not None else PROJECT_ROOT/'reports/local/admin-artifacts'
    def register(self,credential,record):
        from .admin_artifacts import inspect_artifact
        # Validate authority before touching even an allowlisted local file.
        identity=self.execute(credential,'READ',{'section':'session'})
        if not any('RELEASE_ADMIN' in row.get('grants',[]) for row in identity.get('items',[])):
            from eng01.application import BackendError
            raise BackendError('FORBIDDEN')
        inspection=inspect_artifact(self.artifact_root,record['metadata'])
        return self.execute(credential,'REGISTER',{**record,'artifact_inspection':inspection})
    def execute(self,credential,action,params):
        return self.query('SELECT eng01_admin_workbench(:c,:a,CAST(:p AS jsonb))',
            {'c':sha256(credential.encode()).hexdigest(),'a':action,'p':json.dumps(params)})
