import pytest
from eng01.application.provider_resilience import ProviderGate,ResiliencePolicy,GateRejection
KEY=('GEMINI','model','primary')
class Clock:
    value=0.
    def __call__(self):return self.value
    def advance(self,n):self.value+=n
def ready():
    c=Clock();g=ProviderGate(clock=c);p=g.acquire(KEY);g.complete(p,'HEALTHY');return g,c
def test_cold_start_and_half_open_has_single_foreground_probe():
    g=ProviderGate();p=g.acquire(KEY)
    assert isinstance(g.acquire(KEY),GateRejection)
    g.complete(p,'HEALTHY');assert g.state(KEY)=='CLOSED'
def test_threshold_window_and_idempotent_observation():
    g,c=ready();p=g.acquire(KEY);g.complete(p,'TRANSIENT');g.complete(p,'TRANSIENT')
    assert g.state(KEY)=='CLOSED'
    g.complete(g.acquire(KEY),'TRANSIENT');assert g.state(KEY)=='OPEN'
    assert isinstance(g.acquire(KEY),GateRejection)
    c.advance(30);p=g.acquire(KEY);assert g.state(KEY)=='HALF_OPEN'
    assert isinstance(g.acquire(KEY),GateRejection)
    g.complete(p,'TRANSIENT');assert g.state(KEY)=='OPEN'
def test_old_failure_expires_and_neutral_does_not_claim_health():
    g,c=ready();g.complete(g.acquire(KEY),'TRANSIENT');c.advance(31)
    g.complete(g.acquire(KEY),'TRANSIENT');assert g.state(KEY)=='CLOSED'
    g2=ProviderGate();p=g2.acquire(KEY);g2.complete(p,'NOT_STARTED');assert g2.state(KEY)=='HALF_OPEN'
    assert not isinstance(g2.acquire(KEY),GateRejection)
@pytest.mark.parametrize('status,retry',[(429,None),(503,120.)])
def test_retry_after_opens_immediately_and_is_not_shortened(status,retry):
    g,c=ready();g.complete(g.acquire(KEY),'TRANSIENT',http_status=status,retry_after_s=retry)
    assert g.state(KEY)=='OPEN'
    c.advance(29 if retry is None else 119);assert isinstance(g.acquire(KEY),GateRejection)
    c.advance(1);assert not isinstance(g.acquire(KEY),GateRejection)
def test_reset_epoch_ignores_old_completions():
    g,c=ready();p=g.acquire(KEY);g.reset(KEY);g.complete(p,'CONFIG_ERROR')
    assert g.state(KEY)=='HALF_OPEN'
def test_configuration_errors_require_operator_reset():
    g,c=ready();g.complete(g.acquire(KEY),'CONFIG_ERROR');c.advance(100000)
    assert g.state(KEY)=='CONFIG_BLOCKED' and isinstance(g.acquire(KEY),GateRejection)
    g.reset(KEY);assert g.state(KEY)=='HALF_OPEN'
def test_late_healthy_turn_does_not_close_open_circuit():
    g,c=ready();a=g.acquire(KEY);b=g.acquire(KEY)
    g.complete(a,'TRANSIENT',http_status=429);g.complete(b,'HEALTHY')
    assert g.state(KEY)=='OPEN'
