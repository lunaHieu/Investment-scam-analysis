"""Reconcile M1 raw log odds against the sum of active feature contributions."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from scripts.evaluate_b13 import load_pinned_m1

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('bundle','gold','out'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    bundle=load_pinned_m1(a.bundle)
    with a.gold.open(encoding='utf-8-sig') as stream:
        texts=[row['text'] for row in csv.DictReader(stream)]
    model=bundle.pipeline.named_steps['clf']
    features=bundle.pipeline.named_steps['features'].transform(texts).tocsr()
    actual=bundle.pipeline.decision_function(texts)
    contributions=features.multiply(model.coef_[0]).sum(axis=1)
    reconstructed=np.asarray(contributions).ravel()+model.intercept_[0]
    error=float(np.max(np.abs(actual-reconstructed)))
    report=dict(n=len(texts),max_abs_error=error,threshold=1e-6,scale='M1 raw linear log odds')
    a.out.write_text(json.dumps(report,indent=2)+'\n','utf8')
    raise SystemExit(int(len(texts)<100 or error>1e-6))

