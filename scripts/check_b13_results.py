"""Join the frozen B13 inventory to raw observations. Nonzero exit on deviations."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MODES=('E0','E1','E2','E3','E5','E6')


def read_rows(path):
    return [json.loads(line) for line in path.read_text('utf8').splitlines()]


def assess(matrix, profiles, kn, output):
    folder=ROOT/'tests/fixtures/delivery_b13'
    text=(folder/'cases.jsonl').read_text('utf8')
    cases=list(map(json.loads,text.splitlines()))
    lock=json.loads((folder/'lock.json').read_text('utf8'))
    if (sha256(text.encode()).hexdigest()!=lock['sha256_lf'] or len({r['id'] for r in cases})!=240
            or Counter(r['group'] for r in cases)!=lock['counts']):
        raise ValueError('Invalid case inventory')
    observed={}
    ids={r['id']:r for r in cases}
    for row in [*matrix,*profiles]:
        key=row['id'],row['mode']
        if key in observed or key[0] not in ids or key[1] not in MODES:
            raise ValueError(f'Unexpected or duplicate observation {key}')
        observed[key]=row
    summary=[]
    for case in cases:
        cid=case['id']
        if case['group']=='kn':
            for mode,data in kn['modes'].items():
                measured=[r for r in data['cases'] if r['query_id']==case['origin']]
                if len(measured)!=1 or measured[0]['expected']!=case['expected']['answerability']:
                    raise ValueError('Missing or inconsistent reference oracle')
                r=measured[0]
                errors=r['reasons'] or (['incomplete support'] if r['query_id'] in data['summary']['mismatches'] else [])
                summary.append((cid,mode,r['expected'],r['actual'],' | '.join(errors)))
            continue
        for mode in MODES:
            r=observed[cid,mode]
            errors=list(r['errors'])
            if not r.get('targets'):errors.append('no routed target')
            if mode in ('E5','E6') and not r.get('explanation_modes'):errors.append('no rendered explanation')
            summary.append((cid,mode,case['expected'].get('check','rule exclusions'),
                            ', '.join(t['reason'] for t in r.get('targets',[])),' | '.join(errors)))
    with output.open('w',encoding='utf8',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(('case_id','profile','expected','actual','deviation'))
        writer.writerows(summary)
    return {r[0] for r in summary if r[-1]}


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('matrix','profiles','kn','out'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    deviations=assess(read_rows(a.matrix),read_rows(a.profiles),json.loads(a.kn.read_text('utf8')),a.out)
    print(f'{len(deviations)} cases with deviations: {sorted(deviations)}')
    raise SystemExit(int(bool(deviations)))

