"""Locked nearest-rank p95 and cluster bootstrap for the internal non-model API."""
import math
import random


def percentile(values,p):
    return sorted(values)[math.ceil(p*len(values))-1]


def statistics(rows,protocol):
    clusters=[[r['elapsed_ms'] for r in rows[i:i+protocol['per_batch']]] for i in range(0,len(rows),protocol['per_batch'])]
    rng=random.Random(protocol['seed'])
    bounds=[percentile([v for group in rng.choices(clusters,k=len(clusters)) for v in group],.95)
            for _ in range(protocol['bootstrap_resamples'])]
    errors=sum(r['status']!=r['expected_status'] for r in rows)
    return {'p95_ms':percentile([r['elapsed_ms'] for r in rows],.95),
            'upper_95_ms':percentile(bounds,.95),'unexpected_errors':errors,
            'error_upper95':1-.05**(1/len(rows)) if not errors else 1.}
