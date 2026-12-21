"""The diagnostic wrapper observes the unchanged urllib request, not a retry."""
import json
from threading import Thread,Event
from time import monotonic
from urllib.request import Request

def test_http_headers_and_body_are_measured_without_request_details():
    from tests.b07_latency_support import HttpTimingProbe
    class Clock:
        value=0.0
        def __call__(self):return self.value
    clock=Clock()
    class Response:
        def read(self,*args):clock.value+=.2;return b'{}'
    class Opener:
        def open(self,*args,**kw):clock.value+=.7;return Response()
    probe=HttpTimingProbe(clock=clock)
    opener=probe.wrap_factory(lambda *args:Opener())()
    req=Request('https://provider.invalid/models/m:countTokens',headers={'Authorization':'Bearer private-secret'})
    response=opener.open(req,timeout=3);assert response.read(128)==b'{}'
    rows=probe.snapshot(0,clock())
    assert [(r['operation'],r['stage']) for r in rows]==[('COUNT','headers_wait'),('COUNT','body_read')]
    assert abs(rows[0]['elapsed_ms']-700)<.001 and abs(rows[1]['elapsed_ms']-200)<.001
    assert 'private-secret' not in json.dumps(rows) and 'provider.invalid' not in json.dumps(rows)

def test_late_http_completion_is_in_flight_at_the_original_return_time():
    from tests.b07_latency_support import HttpTimingProbe
    entered=Event();release=Event()
    class Response:
        def read(self,*args):return b'{}'
    class Opener:
        def open(self,*args,**kw):entered.set();release.wait(2);return Response()
    probe=HttpTimingProbe();opener=probe.wrap_factory(lambda *args:Opener())()
    start=monotonic();thread=Thread(target=lambda:opener.open(Request('https://provider.invalid/m:generateContent')))
    thread.start()
    try:
        assert entered.wait(1);cutoff=monotonic()
        before=probe.snapshot(start,cutoff)
        assert before[0]['outcome']=='IN_FLIGHT_AT_RETURN'
        release.set();thread.join(1)
        assert probe.snapshot(start,cutoff)==before
    finally:release.set();thread.join(2)

def test_connection_timing_is_nested_and_does_not_replace_transport(monkeypatch):
    import http.client
    from tests.b07_latency_support import HttpTimingProbe
    class Clock:
        value=0.0
        def __call__(self):return self.value
    clock=Clock()
    def tcp(connection):clock.value+=.4
    def tls(connection):http.client.HTTPConnection.connect(connection);clock.value+=.3
    monkeypatch.setattr(http.client.HTTPConnection,'connect',tcp)
    monkeypatch.setattr(http.client.HTTPSConnection,'connect',tls)
    class Response:
        def read(self,*args):return b'{}'
    class Opener:
        def open(self,*args,**kwargs):http.client.HTTPSConnection('not-contacted.invalid').connect();return Response()
    probe=HttpTimingProbe(clock=clock);probe.install_connections(monkeypatch)
    opener=probe.wrap_factory(lambda *args:Opener())()
    opener.open(Request('https://provider.invalid/m:generateContent'))
    rows={r['stage']:r for r in probe.snapshot(0,clock())}
    assert abs(rows['tcp_connect']['elapsed_ms']-400)<.001
    assert abs(rows['connect_tls']['elapsed_ms']-700)<.001
    assert abs(rows['headers_wait']['elapsed_ms']-700)<.001
