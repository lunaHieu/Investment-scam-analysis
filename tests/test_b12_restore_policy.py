import pytest
from scripts.reconcile_pilot_restore import validate_journal,seal

def test_missing_registry_is_no_go():
    with pytest.raises(ValueError):validate_journal(None,1,'pilot')

def test_tampered_registry_is_no_go():
    j=seal({'pilot_id':'pilot','watermark':1,'events':[],'migration':'0019_internal_pilot'})
    j['watermark']=2
    with pytest.raises(ValueError):validate_journal(j,2,'pilot')

def test_stale_registry_is_no_go():
    j=seal({'pilot_id':'pilot','watermark':1,'events':[],'migration':'0019_internal_pilot'})
    with pytest.raises(ValueError):validate_journal(j,2,'pilot')

def test_wrong_pilot_is_no_go():
    j=seal({'pilot_id':'pilot','watermark':1,'events':[],'migration':'0019_internal_pilot'})
    with pytest.raises(ValueError):validate_journal(j,1,'other')
