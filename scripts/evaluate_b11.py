"""Build review tables from actual JUnit and retain all 58 legacy baseline identities."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.check_product_release import check_release,read_checked


def table(path,rows):
    with path.open('w',encoding='utf8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def evaluate(evidence,destination):
    manifest=json.loads((evidence/'manifest.json').read_text('utf8'));sha=manifest['source_commit']
    checked=check_release(manifest,evidence,expected_commit=sha)
    if checked['status']!='PASS':raise ValueError('Evidence integrity blocked: '+str(checked['errors']))
    entry=next(e for e in manifest['gates'] if e['gate']=='trajectories')
    receipt=json.loads(read_checked(evidence,entry['path'],entry['sha256']).read_text('utf8'))
    tests=ET.parse(read_checked(evidence,receipt['junit'],receipt['junit_sha256'])).findall('.//testcase')
    cases=json.loads((ROOT/'tests/fixtures/delivery_b11/cases.json').read_text('utf8'));results=[]
    for case in cases:
        hits=[t for t in tests if '['+case['id']+']' in t.get('name','')]
        actual='MISSING';status='NOT_RUN';failure=''
        if len(hits)==1:
            test=hits[0];error=test.find('failure')
            if error is None:error=test.find('error')
            status='FAIL' if error is not None else 'SKIPPED' if test.find('skipped') is not None else 'PASS'
            props={p.get('name'):p.get('value') for p in test.findall('./properties/property')}
            actual=props.get('observed','See linked assertions')
            if error is not None:failure=(error.get('message','')+' '+(error.text or ''))[:3000]
        results.append(dict(case_id=case['id'],group=case['group'],provenance=case['provenance'],
            expected=case['expected'],actual=actual,status=status,first_mismatch=failure,source_commit=sha,evidence='trajectories.xml'))
    table(destination/'B11_CASE_RESULTS.csv',results)
    mapping=[]
    counterparts={
        'POL':('tests/test_policy.py','LEGACY_COMPONENT','CORE020 routing supersedes old flat probability routing; old component contract retained, no end-to-end baseline PASS inferred.'),
        'ADP':('tests/test_b08_mfi.py','INTERNAL_COUNTERPART','Internal projection tested; receiving MFI backend not run.'),
        'AGT':('tests/test_delivery_b11.py','SUPERSEDED_CORE020','Current per-target Agent context and CORE authority replace legacy probability-delta routing.'),
        'KN':('tests/test_b07_postgres.py','INTERNAL_COUNTERPART','Local provider doubles and generation ledger only; not retrieval/model quality qualification.'),
        'LIFE':('tests/test_delivery_b11.py','PARTIAL_COUNTERPART','Owned test DB/browser/retention checks do not prove every cache or physical storage medium.'),
        'DATA':('','NOT_RUN','Real data audit owned by ML branch; not rerun or imported into this candidate.'),
        'EXP':('','NOT_RUN','Real-model experiments are outside the software-only profile.')}
    if any(path and not (ROOT/path).is_file() for path,_,_ in counterparts.values()):raise ValueError('Mapped counterpart missing')
    with (ROOT/'docs/baseline/ACCEPTANCE_TRACKER.csv').open(encoding='utf-8-sig',newline='') as stream:
        for row in csv.DictReader(stream):
            path,binding,note=counterparts[row['test_id'].split('-')[0]]
            if row['test_id']=='EXP-04':path='tests/test_delivery_b11.py';binding='INTERNAL_COUNTERPART';note='Synthetic catalog metadata remains labelled; cannot qualify model quality.'
            mapping.append(dict(baseline_id=row['test_id'],baseline_policy=row['policy_version'],
                original_status=row['status'],original_row_sha256=hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
                binding=binding,current_counterpart=path,baseline_acceptance='NOT_REEXECUTED_AS_ORIGINAL',
                current_evidence='unit.xml;postgres.xml;trajectories.xml' if path else '',source_commit=sha,note=note))
    if len(mapping)!=58 or len({r['baseline_id'] for r in mapping})!=58:raise ValueError('Expected all 58 baseline identities')
    table(destination/'B11_ACCEPTANCE_MAPPING.csv',mapping)
    return results


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence-dir',type=Path,required=True);parser.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
    results=evaluate(args.evidence_dir,args.output_dir)
    print(json.dumps({'cases':len(results),'passed':sum(r['status']=='PASS' for r in results)}))
    raise SystemExit(0 if all(r['status']=='PASS' for r in results) else 1)
