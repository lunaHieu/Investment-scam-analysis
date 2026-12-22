"""Counterexamples for the offline evidence gate, not an attestation service."""
import copy
import hashlib
import json
from pathlib import Path

import pytest

from scripts.check_product_release import check_release, policy_digest, REQUIRED_GATES, POLICY, file_hash


def write(root, name, value):
    p = root / name
    p.write_text(value, encoding='utf8')
    return hashlib.sha256(p.read_bytes()).hexdigest()


def bundle(root):
    sha = 'a' * 40
    gates = []
    for gate in REQUIRED_GATES:
        cases=json.loads(Path('tests/fixtures/delivery_b11/cases.json').read_text('utf8'))
        names=[f"test_case[{c['id']}]" for c in cases] if gate=='trajectories' else [f'test_{i}' for i in range(POLICY['min_tests'][gate])]
        junit = '<testsuites><testsuite>'+''.join(f'<testcase classname="tests.required" name="{name}"/>' for name in names)+'</testsuite></testsuites>'
        xhash = write(root, gate + '.xml', junit)
        receipt = dict(source_commit=sha, gate=gate, exit_code=0, argv=['python', '-m', 'pytest'],
                       junit=gate + '.xml', junit_sha256=xhash, log=gate + '.log',
                       log_sha256=write(root, gate + '.log', 'actual test output\n'))
        if gate=='performance':
            from scripts.b11_statistics import statistics
            p=Path('tests/fixtures/delivery_b11/latency_protocol.json');protocol=json.loads(p.read_text('utf8'))
            rows=[dict(kind=k,elapsed_ms=10.,status=422 if k=='invalid_input' else 200,expected_status=422 if k=='invalid_input' else 200,trace_unavailable=False) for k,n in protocol['mix'].items() for _ in range(n)]
            perf=dict(source_commit=sha,rows=rows,sample_count=1000,protocol=protocol,protocol_sha256=file_hash(p),**statistics(rows,protocol))
            receipt['performance']={'path':'performance-raw.json','sha256':write(root,'performance-raw.json',json.dumps(perf))}
        digest = write(root, gate + '.json', json.dumps(receipt))
        gates.append(dict(gate=gate, path=gate + '.json', sha256=digest))
    return dict(schema_version='b11-evidence-1', source_commit=sha, profile='SOFTWARE_INTERNAL',
                policy_sha256=policy_digest(), flags=dict(rules=False, classifier=False, dense=False, llm=False),
                gates=gates, pins={p:file_hash(Path(p)) for p in ('tests/fixtures/delivery_b11/cases.json','tests/fixtures/delivery_b11/lock.json','requirements.lock.txt','frontend/package-lock.json','contracts/ReleaseEvidence.schema.json')}, environment={'dependency_reuse':True},
                artifacts={'runtime-source.zip':write(root,'runtime-source.zip','INERT_TEST_PACKAGE'),
                           'package.json':write(root,'package.json',json.dumps({'source_commit':sha,'deployment_ready':False}))},
                remote_ci='CONFIGURED_NOT_RUN', production_eligible=False)


def test_complete_software_evidence_is_not_production(tmp_path):
    manifest = bundle(tmp_path)
    result = check_release(manifest, tmp_path, expected_commit='a'*40)
    assert result['status'] == 'PASS' and result['production_eligible'] is False


@pytest.mark.parametrize('kind', ['missing_file','wrong_hash','stale_commit','required_skip','missing_gate',
                                 'outside_root','synthetic_quality','performance_denominator',
                                 'xml_error','empty_xml','nonzero','unknown_policy','enabled','duplicate_gate','package_tamper'])
def test_counterexamples_block_release(tmp_path, kind):
    assert rejects(tmp_path, kind)


def rejects(root, kind):
    manifest = bundle(root)
    entry = manifest['gates'][0]
    receipt = json.loads((root / entry['path']).read_text())
    if kind == 'missing_file': (root / entry['path']).unlink()
    elif kind == 'wrong_hash': (root / entry['path']).write_text('{}')
    elif kind == 'stale_commit': receipt['source_commit'] = 'c'*40
    elif kind == 'required_skip':
        receipt['junit_sha256'] = write(root, receipt['junit'], '<testsuites><testsuite><testcase name="required"><skipped/></testcase></testsuite></testsuites>')
    elif kind == 'missing_gate': manifest['gates'].pop()
    elif kind == 'outside_root': entry['path'] = '../outside.json'
    elif kind == 'synthetic_quality': manifest['profile'] = 'PRODUCTION'; manifest['production_eligible'] = True
    elif kind == 'performance_denominator':
        entry = next(x for x in manifest['gates'] if x['gate'] == 'performance')
        receipt = json.loads((root/entry['path']).read_text())
        receipt['performance'] = {'sample_count':0, 'status':'PASS'}
    elif kind == 'xml_error':
        receipt['junit_sha256'] = write(root, receipt['junit'], '<testsuites><testsuite><testcase name="x"><error/></testcase></testsuite></testsuites>')
    elif kind == 'empty_xml': receipt['junit_sha256'] = write(root, receipt['junit'], '<testsuites/>')
    elif kind == 'nonzero': receipt['exit_code'] = 1
    elif kind == 'unknown_policy': manifest['policy_sha256'] = 'e'*64
    elif kind == 'enabled': manifest['flags']['classifier'] = True
    elif kind == 'duplicate_gate': manifest['gates'].append(copy.deepcopy(entry))
    elif kind == 'package_tamper': (root/'runtime-source.zip').write_text('MUTATED_PACKAGE')
    if kind not in ('missing_file','wrong_hash','outside_root'):
        entry['sha256'] = write(root, entry['path'], json.dumps(receipt))
    return check_release(manifest, root, expected_commit='a'*40)['status'] == 'BLOCKED'


def test_stale_manifest_source_blocks_even_when_receipts_match(tmp_path):
    assert check_release(bundle(tmp_path),tmp_path,expected_commit='f'*40)['status']=='BLOCKED'
