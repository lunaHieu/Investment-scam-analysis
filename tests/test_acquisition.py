"""Network-independent acquisition bounds; no publisher data or labels are used."""

import pytest

from eng01.mlops import acquisition


class Response:
    def __init__(self,chunks): self.chunks=iter(chunks)
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def read1(self,size): return next(self.chunks,b'')


def test_oversized_acquisition_is_rejected(monkeypatch):
    monkeypatch.setattr(acquisition,'LIMIT',4)
    monkeypatch.setattr(acquisition.urllib.request,'urlopen',lambda *a,**k:Response([b'12345']))
    with pytest.raises(ValueError,match='budget'):acquisition.get('https://example.org/data')


def test_acquisition_has_total_deadline(monkeypatch):
    clock=iter([0,91])
    monkeypatch.setattr(acquisition.time,'monotonic',lambda:next(clock))
    monkeypatch.setattr(acquisition.urllib.request,'urlopen',lambda *a,**k:Response([b'x']))
    with pytest.raises(TimeoutError,match='90 seconds'):acquisition.get('https://example.org/data')
