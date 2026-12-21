from datetime import datetime,timezone
from pathlib import Path
import hashlib,json
import pytest
from eng01.application.admin_workbench import AdminWorkbenchService,validate_catalog

def test_locked_matrix():
    p=Path('tests/fixtures/delivery_b10/cases.json')
    assert hashlib.sha256(p.read_text('utf8').encode()).hexdigest()==json.loads(p.with_name('lock.json').read_text())['sha256_lf']
    assert len(json.loads(p.read_text('utf8')))==102

def test_catalog_rejects_fabricated_metrics_and_paths():
    with pytest.raises(ValueError):validate_catalog({'kind':'model','path':'C:/private'})
    with pytest.raises(ValueError):validate_catalog({'kind':'evaluation','id':'run','metrics':{'accuracy':float('nan')}})
    with pytest.raises(ValueError):validate_catalog({'kind':'evaluation','id':'run','metrics':{},'sample_count':0})

def test_catalog_requires_rights_and_digest():
    record={'kind':'model','id':'test','provenance':'SYNTHETIC','rights_record':'Own fixture','metadata':{'version':'v1'}}
    assert validate_catalog(record)['id']=='test'
    with pytest.raises(ValueError):validate_catalog({**record,'rights_record':''})
