from scripts.b12_evidence import check_bundle
import pytest
@pytest.mark.parametrize('patch',[{}, {'source_commit':'b'*40},{'production_eligible':True},{'external_api_calls':1},{'ai_flags':{'rules':True}}])
def test_incomplete_or_unsafe_bundle_rejected(tmp_path,patch):
    with pytest.raises((ValueError,KeyError)):check_bundle(tmp_path,patch,'a'*40)
