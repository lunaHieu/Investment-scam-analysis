"""Health probes have one bounded slot, separate from provider and CORE pools."""
from concurrent.futures import ThreadPoolExecutor,TimeoutError as FutureTimeout
from threading import BoundedSemaphore,Lock
_POOL=ThreadPoolExecutor(max_workers=1,thread_name_prefix='eng01-health')
_SLOT=BoundedSemaphore(1)
def bounded_probe(call,timeout_s=.5):
    if timeout_s<=0 or not _SLOT.acquire(blocking=False):return {'ready':False,'reason':'PROBE_BUSY'}
    lock=Lock();released=False
    def release(done=None):
        nonlocal released
        with lock:
            if not released:released=True;_SLOT.release()
    try:future=_POOL.submit(call)
    except Exception:_SLOT.release();return {'ready':False,'reason':'PROBE_UNAVAILABLE'}
    future.add_done_callback(release)
    try:return future.result(timeout=min(.5,timeout_s))
    except Exception:future.cancel();return {'ready':False,'reason':'PROBE_UNAVAILABLE'}
    finally:
        if future.done():release()
