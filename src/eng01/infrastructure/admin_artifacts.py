"""Hash-only inspection of operator-placed local artifacts. No model loading."""
import hashlib,re
from pathlib import Path
def inspect_artifact(root,metadata):
    name=metadata.get('artifact_id')
    if name is None:return {'status':'NOT_PROVIDED'}
    if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,159}',name):raise ValueError('Artifact ID must be a basename')
    expected=metadata.get('artifact_sha256')
    if not isinstance(expected,str) or not re.fullmatch('[a-f0-9]{64}',expected):raise ValueError('Artifact checksum required')
    root=Path(root).resolve();path=(root/name).resolve()
    if path.parent!=root:raise ValueError('Artifact is outside configured directory')
    if not path.exists():return {'status':'MISSING','artifact_id':name,'expected_sha256':expected}
    if not path.is_file() or path.stat().st_size>100_000_000:raise ValueError('Artifact must be a file within hash budget')
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        total=0
        for block in iter(lambda:stream.read(1024*1024),b''):
            total+=len(block)
            if total>100_000_000:raise ValueError('Artifact changed beyond hash budget')
            digest.update(block)
    if digest.hexdigest()!=expected:raise ValueError('Artifact digest mismatch')
    return {'status':'HASH_VERIFIED','artifact_id':name,'sha256':expected,'bytes':total,'runtime_ready':False}
