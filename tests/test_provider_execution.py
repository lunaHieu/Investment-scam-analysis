from threading import Event
from concurrent.futures import ThreadPoolExecutor
import pytest
from eng01.application.provider_execution import ProviderExecutionPool
from eng01.application.llm_explanation import bounded

def test_two_timed_out_calls_hold_slots_but_control_stays_available():
    pool=ProviderExecutionPool();release=Event();entered=[Event(),Event()]
    leases=[pool.acquire(),pool.acquire()]
    def run(i):
        def work():entered[i].set();release.wait(2)
        try:
            with pytest.raises(TimeoutError):leases[i].run(work,.05)
        finally:leases[i].close()
    try:
        with ThreadPoolExecutor(max_workers=2) as callers:
            results=[callers.submit(run,i) for i in range(2)]
            for e in entered:assert e.wait(1)
            for f in results:f.result(1)
        assert pool.acquire() is None
        assert bounded(lambda:'available',.2)=='available'
    finally:release.set();pool.shutdown()
    assert pool.active_leases==0 and pool.acquire() is None

def test_sequential_count_generate_use_same_lease_and_close_once():
    pool=ProviderExecutionPool();lease=pool.acquire()
    try:
        assert lease.run(lambda:1,.2)==1 and lease.run(lambda:2,.2)==2
        lease.close();lease.close()
        with pytest.raises(RuntimeError):lease.run(lambda:3,.2)
        a=pool.acquire();b=pool.acquire();assert a and b and pool.acquire() is None
        a.close();b.close()
    finally:pool.shutdown()
