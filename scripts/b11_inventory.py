"""Explicitly refresh the reviewable test inventory before a committed acceptance run."""
import contextlib
import json
import os
from pathlib import Path
import sys
import pytest

ROOT=Path(__file__).resolve().parents[1]


class Collector:
    def __init__(self):self.nodes=[]
    def pytest_collection_finish(self,session):
        for item in session.items:
            classname=item.path.relative_to(ROOT).with_suffix('').as_posix().replace('/','.')
            classes=[parent.name for parent in item.listchain() if isinstance(parent,pytest.Class)]
            if classes:classname+='.'+'.'.join(classes)
            # item.name preserves parameters containing ::, such as IPv6 URLs.
            self.nodes.append(classname+'::'+item.name)


def main():
    root=ROOT/'reports/local/b11-inventory';root.mkdir(parents=True,exist_ok=True)
    suites={'unit':['-m','not integration'],'postgres':['-m','integration'],
        'browser':['tests/test_core_022_browser_e2e.py','tests/test_b10_browser.py','tests/test_b11_system_browser.py','tests/test_b11_legacy_browser.py'],
        'trajectories':['tests/test_delivery_b11.py'],'performance':['tests/test_b11_performance_postgres.py'],
        'restore':['tests/test_b11_restore_postgres.py'],'smoke':['tests/test_b11_smoke_postgres.py']}
    values={}
    for gate,args in suites.items():
        collector=Collector()
        with (root/(gate+'.txt')).open('w',encoding='utf8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
            code=pytest.main(['--collect-only','-q',*args],plugins=[collector])
        if code or not collector.nodes or len(set(collector.nodes))!=len(collector.nodes):raise RuntimeError('Invalid collection: '+gate)
        values[gate]=sorted(collector.nodes)
    values['static']=['b11.commands::'+x for x in ('-B -m eng01.architecture_check','-B -m eng01.export_contracts','-B scripts/sync_doc_tables.py --check')]
    values['frontend']=['b11.commands::node_test_'+str(i) for i in range(45)]+['b11.commands::typecheck','b11.commands::build']
    path=ROOT/'tests/fixtures/delivery_b11/required_tests.json'
    path.write_text(json.dumps({'schema_version':'b11-test-inventory-1','gates':values},indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:len(v) for k,v in values.items()}))


if __name__=='__main__':main()
