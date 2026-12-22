"""Offline evidence integrity check. Local files are not independent attestations."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter

from eng01.contracts import ReleaseEvidence

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

REQUIRED_GATES = ('static','unit','postgres','frontend','browser','trajectories','performance','restore','smoke')
POLICY = {'id':'b11-software-1','gates':REQUIRED_GATES,'min_tests':
          {'static':3,'unit':4753,'postgres':350,'frontend':45,'browser':11,
           'trajectories':48,'performance':1,'restore':2,'smoke':1},
          'flags':{'rules':False,'classifier':False,'dense':False,'llm':False},
          'production_eligible':False}


def policy_digest():
    body={'policy':POLICY,'inventories':{name:hashlib.sha256((ROOT/'tests/fixtures/delivery_b11'/name).read_text('utf8').encode()).hexdigest()
          for name in ('required_tests.json','allowed_skips.json','latency_protocol.json')}}
    return hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()


def required_inventory():
    return json.loads((ROOT/'tests/fixtures/delivery_b11/required_tests.json').read_text('utf8'))['gates']


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def contained(root, name):
    root=Path(root).resolve()
    p=Path(name)
    if p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name:
        raise ValueError('Unsafe evidence path')
    path=root/p
    if any(parent.is_symlink() for parent in (path,*path.parents) if parent != root.parent):
        raise ValueError('Symlink evidence is not supported')
    if not path.resolve().is_relative_to(root) or not path.is_file():
        raise ValueError('Missing or escaped evidence')
    return path


def read_checked(root,name,digest):
    path=contained(root,name)
    if file_hash(path)!=digest: raise ValueError('Evidence checksum mismatch')
    return path


def performance_valid(value):
    from scripts.b11_statistics import statistics
    protocol_path=Path(__file__).resolve().parents[1]/'tests/fixtures/delivery_b11/latency_protocol.json'
    protocol=json.loads(protocol_path.read_text('utf8'))
    rows=value.get('rows',[])
    if len(rows)!=1000 or value.get('sample_count')!=1000:
        return False
    if Counter(r.get('kind') for r in rows)!=protocol['mix']:return False
    if any(type(r.get('elapsed_ms')) not in (int,float) or not math.isfinite(r['elapsed_ms']) or r['elapsed_ms']<0 for r in rows):return False
    if any(r.get('expected_status')!=protocol['expected_status'].get(r['kind'],protocol['expected_status']['other']) or r.get('trace_unavailable',True) for r in rows):return False
    measured=statistics(rows,protocol)
    if any(type(value.get(k)) not in (int,float) or not math.isfinite(value[k]) or abs(value[k]-v)>1e-8 for k,v in measured.items()):return False
    return (measured['unexpected_errors']==0 and measured['error_upper95']<=.01
            and measured['upper_95_ms']<=500 and value.get('protocol')==protocol
            and value.get('protocol_sha256')==file_hash(protocol_path))


def check_release(manifest, evidence_dir, *, expected_commit):
    errors=[]
    try:
        data=ReleaseEvidence.model_validate(manifest)
        if data.source_commit!=expected_commit:raise ValueError('Source commit mismatch')
        if data.policy_sha256!=policy_digest() or data.flags!=POLICY['flags']:raise ValueError('Policy or flag mismatch')
        names=[e.gate for e in data.gates]
        if len(set(names))!=len(names) or set(names)!=set(REQUIRED_GATES):raise ValueError('Required gate set mismatch')
        for entry in data.gates:
            receipt=json.loads(read_checked(evidence_dir,entry.path,entry.sha256).read_text('utf8'))
            if receipt['source_commit']!=expected_commit or receipt['gate']!=entry.gate or receipt['exit_code']!=0:
                raise ValueError('Stale or failed execution')
            if not receipt['argv'] or not all(isinstance(x,str) for x in receipt['argv']):raise ValueError('Missing argv')
            read_checked(evidence_dir,receipt['log'],receipt['log_sha256'])
            xml=read_checked(evidence_dir,receipt['junit'],receipt['junit_sha256'])
            tree=ET.parse(xml);tests=tree.findall('.//testcase')
            if not tests or tree.findall('.//failure') or tree.findall('.//error'):raise ValueError('Empty or failed JUnit')
            identities=[t.get('classname','')+'::'+t.get('name','') for t in tests]
            required=required_inventory()[entry.gate]
            if len(set(identities))!=len(identities) or set(identities)!=set(required):raise ValueError('Required test identities mismatch')
            # Optional legacy tests are listed by exact node identity in repo policy.
            allow_path=Path(__file__).resolve().parents[1]/'tests/fixtures/delivery_b11/allowed_skips.json'
            allowed=set(json.loads(allow_path.read_text('utf8')).get(entry.gate,[])) if allow_path.exists() else set()
            for test in tests:
                if test.find('skipped') is not None and test.get('classname','')+'::'+test.get('name','') not in allowed:
                    raise ValueError('Required test skipped')
            passed=[t for t in tests if t.find('skipped') is None]
            if len(passed)<POLICY['min_tests'][entry.gate]:raise ValueError('Insufficient gate coverage')
            if entry.gate=='performance':
                perf=json.loads(read_checked(evidence_dir,receipt['performance']['path'],receipt['performance']['sha256']).read_text('utf8'))
                if perf['source_commit']!=expected_commit or not performance_valid(perf):raise ValueError('Invalid performance evidence')
            if entry.gate=='trajectories':
                cases=json.loads((Path(__file__).resolve().parents[1]/'tests/fixtures/delivery_b11/cases.json').read_text('utf8'))
                for case in cases:
                    if sum(case['id'] in t.get('name','') for t in passed)!=1:raise ValueError('Missing or duplicated frozen case')
        for name,digest in data.pins.items():
            if file_hash(contained(Path(__file__).resolve().parents[1],name))!=digest:raise ValueError('Source pin mismatch')
        if not {'tests/fixtures/delivery_b11/cases.json','tests/fixtures/delivery_b11/lock.json',
                'tests/fixtures/delivery_b11/required_tests.json','tests/fixtures/delivery_b11/allowed_skips.json',
                'tests/fixtures/delivery_b11/latency_protocol.json','requirements.lock.txt','frontend/package-lock.json',
                'contracts/ReleaseEvidence.schema.json'}<=data.pins.keys():raise ValueError('Missing source pins')
        if set(data.artifacts)!={'runtime-source.zip','package.json'}:raise ValueError('Required package artifacts missing')
        for name,digest in data.artifacts.items():read_checked(evidence_dir,name,digest)
        package=json.loads(contained(evidence_dir,'package.json').read_text('utf8'))
        if package['source_commit']!=expected_commit or package['deployment_ready'] is not False:raise ValueError('Package scope mismatch')
    except (ValueError,KeyError,TypeError,OSError,ET.ParseError,AttributeError) as error:
        errors.append(str(error))
    return {'status':'BLOCKED' if errors else 'PASS','errors':errors,'profile':'SOFTWARE_INTERNAL',
            'production_eligible':False,'remote_ci':'CONFIGURED_NOT_RUN','model_quality':'NOT_RUN',
            'evidence_basis':'LOCAL_EXECUTION_NOT_INDEPENDENT_ATTESTATION','coverage_enforced':True}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',required=True,type=Path)
    parser.add_argument('--evidence-dir',required=True,type=Path)
    parser.add_argument('--source-commit')
    args=parser.parse_args()
    sha=args.source_commit or subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    try: result=check_release(json.loads(args.manifest.read_text('utf8')),args.evidence_dir,expected_commit=sha)
    except (ValueError,OSError):result={'status':'BLOCKED','errors':['Invalid manifest'],'production_eligible':False}
    print(json.dumps(result,indent=2))
    return 0 if result['status']=='PASS' else 1


if __name__=='__main__':raise SystemExit(main())
