"""Runner fail-closed utilities and performance scorer counterexamples."""
import json
from pathlib import Path
import pytest
from scripts.check_b11 import environment,junit_commands
from scripts.check_product_release import performance_valid,file_hash
from scripts.b11_statistics import statistics


def test_gate_receipt_never_overwrites_raw_measurement(tmp_path):
    from scripts.check_b11 import write_receipt
    raw=tmp_path/'performance.json';raw.write_text('RAW_MEASUREMENTS')
    entry=write_receipt(tmp_path,'performance',{'exit_code':0})
    assert raw.read_text()=='RAW_MEASUREMENTS'
    assert entry['path']=='performance-receipt.json'


def test_schema_export_is_independent_of_runtime_environment(tmp_path):
    import subprocess,sys,os
    root=Path(__file__).resolve().parents[1]
    env={**os.environ,'PYTHONPATH':str(root/'src'),'ENG01_PROJECT_ROOT':str(tmp_path),
         'ENG01_AGENT_KNOWLEDGE_PREVIEW':'false'}
    run=subprocess.run([sys.executable,'-m','eng01.export_contracts'],cwd=tmp_path,env=env,capture_output=True)
    assert run.returncode==0,run.stderr.decode('utf8')
    actual=json.loads((tmp_path/'contracts/openapi.json').read_text('utf8'))
    assert '/api/v1/agent/knowledge-preview' in actual['paths']
    internal=json.loads((tmp_path/'contracts/openapi.backend-internal.json').read_text('utf8'))
    assert '/api/v1/agent/knowledge-preview' in internal['paths']


def test_child_environment_does_not_inherit_provider_or_database_credentials(monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY','private');monkeypatch.setenv('ENG01_DB_PASSWORD','private')
    monkeypatch.setenv('B07_LIVE_ENABLED','true')
    assert all(key not in environment() for key in ('GEMINI_API_KEY','ENG01_DB_PASSWORD','B07_LIVE_ENABLED'))


def test_command_failure_is_a_junit_failure(tmp_path):
    import xml.etree.ElementTree as ET
    p=tmp_path/'result.xml';junit_commands(p,[('real_command',7)])
    assert ET.parse(p).find('.//failure') is not None
    from scripts.check_b11 import frontend_names
    assert frontend_names('# Subtest: An actual named test\nok 1 - An actual named test\n')==['An actual named test']


def test_protocol_lock_is_stable_across_line_endings():
    import hashlib
    p=Path('tests/fixtures/delivery_b11')
    lock=json.loads((p/'lock.json').read_text('utf8'))
    assert lock['protocol_sha256_lf']==hashlib.sha256((p/'latency_protocol.json').read_text('utf8').encode()).hexdigest()


def test_required_inventory_preserves_ipv6_parameter_identity():
    from scripts.check_product_release import required_inventory
    assert 'tests.test_normalization::test_local_url_validation_preserves_supported_original_strings[http://[::1]:8001/]' in required_inventory()['unit']


@pytest.mark.parametrize('change',['none','forged_bound','wrong_mix','wrong_expected','nan','missing_trace','short','error'])
def test_performance_recomputes_locked_denominators_and_bounds(change):
    p=Path('tests/fixtures/delivery_b11/latency_protocol.json');protocol=json.loads(p.read_text('utf8'))
    rows=[dict(kind=k,elapsed_ms=10.,status=422 if k=='invalid_input' else 200,expected_status=422 if k=='invalid_input' else 200,trace_unavailable=False) for k,n in protocol['mix'].items() for _ in range(n)]
    v=dict(rows=rows,sample_count=1000,protocol=protocol,protocol_sha256=file_hash(p),**statistics(rows,protocol))
    if change=='forged_bound':v['upper_95_ms']=1.
    elif change=='wrong_mix':rows[0]['kind']='invalid_input'
    elif change=='wrong_expected':rows[0]['expected_status']=503
    elif change=='nan':rows[0]['elapsed_ms']=float('nan')
    elif change=='missing_trace':rows[0].pop('trace_unavailable')
    elif change=='short':rows.pop()
    elif change=='error':rows[0]['status']=503
    assert performance_valid(v)==(change=='none')
