"""Counterexamples for the offline evidence gate, not an attestation service."""
import copy
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

from scripts.check_product_release import check_release, policy_digest, REQUIRED_GATES, POLICY, file_hash, required_inventory


def write(root, name, value):
    p = root / name
    p.write_text(value, encoding='utf8')
    return hashlib.sha256(p.read_bytes()).hexdigest()


def bundle(root):
    sha = 'a' * 40
    gates = []
    for gate in REQUIRED_GATES:
        xml=ET.Element('testsuites');suite=ET.SubElement(xml,'testsuite')
        for identity in required_inventory()[gate]:
            classname,name=identity.rsplit('::',1)
            ET.SubElement(suite,'testcase',classname=classname,name=name)
        junit=ET.tostring(xml,encoding='unicode')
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
                gates=gates, pins={p:file_hash(Path(p)) for p in ('tests/fixtures/delivery_b11/cases.json','tests/fixtures/delivery_b11/lock.json','tests/fixtures/delivery_b11/required_tests.json','tests/fixtures/delivery_b11/allowed_skips.json','tests/fixtures/delivery_b11/latency_protocol.json','requirements.lock.txt','frontend/package-lock.json','contracts/ReleaseEvidence.schema.json')}, environment={'dependency_reuse':True},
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


def test_duplicate_unrelated_restore_nodes_do_not_prove_two_drills(tmp_path):
    manifest=bundle(tmp_path)
    entry=next(e for e in manifest['gates'] if e['gate']=='restore')
    receipt=json.loads((tmp_path/entry['path']).read_text('utf8'))
    receipt['junit_sha256']=write(tmp_path,receipt['junit'],'<testsuites><testsuite><testcase classname="unrelated" name="same"/><testcase classname="unrelated" name="same"/></testsuite></testsuites>')
    entry['sha256']=write(tmp_path,entry['path'],json.dumps(receipt))
    assert check_release(manifest,tmp_path,expected_commit='a'*40)['status']=='BLOCKED'


def test_report_rejects_mixed_source_evidence(tmp_path):
    from scripts.evaluate_b11 import evaluate
    manifest=bundle(tmp_path);manifest['source_commit']='f'*40
    write(tmp_path,'manifest.json',json.dumps(manifest));destination=tmp_path/'report';destination.mkdir()
    with pytest.raises(ValueError,match='Evidence'):
        evaluate(tmp_path,destination)
    assert not (destination/'B11_CASE_RESULTS.csv').exists()


def test_report_uses_checked_receipt_path(tmp_path):
    from scripts.evaluate_b11 import evaluate
    manifest=bundle(tmp_path);entry=next(e for e in manifest['gates'] if e['gate']=='trajectories')
    receipt=json.loads((tmp_path/entry['path']).read_text('utf8'))
    (tmp_path/receipt['junit']).rename(tmp_path/'checked-trajectories.xml')
    (tmp_path/receipt['junit']).write_text('STALE_UNCHECKED_CONTENT')
    receipt['junit']='checked-trajectories.xml'
    entry['sha256']=write(tmp_path,entry['path'],json.dumps(receipt))
    write(tmp_path,'manifest.json',json.dumps(manifest));destination=tmp_path/'report';destination.mkdir()
    rows=evaluate(tmp_path,destination)
    assert len(rows)==48 and all(r['status']=='PASS' and r['source_commit']=='a'*40 for r in rows)


@pytest.mark.parametrize('change',['missing','substituted'])
def test_every_required_unit_identity_is_mandatory(tmp_path,change):
    manifest=bundle(tmp_path);entry=next(e for e in manifest['gates'] if e['gate']=='unit')
    receipt=json.loads((tmp_path/entry['path']).read_text('utf8'))
    tree=ET.parse(tmp_path/receipt['junit']);suite=tree.find('testsuite');suite.remove(suite[0])
    if change=='substituted':ET.SubElement(suite,'testcase',classname='unrelated',name='padding')
    receipt['junit_sha256']=write(tmp_path,receipt['junit'],ET.tostring(tree.getroot(),encoding='unicode'))
    entry['sha256']=write(tmp_path,entry['path'],json.dumps(receipt))
    assert check_release(manifest,tmp_path,expected_commit='a'*40)['status']=='BLOCKED'
