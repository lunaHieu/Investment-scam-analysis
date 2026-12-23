"""Public-corpus loading and bounded Gemini REST adapter; never logs API bodies."""
from datetime import date
from pathlib import Path
import json,math,unicodedata
from time import monotonic
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from eng01.contracts import EmbeddingProfile,EmbeddingDocument,EmbeddingQuery,validate_vector
from .knowledge_retrieval import read_release

BGE_REVISION="5617a9f61b028005a4858fdac845db406aefb181"

def gemini_profile(run_namespace="configuration-only"):
    return EmbeddingProfile(provider="GEMINI",model="gemini-embedding-2",
        revision="api-model-id-not-immutable",tokenizer_revision="provider-managed",
        dimension=768,pooling="PROVIDER",document_prefix="title: {title} | text: ",
        query_prefix="task: search result | query: ",max_document_tokens=8192,max_query_tokens=8192,run_namespace=run_namespace)

def bge_profile():
    from hashlib import sha256
    pinned=Path(__file__).resolve().parents[3]/"requirements/embedding-b04-model.json"
    inventory=json.loads(pinned.read_text(encoding="utf8"))
    fingerprint=sha256(json.dumps(inventory,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return EmbeddingProfile(provider="LOCAL",model="BAAI/bge-m3",revision=BGE_REVISION,
        tokenizer_revision=BGE_REVISION,dimension=1024,pooling="CLS",artifact_inventory_sha256=fingerprint)

def load_public_corpus(root=None):
    root=root or Path(__file__).resolve().parents[3]/"data/reference/kn_uts_vlc_v1"
    manifest,data=read_release(root)
    if manifest["upstream"]["dataset_declared_license"]!="MIT":
        raise ValueError("Corpus rights need review")
    sources={s["source_id"]:s for s in data["sources"]}
    documents=[]
    for c in data["chunks"]:
        s=sources[c["source_id"]]
        if s["scope_status"]!="VERIFIED_SELECTED_PROVISIONS":raise ValueError("Unreviewed source")
        documents.append(EmbeddingDocument(chunk_id=c["chunk_id"],source_id=c["source_id"],
            title=s["title"]+" — "+c["official_locator"],text=c["retrieval_text"],
            official_url=s["official_url"],official_locator=c["official_locator"],
            rights_basis="PUBLIC_LEGAL_REFERENCE_INTERNAL; UTS_VLC MIT metadata; editorial summaries retained",
            checked_on=s["checked_on"],effective_from=c["effective_from"],
            effective_until=c.get("effective_until"),corpus_release=manifest["release"],text_kind=c["text_kind"]))
    return tuple(documents)

def normalized_vector(values,profile):
    if len(values)!=profile.dimension or any(type(x) not in (int,float) or not math.isfinite(x) for x in values):
        raise ValueError("Malformed provider vector")
    norm=math.sqrt(math.fsum(x*x for x in values))
    if norm==0:raise ValueError("Zero provider vector")
    return validate_vector(tuple(x/norm for x in values),profile)

class _PinnedProvider:
    @property
    def profile(self):return self._profile


class GeminiEmbeddingProvider(_PinnedProvider):
    def __init__(self,key,*,send=None,max_calls=256,max_input_bytes=1000000,run_namespace=None,reserve=None):
        if not isinstance(key,str) or not key.strip():raise ValueError("Embedding credential not configured")
        from uuid import uuid4
        self._profile=gemini_profile(run_namespace or uuid4().hex)
        self._key=key
        self._reserve=reserve
        self._send=send or self._request
        self.max_calls=max_calls
        self.max_input_bytes=max_input_bytes
        self.calls=0;self.input_bytes=0

    def _request(self,payload,headers):
        endpoint="https://generativelanguage.googleapis.com/v1beta/models/gemini-embedding-2:embedContent"
        request=Request(endpoint,data=json.dumps(payload).encode(),headers=headers,method="POST")
        # No redirect with credential, automatic retries, or error-body logging.
        import urllib.request,time
        # Pace calls explicitly; there is no automatic retry or billing change.
        time.sleep(1.05)
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self,*args):return None
        with urllib.request.build_opener(NoRedirect).open(request,timeout=30) as response:
            return json.loads(response.read(200000))

    def _encode(self,text,limit):
        text=unicodedata.normalize("NFC",text)
        # UTF-8 bytes are a conservative text-token upper bound for this bounded
        # public benchmark. Reject rather than silently truncate.
        size=len(text.encode())
        if not text.strip() or size>limit:raise ValueError("Embedding input budget exceeded")
        if self.calls>=self.max_calls or self.input_bytes+size>self.max_input_bytes:
            raise ValueError("Embedding run budget exhausted")
        self.calls+=1;self.input_bytes+=size
        if self._reserve is not None:self._reserve(self.calls,self.input_bytes)
        payload={"model":"models/"+self.profile.model,"content":{"parts":[{"text":text}]},
                 "outputDimensionality":self.profile.dimension}
        try:
            response=self._send(payload,{"x-goog-api-key":self._key,"Content-Type":"application/json"})
            return normalized_vector(response["embedding"]["values"],self.profile)
        except HTTPError as exc:
            raise ValueError("Embedding provider HTTP "+str(exc.code)) from None
        except Exception as exc:
            raise ValueError("Embedding provider failure "+type(exc).__name__) from None

    def encode_documents(self,documents):
        return tuple(self._encode(self.profile.document_prefix.format(title=d.title)+d.text,self.profile.max_document_tokens)
                     for d in documents)

    def encode_query(self,text):
        return EmbeddingQuery.from_vector(self.profile,
            self._encode(self.profile.query_prefix+text,self.profile.max_query_tokens))


class LocalBgeProvider(_PinnedProvider):
    """CPU model runs in the separately approved environment, never runtime venv."""
    def __init__(self,python,model_directory):
        import os,subprocess,threading,queue
        self._profile=bge_profile();self._queue=queue.Queue();self._lock=threading.Lock();self._broken=False
        worker=Path(__file__).resolve().parents[3]/"scripts/bge_encoder_worker.py"
        self.process=subprocess.Popen([str(python),"-B",str(worker),str(model_directory)],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding="utf8",
            env={**os.environ,"PYTHONUTF8":"1","HF_HUB_OFFLINE":"1","TRANSFORMERS_OFFLINE":"1"})
        def read():
            while line:=self.process.stdout.readline(4000000):self._queue.put(line)
            self._queue.put(None)
        try:
            threading.Thread(target=read,daemon=True).start()
            self.metadata=self._receive()
            if (not self.metadata.get("ready") or
                self.metadata.get("artifact_inventory_sha256")!=self.profile.artifact_inventory_sha256 or
                self.metadata.get("pooling")!=self.profile.pooling or self.metadata.get("dimension")!=self.profile.dimension):
                raise ValueError("Local encoder setup unavailable")
        except BaseException:
            self.close();raise

    def _receive(self, timeout=None):
        if self._broken:raise ValueError("Local encoder permanently unavailable")
        try:
            line=self._queue.get(timeout=240 if timeout is None else timeout)
            value=json.loads(line)
            if not isinstance(value,dict) or "error" in value:raise ValueError()
            return value
        except BaseException as exc:
            if timeout is None:
                self.close()
            else:
                self._abort()
            if not isinstance(exc,Exception):raise
            raise ValueError("Local encoder unavailable") from None

    def _encode(self, texts, limit, *, deadline=None):
        if deadline is None:
            self._lock.acquire()
        else:
            remaining = deadline - monotonic()
            if remaining <= 0 or not self._lock.acquire(timeout=remaining):
                raise ValueError("Local encoder deadline")
        try:
            if self._broken:raise ValueError("Local encoder permanently unavailable")
            if deadline is not None and monotonic() >= deadline:
                raise ValueError("Local encoder deadline")
            try:
                self.process.stdin.write(json.dumps({"texts":texts,"limit":limit},ensure_ascii=False)+"\n")
                self.process.stdin.flush()
                response = (self._receive() if deadline is None
                            else self._receive(max(0, deadline - monotonic())))
                self.metadata["peak_rss"]=max(self.metadata["peak_rss"],response["peak_rss"])
                vectors=response["vectors"]
                if len(vectors)!=len(texts):raise ValueError("Incomplete encoder result")
                return tuple(validate_vector(v,self.profile) for v in vectors)
            except BaseException as exc:
                if deadline is None:
                    self.close()
                else:
                    self._abort()
                if not isinstance(exc,Exception):raise
                raise ValueError("Local encoder unavailable or input unsupported") from None
        finally:
            self._lock.release()

    def encode_documents(self,documents):
        return self._encode([unicodedata.normalize("NFC",d.title+"\n"+d.text) for d in documents],
                            self.profile.max_document_tokens)

    def encode_query(self, text, *, deadline=None):
        return EmbeddingQuery.from_vector(self.profile,
            self._encode([unicodedata.normalize("NFC",text)], self.profile.max_query_tokens, deadline=deadline)[0])

    def _abort(self):
        self._broken = True
        if self.process.poll() is None:
            self.process.terminate()

    def close(self):
        self._broken = True
        if self.process.poll() is None:
            self.process.terminate()
            try:self.process.wait(timeout=10)
            except Exception:self.process.kill();self.process.wait()
        for pipe in (self.process.stdin,self.process.stdout):
            if pipe:pipe.close()



class EmbeddingRunLease:
    """OS-owned exclusive run lifetime. Keep the lock inode after closing."""
    def __init__(self,directory):
        self.directory=Path(directory).resolve();self._file=None;self._pid=None;self._bound=False

    def __enter__(self):
        import os
        if self._file is not None:raise ValueError("Run lease already acquired")
        self.directory.parent.mkdir(parents=True,exist_ok=True)
        path=self.directory.with_name(self.directory.name+".embedding.lock")
        stream=path.open("a+b",buffering=0)
        try:
            if stream.seek(0,2)==0:stream.write(b"0")
            stream.seek(0)
            if os.name=="nt":
                import msvcrt
                msvcrt.locking(stream.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BaseException as exc:
            stream.close()
            if isinstance(exc,OSError):raise ValueError("Embedding run already active or unavailable") from None
            raise
        self._file=stream;self._pid=os.getpid()
        return self

    def assert_owner(self,directory):
        import os
        if self._file is None or self._pid!=os.getpid() or self.directory!=Path(directory).resolve():
            raise ValueError("Embedding run ownership required")

    def close(self):
        # Closing releases the OS lock on normal exit and process termination.
        if self._file is not None:
            self._file.close();self._file=None

    def __exit__(self,*args):self.close()

class EmbeddingRunCache:
    """Bounded, data-only offline checkpoint. Canary is a drift probe, not vendor attestation."""
    def __init__(self,path,profile,input_sha256,*,resume=False,lease=None):
        from threading import Lock
        self.path=Path(path).resolve();self.profile=profile;self.input_sha256=input_sha256;self._lock=Lock()
        self._closed=True;self._owns_lease=lease is None
        self._lease=lease if lease is not None else EmbeddingRunLease(self.path.parent).__enter__()
        try:
            self._lease.assert_owner(self.path.parent)
            if self._lease._bound:raise ValueError("Run already has a cache owner")
            self._lease._bound=True;self._closed=False
            self._restore(resume)
        except BaseException:
            self.close()
            raise

    def _restore(self,resume):
        profile=self.profile;input_sha256=self.input_sha256
        self.values={};self.stats={"api_calls":0,"input_bytes":0}
        if resume:
            if self.path.stat().st_size>4000000:raise ValueError("Oversized encoder checkpoint")
            from hashlib import sha256
            data=json.loads(self.path.read_text(encoding="utf8"))
            checksum=data.pop("checksum")
            canonical=json.dumps(data,ensure_ascii=False,sort_keys=True,allow_nan=False)
            if sha256(canonical.encode()).hexdigest()!=checksum:raise ValueError("Checkpoint checksum mismatch")
            if (data["profile"]!=profile.model_dump(mode="json") or data["input_sha256"]!=input_sha256
                or len(data["vectors"])>256):raise ValueError("Encoder checkpoint changed")
            self.values={k:validate_vector(v,profile) for k,v in data["vectors"].items()}
            self.stats=data["stats"]
            if any(type(self.stats[k]) is not int or self.stats[k]<0 for k in ("api_calls","input_bytes")):
                raise ValueError("Invalid run budget")
        elif self.path.exists():raise ValueError("Encoder checkpoint exists")

    def __enter__(self):return self

    def close(self):
        if not self._closed:
            self._closed=True;self._lease._bound=False
        if self._owns_lease:self._lease.close()

    def __exit__(self,*args):self.close()

    def _assert_owner(self):
        if self._closed:raise ValueError("Embedding cache closed")
        self._lease.assert_owner(self.path.parent)

    def save(self):
        self._assert_owner()
        self.path.parent.mkdir(parents=True,exist_ok=True)
        temp=self.path.with_suffix(".tmp")
        data={"schema":"embedding-checkpoint.1","profile":self.profile.model_dump(mode="json"),
              "input_sha256":self.input_sha256,"vectors":self.values,"stats":self.stats}
        from hashlib import sha256
        canonical=json.dumps(data,ensure_ascii=False,sort_keys=True,allow_nan=False)
        data["checksum"]=sha256(canonical.encode()).hexdigest()
        raw=json.dumps(data,ensure_ascii=False,sort_keys=True,allow_nan=False)
        if len(raw.encode())>4000000:raise ValueError("Oversized encoder checkpoint")
        temp.write_text(raw,encoding="utf8")
        temp.replace(self.path)

    def get_or_encode(self,key,encode):
        with self._lock:
            self._assert_owner()
            if key not in self.values:
                if len(self.values)>=256:raise ValueError("Encoder checkpoint quota")
                self.values[key]=validate_vector(encode(),self.profile)
                self.save()
            return self.values[key]

    @staticmethod
    def check_canary(vector,*,baseline):
        if len(vector)!=len(baseline) or math.fsum(a*b for a,b in zip(vector,baseline,strict=True))<0.99999:
            raise ValueError("Encoder drift; rebuild required")
