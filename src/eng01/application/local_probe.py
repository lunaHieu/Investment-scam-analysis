"""Health probes have one bounded slot, separate from provider and CORE pools."""
from concurrent.futures import ThreadPoolExecutor,TimeoutError as FutureTimeout
from threading import BoundedSemaphore
_POOL=ThreadPoolExecutor(max_workers=1,thread_name_prefix='eng01-health')
_SLOT=BoundedSemaphore(1)
def bounded_probe(call):
    if not _SLOT.acquire(blocking=False):return {'ready':False,'reason':'PROBE_BUSY'}
    try:future=_POOL.submit(call)
    except Exception:_SLOT.release();return {'ready':False,'reason':'PROBE_UNAVAILABLE'}
    future.add_done_callback(lambda done:_SLOT.release())
    try:return future.result(timeout=.5)
    except Exception:future.cancel();return {'ready':False,'reason':'PROBE_UNAVAILABLE'}
