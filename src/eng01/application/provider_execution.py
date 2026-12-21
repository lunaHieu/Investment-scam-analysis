"""Bounded physical provider work, isolated from control/DB workers."""
from concurrent.futures import ThreadPoolExecutor,TimeoutError as FutureTimeout
from threading import Lock
from math import isfinite

class ProviderExecutionPool:
    def __init__(self):
        self._executor=ThreadPoolExecutor(max_workers=2,thread_name_prefix='eng01-provider')
        self._lock=Lock();self._active=0;self._closed=False
    @property
    def active_leases(self):
        with self._lock:return self._active
    def acquire(self):
        with self._lock:
            if self._closed or self._active>=2:return None
            self._active+=1
        return ExecutionLease(self)
    def _release(self):
        with self._lock:self._active-=1
    def shutdown(self):
        with self._lock:self._closed=True
        self._executor.shutdown(wait=True)

class ExecutionLease:
    def __init__(self,pool):
        self._pool=pool;self._lock=Lock();self._closed=False;self._pending=False;self._released=False
    def _done(self,future=None):
        with self._lock:
            self._pending=False
            if self._closed and not self._released:
                self._released=True;self._pool._release()
    def run(self,call,timeout_s):
        if not isfinite(timeout_s) or not 0<timeout_s<=3:raise TimeoutError('Provider deadline')
        with self._lock:
            if self._closed or self._pending:raise RuntimeError('Execution lease unavailable')
            self._pending=True
        try:future=self._pool._executor.submit(call)
        except Exception:self._done();raise
        future.add_done_callback(self._done)
        try:return future.result(timeout=timeout_s)
        except FutureTimeout:
            future.cancel()
            raise TimeoutError('Caller stopped waiting; physical I/O may continue') from None
    def close(self):
        with self._lock:
            self._closed=True
            if not self._pending and not self._released:
                self._released=True;self._pool._release()
