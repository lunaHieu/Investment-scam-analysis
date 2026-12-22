"""Refresh the B12 test inventory explicitly before candidate verification."""
import contextlib,json,sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.b11_inventory import Collector
SUITES={'unit':['-m','not integration'],'postgres':['-m','integration','--ignore=tests/test_delivery_b12.py','--ignore=tests/test_b12_rehearsal_postgres.py','--ignore=tests/test_b12_performance_postgres.py'],
 'browser':['tests/test_b12_pilot_browser.py'],'cases':['tests/test_delivery_b12.py'],'rehearsal':['tests/test_b12_rehearsal_postgres.py'],'restore':['tests/test_b12_restore_postgres.py'],'performance':['tests/test_b12_performance_postgres.py']}
def main():
    folder=ROOT/'reports/local/b12-inventory';folder.mkdir(parents=True,exist_ok=True);values={}
    for name,args in SUITES.items():
        collector=Collector()
        with (folder/(name+'.txt')).open('w',encoding='utf8') as f,contextlib.redirect_stdout(f),contextlib.redirect_stderr(f):code=pytest.main(['--collect-only','-q',*args],plugins=[collector])
        if code or not collector.nodes or len(set(collector.nodes))!=len(collector.nodes):raise ValueError(name+' collection failed')
        values[name]=sorted(collector.nodes)
    (ROOT/'tests/fixtures/delivery_b12/required_tests.json').write_text(json.dumps(values,indent=2)+'\n')
    print({k:len(v) for k,v in values.items()})
if __name__=='__main__':main()
