"""Bounded warm-path measurements for the Agent reference use case."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from random import Random
from time import perf_counter

from eng01.application import KnowledgeUnavailableError


def percentile(values, fraction):
    return values[ceil(len(values) * fraction) - 1] if values else None


def warm_reference_latency(service, requests, *, batches=30, batch_size=10):
    """Measure all outcomes, including degraded ones, and bootstrap whole batches."""
    if not requests or batches < 30 or batch_size * batches < 300:
        raise ValueError("At least 300 requests in 30 batches are required")

    def timed(request):
        start = perf_counter()
        try:
            result = service.execute_with_trace(request)
        except KnowledgeUnavailableError:
            return (perf_counter() - start) * 1000, "UNAVAILABLE", False
        return (perf_counter() - start) * 1000, result.executed_mode, result.embedding_attempted

    for request in requests[:2]:
        timed(request)
    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = [list(pool.map(timed, (
            requests[(i * batch_size + j) % len(requests)] for j in range(batch_size)
        ))) for i in range(batches)]
    times = [[row[0] for row in outcome] for outcome in outcomes]
    elapsed = sorted(x for batch in times for x in batch)
    rng = Random(104729)
    draws = sorted(percentile(sorted(x for batch in rng.choices(times, k=batches)
                                     for x in batch), .95) for _ in range(10_000))
    counts = Counter(mode or "UNKNOWN" for outcome in outcomes for _, mode, _ in outcome)
    return {
        "requests": len(elapsed), "batches": batches, "concurrency": 2,
        "p50_ms": percentile(elapsed, .50), "p95_ms": percentile(elapsed, .95),
        "p95_upper_95_ms": percentile(draws, .95), "mode_counts": dict(counts),
        "unavailable": counts["UNAVAILABLE"],
        "embedding_attempts": sum(embedded for group in outcomes for _, _, embedded in group),
        "batches_ms": times,
    }
