"""Persistent live-benchmark caps across disposable databases. No payloads or keys."""
from pathlib import Path
from contextlib import contextmanager
from hashlib import sha256
from threading import RLock
from uuid import uuid4
import json,os
from time import monotonic
from .llm_provider import post_json
_LOCK=RLock()
class GenerationCampaignBudget:
    def __init__(self,path):
        self.path=Path(path).resolve()
        self.path.parent.mkdir(parents=True,exist_ok=True)
    @contextmanager
    def _data(self):
        with _LOCK:
            lock=self.path.with_suffix(".lock");nonce=uuid4().hex
            try:
                with lock.open("x",encoding="ascii") as stream:stream.write(nonce)
            except OSError:raise ValueError("Campaign lock unavailable; no automatic recovery") from None
            try:
                if self.path.exists():data=json.loads(self.path.read_text("utf8"))
                else:data={"approval":"B07_10USD_1000GENERATE_1000COUNT","generate_reserved":0,"count_reserved":0,
                    "microusd_reserved":0,"generations":{},"counts":{}}
                if data.get("approval")!="B07_10USD_1000GENERATE_1000COUNT":raise ValueError("Campaign approval mismatch")
                yield data
                tmp=self.path.with_suffix(".tmp-"+nonce)
                with tmp.open("x",encoding="utf8") as stream:
                    json.dump(data,stream,ensure_ascii=False,sort_keys=True);stream.flush();os.fsync(stream.fileno())
                os.replace(tmp,self.path)
            finally:
                if lock.exists() and lock.read_text("ascii")==nonce:lock.unlink()
    def reserve_generate(self,call_id,provider,*,provider_cap=None):
        price={"GEMINI":3300,"OPENAI":7200}.get(provider)
        if price is None or not call_id or len(call_id)>160:raise ValueError("Unapproved dispatch")
        if provider_cap is not None and (type(provider_cap) is not int or not 1<=provider_cap<=1000):
            raise ValueError('Invalid provider cap')
        with self._data() as data:
            if call_id in data["generations"]:raise ValueError("Dispatch already reserved")
            if provider_cap is not None and sum(g['provider']==provider for g in data['generations'].values())>=provider_cap:
                raise ValueError('Provider smoke cap exhausted')
            if data["generate_reserved"]>=1000 or data["microusd_reserved"]+price>10000000:
                raise ValueError("Campaign cap exhausted")
            data["generations"][call_id]={"provider":provider,"reserve_microusd":price}
            data["generate_reserved"]+=1;data["microusd_reserved"]+=price
    def reserve_count(self,key):
        with self._data() as data:
            if key in data["counts"]:
                value=data["counts"][key]
                if type(value) is int:return value
                raise ValueError("Count dispatch uncertain; not retried")
            if data["count_reserved"]>=1000:raise ValueError("Count cap exhausted")
            data["counts"][key]=None;data["count_reserved"]+=1
            return None
    def finish_count(self,key,count):
        if type(count) is not int or not 0<count<=6000:raise ValueError("Invalid count")
        with self._data() as data:
            if key not in data["counts"]:raise ValueError("No count reservation")
            data["counts"][key]=count
class CampaignTransport:
    def __init__(self,budget,provider,transport=post_json,*,provider_generate_cap=None):
        self.budget,self.provider,self.transport=budget,provider,transport
        self.provider_generate_cap=provider_generate_cap
    def __call__(self,url,headers,body,timeout):
        started=monotonic()
        def remaining():
            value=timeout-(monotonic()-started)
            if value<=0:raise TimeoutError("Campaign bookkeeping exhausted deadline")
            return value
        is_count=url.endswith(":countTokens") or url.endswith("/input_tokens")
        if is_count:
            # Gemini exposes a provider-managed alias: do not reuse token counts across calls.
            revision=uuid4().hex if self.provider=="GEMINI" else "pinned-snapshot"
            key=sha256((self.provider+revision+json.dumps(body,sort_keys=True,ensure_ascii=False)).encode()).hexdigest()
            cached=self.budget.reserve_count(key)
            field="totalTokens" if self.provider=="GEMINI" else "input_tokens"
            if cached is not None:return {field:cached},{}
            result,meta=self.transport(url,headers,body,remaining())
            self.budget.finish_count(key,result.get(field))
            return result,meta
        self.budget.reserve_generate(headers.get("X-Client-Request-Id"),self.provider,provider_cap=self.provider_generate_cap)
        return self.transport(url,headers,body,remaining())
