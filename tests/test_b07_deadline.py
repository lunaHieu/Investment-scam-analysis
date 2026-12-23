"""Ledger waits belong to the total explanation deadline too."""
from threading import Event
from time import monotonic
from tests.test_b07_service import Provider,Ledger,service
from tests.test_b07_grounding import request
def test_blocked_authorization_returns_fallback_within_total_deadline():
    release=Event()
    def authorize(req):release.wait(5);return True
    s=service(provider=Provider(),ledger=Ledger(),enabled=True,authorize=authorize)
    before=monotonic()
    try:
        out=s.explain(request())
        assert monotonic()-before<3.8 and out.generation_mode=="DETERMINISTIC_FALLBACK"
    finally:release.set()
