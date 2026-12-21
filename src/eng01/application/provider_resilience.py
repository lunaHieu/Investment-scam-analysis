"""Single-process provider health policy; no case content or I/O."""
from dataclasses import dataclass,field
from threading import Lock
from time import monotonic
from math import isfinite

ProviderKey=tuple[str,str,str]
@dataclass(frozen=True)
class ResiliencePolicy:
    version:str='b07-resilience-1'
    finalization_reserve_s:float=.2
    count_timeout_s:float=.6
    min_provider_window_s:float=.6
    failure_threshold:int=2
    failure_window_s:float=30.
    cooldown_s:float=30.
    def __post_init__(self):
        values=(self.finalization_reserve_s,self.count_timeout_s,self.min_provider_window_s,self.failure_window_s,self.cooldown_s)
        if any(not isfinite(v) or v<=0 for v in values) or self.failure_threshold<1:
            raise ValueError('Invalid resilience policy')
@dataclass(frozen=True)
class GateRejection:
    reason:str
@dataclass
class GatePermit:
    key:ProviderKey
    epoch:int
    probe:bool
    completed:bool=False
@dataclass
class _State:
    mode:str='HALF_OPEN'
    epoch:int=0
    probe_active:bool=False
    until:float=0.
    failures:list=field(default_factory=list)

class ProviderGate:
    def __init__(self,policy=None,*,clock=monotonic):
        self.policy=policy or ResiliencePolicy();self.clock=clock
        self._states={};self._lock=Lock()
    def state(self,key):
        with self._lock:return self._states.setdefault(key,_State()).mode
    def acquire(self,key):
        if len(key)!=3 or any(not isinstance(v,str) or not v or len(v)>160 for v in key):raise ValueError('Invalid provider profile')
        with self._lock:
            s=self._states.setdefault(key,_State());now=self.clock()
            if s.mode=='OPEN' and now>=s.until:
                s.mode='HALF_OPEN';s.epoch+=1;s.probe_active=False
            if s.mode in ('OPEN','CONFIG_BLOCKED'):return GateRejection(s.mode)
            if s.mode=='HALF_OPEN' and s.probe_active:return GateRejection('HALF_OPEN_BUSY')
            probe=s.mode=='HALF_OPEN'
            if probe:s.probe_active=True
            return GatePermit(key,s.epoch,probe)
    def complete(self,permit,observation,*,http_status=None,retry_after_s=None):
        if observation not in ('HEALTHY','TRANSIENT','CONFIG_ERROR','NEUTRAL','NOT_STARTED'):
            raise ValueError('Invalid observation')
        with self._lock:
            if permit.completed:return
            permit.completed=True;s=self._states[permit.key]
            if permit.epoch!=s.epoch:return
            if permit.probe:s.probe_active=False
            if observation in ('NEUTRAL','NOT_STARTED'):return
            now=self.clock()
            if observation=='CONFIG_ERROR':
                s.mode='CONFIG_BLOCKED';s.epoch+=1;return
            if observation=='HEALTHY':
                s.failures=[]
                if s.mode=='HALF_OPEN':s.mode='CLOSED';s.epoch+=1
                return
            if retry_after_s is not None and (not isfinite(retry_after_s) or not 0<=retry_after_s<=86400):
                s.mode='CONFIG_BLOCKED';s.epoch+=1;return
            s.failures=[t for t in s.failures if now-t<=self.policy.failure_window_s]+[now]
            immediate=permit.probe or http_status==429 or (http_status==503 and retry_after_s is not None)
            if immediate or len(s.failures)>=self.policy.failure_threshold:
                s.mode='OPEN';s.until=now+max(self.policy.cooldown_s,retry_after_s or 0);s.epoch+=1
    def reset(self,key):
        with self._lock:
            epoch=self._states.get(key,_State()).epoch+1
            self._states[key]=_State(epoch=epoch)

def classify_provider_failure(code):
    """Return health observation and normalized HTTP status, never free text."""
    if code=='INPUT_LIMIT':return 'NEUTRAL',None
    if code in ('NETWORK_TIMEOUT','NETWORK_UNAVAILABLE'):return 'TRANSIENT',None
    if isinstance(code,str) and code.startswith('HTTP_'):
        try:status=int(code.split('_')[1])
        except (IndexError,ValueError):return 'CONFIG_ERROR',None
        return ('TRANSIENT' if status in (408,429,500,502,503,504) else 'CONFIG_ERROR'),status
    return 'CONFIG_ERROR',None
