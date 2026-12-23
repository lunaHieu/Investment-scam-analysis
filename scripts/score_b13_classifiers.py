"""Evaluate fixed local M1/M2 on previously used gold groups for regression."""
import argparse
import csv
import json
import math
from pathlib import Path
from time import perf_counter

from eng01.infrastructure.ml_inference import LoadedMlBundle
from eng01.infrastructure.onnx_inference import OnnxMlBundle


def measure(model, rows):
    observations=[]
    for row in rows:
        start=perf_counter()
        score=model.score_text(row['text'])
        observations.append((score,int(row['label']),(perf_counter()-start)*1000))
    n=len(rows)
    positives=sum(y for _,y,_ in observations)
    negatives=n-positives
    bins=[[] for _ in range(10)]
    for score,y,_ in observations:
        bins[min(9,int(score*10))].append(score-y)
    return dict(n=n,positives=positives,negatives=negatives,
                recall058=sum(y and p>=.58 for p,y,_ in observations)/positives,
                fpr058=sum(not y and p>=.58 for p,y,_ in observations)/negatives,
                fpr080=sum(not y and p>=.8 for p,y,_ in observations)/negatives,
                ece10=sum(abs(sum(group)) for group in bins)/n,
                brier=sum((p-y)**2 for p,y,_ in observations)/n,
                p95_ms=sorted(t for _,_,t in observations)[math.ceil(.95*n)-1],
                deviations=[dict(index=i+1,label=y,score=p) for i,(p,y,_) in enumerate(observations)
                            if (p>=.58)!=bool(y)])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('artifacts','gold','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    pin=Path(__file__).resolve().parents[1]/'requirements/inference-b13-model.json'
    models={'M1':LoadedMlBundle.load(args.artifacts/'m1_vi_v3_selected'),
            'M2':OnnxMlBundle.load(args.artifacts/'m2_bamibert_v10_selected',json.loads(pin.read_text('utf8')))}
    results={}
    for group in ('t_166_gold','adv_48_gold'):
        with (args.gold/(group+'.csv')).open(encoding='utf-8-sig') as stream:
            rows=list(csv.DictReader(stream))
        results[group]={name:measure(model,rows) for name,model in models.items()}
    args.output.write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')

