from hashlib import sha256
import pytest
from eng01.infrastructure.admin_artifacts import inspect_artifact
def test_hash_only_loader_and_missing_artifact(tmp_path):
    data=b'not executable'
    (tmp_path/'model.bin').write_bytes(data)
    meta={'artifact_id':'model.bin','artifact_sha256':sha256(data).hexdigest()}
    assert inspect_artifact(tmp_path,meta)['status']=='HASH_VERIFIED'
    assert inspect_artifact(tmp_path,{**meta,'artifact_id':'missing.bin'})['status']=='MISSING'
    with pytest.raises(ValueError):inspect_artifact(tmp_path,{**meta,'artifact_sha256':'f'*64})
    with pytest.raises(ValueError):inspect_artifact(tmp_path,{**meta,'artifact_id':'../outside'})
def test_artifact_symlink_outside_allowlist(tmp_path):
    outside=tmp_path/'outside';outside.mkdir()
    root=tmp_path/'root';root.mkdir()
    target=outside/'private';target.write_text('private')
    try:(root/'link').symlink_to(target)
    except OSError:pytest.skip('Symlink privilege unavailable')
    with pytest.raises(ValueError):inspect_artifact(root,{'artifact_id':'link','artifact_sha256':sha256(b'private').hexdigest()})
