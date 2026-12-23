from datetime import datetime,timezone
from io import BytesIO
from urllib.error import HTTPError,URLError
import json,ssl
import pytest
from eng01.infrastructure import llm_provider as wire
from eng01.application.llm_ports import ProviderCallFailure

@pytest.mark.parametrize('raw,expected',[('120',120.),('Mon, 21 Dec 2026 00:02:00 GMT',120.),('-1',None),('NaN',None),('broken',None)])
def test_retry_after_parses_bounded_numeric_and_http_date(raw,expected):
    assert wire.parse_retry_after(raw,now=datetime(2026,12,21,tzinfo=timezone.utc))==expected
def test_long_retry_after_is_not_clamped_early():
    with pytest.raises(ProviderCallFailure) as err:wire.parse_retry_after('86401')
    assert err.value.public_code=='RETRY_AFTER_TOO_LONG'
def test_http_error_preserves_only_status_and_retry_metadata(monkeypatch):
    class Opener:
        def open(self,*a,**kw):raise HTTPError('https://not-contacted.invalid',503,'secret',{'Retry-After':'120'},BytesIO(b'{"error":{"message":"private@example.com"}}'))
    monkeypatch.setattr(wire,'build_opener',lambda *a:Opener())
    with pytest.raises(ProviderCallFailure) as err:wire.post_json('https://not-contacted.invalid',{}, {},1)
    assert err.value.public_code=='HTTP_503' and err.value.retry_after_s==120
    assert 'secret' not in str(err.value) and '@' not in str(err.value)

def test_http_unavailable_without_headers_still_has_transient_status(monkeypatch):
    class Opener:
        def open(self,*a,**kw):raise HTTPError('https://not-contacted.invalid',503,'private',None,BytesIO(b''))
    monkeypatch.setattr(wire,'build_opener',lambda *a:Opener())
    with pytest.raises(ProviderCallFailure) as err:wire.post_json('https://not-contacted.invalid',{}, {},1)
    assert err.value.public_code=='HTTP_503' and err.value.retry_after_s is None
@pytest.mark.parametrize('error,code',[(URLError(TimeoutError()),'NETWORK_TIMEOUT'),(URLError(ssl.SSLError()),'TLS_ERROR'),(URLError(OSError()),'NETWORK_UNAVAILABLE')])
def test_transport_failure_is_typed_without_exposing_message(monkeypatch,error,code):
    class Opener:
        def open(self,*a,**kw):raise error
    monkeypatch.setattr(wire,'build_opener',lambda *a:Opener())
    with pytest.raises(ProviderCallFailure) as err:wire.post_json('https://not-contacted.invalid',{}, {},1)
    assert err.value.public_code==code
