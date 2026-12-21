"""Read-only HTTP timing for the explicitly opt-in live diagnostic runner."""
from threading import Lock,local
from time import monotonic

class HttpTimingProbe:
    def __init__(self,*,clock=monotonic):
        self.clock=clock;self.events=[];self.lock=Lock();self.context=local()
    def install_connections(self,monkeypatch):
        import http.client
        for cls,stage in ((http.client.HTTPConnection,'tcp_connect'),(http.client.HTTPSConnection,'connect_tls')):
            original=cls.connect
            def connect(connection,*args,_original=original,_stage=stage,**kw):
                operation=getattr(self.context,'operation',None)
                if operation is None:return _original(connection,*args,**kw)
                return self._measure(operation,_stage,lambda:_original(connection,*args,**kw))
            monkeypatch.setattr(cls,'connect',connect)
    def _measure(self,operation,stage,call):
        entry={'operation':operation,'stage':stage,'start':self.clock(),'end':None,'outcome':None}
        with self.lock:self.events.append(entry)
        outcome='OK'
        try:return call()
        except TimeoutError:
            outcome='TIMEOUT';raise
        except Exception:
            outcome='ERROR';raise
        finally:
            end=self.clock()
            with self.lock:entry.update(end=end,outcome=outcome)
    def wrap_factory(self,factory):
        def wrapped(*args):
            opener=factory(*args);original=opener.open
            def open_timed(request,*a,**kw):
                url=getattr(request,'full_url','').split('?',1)[0]
                operation='COUNT' if url.endswith(':countTokens') or url.endswith('/input_tokens') else 'GENERATE'
                previous=getattr(self.context,'operation',None);self.context.operation=operation
                try:response=self._measure(operation,'headers_wait',lambda:original(request,*a,**kw))
                finally:self.context.operation=previous
                read=response.read
                response.read=lambda *ra,**rk:self._measure(operation,'body_read',lambda:read(*ra,**rk))
                return response
            opener.open=open_timed
            return opener
        return wrapped
    def snapshot(self,start,cutoff):
        with self.lock:
            rows=[]
            for entry in self.events:
                if not start<=entry['start']<=cutoff:continue
                complete=entry['end'] is not None and entry['end']<=cutoff
                end=entry['end'] if complete else cutoff
                rows.append({'operation':entry['operation'],'stage':entry['stage'],
                    'start_ms':(entry['start']-start)*1000,'elapsed_ms':max(0,end-entry['start'])*1000,
                    'outcome':entry['outcome'] if complete else 'IN_FLIGHT_AT_RETURN'})
            return rows
