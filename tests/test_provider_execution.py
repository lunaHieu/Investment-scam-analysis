from threading import Event
from concurrent.futures import ThreadPoolExecutor,Future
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

def test_result_before_done_callback_allows_next_call_without_releasing_its_slot(monkeypatch):
    class DeferredCallbackFuture(Future):
        def __init__(self,before_result=None):
            super().__init__();self.callbacks=[];self.before_result=before_result
        def add_done_callback(self,callback):self.callbacks.append(callback)
        def result(self,timeout=None):
            if self.before_result:self.before_result()
            return super().result(timeout)
    pool=ProviderExecutionPool();lease=pool.acquire()
    count=DeferredCallbackFuture();count.set_result('count')
    generate=DeferredCallbackFuture(lambda:[cb(count) for cb in count.callbacks])
    generate.set_running_or_notify_cancel()
    futures=iter((count,generate))
    monkeypatch.setattr(pool._executor,'submit',lambda call:next(futures))
    try:
        assert lease.run(lambda:None,.1)=='count'
        with pytest.raises(TimeoutError):lease.run(lambda:None,.01)
        lease.close()
        assert pool.active_leases==1
        generate.set_result('late')
        for callback in generate.callbacks:callback(generate)
        assert pool.active_leases==0
    finally:
        if not generate.done():generate.set_result('cleanup')
        for callback in generate.callbacks:callback(generate)
        lease.close();pool.shutdown()
