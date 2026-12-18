"""Isolated CPU encoder worker, data-only JSONL IPC, offline safe-weight loading."""
import os,json,sys,hashlib,importlib.metadata
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",TOKENIZERS_PARALLELISM="false",
                  OMP_NUM_THREADS="4",MKL_NUM_THREADS="4")
def peak_rss():
    if os.name=="nt":
        import ctypes
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_=[("cb",wintypes.DWORD),("PageFaultCount",wintypes.DWORD)]+[(n,ctypes.c_size_t) for n in
                ("PeakWorkingSetSize","WorkingSetSize","QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage",
                 "QuotaPeakNonPagedPoolUsage","QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage")]
        kernel=ctypes.WinDLL("kernel32");kernel.GetCurrentProcess.restype=wintypes.HANDLE
        process=kernel.GetCurrentProcess();info=Counters();info.cb=ctypes.sizeof(info)
        measure=ctypes.WinDLL("psapi").GetProcessMemoryInfo
        measure.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
        measure.restype=wintypes.BOOL
        if not measure(process,ctypes.byref(info),info.cb):
            raise RuntimeError("Memory measurement unavailable")
        return info.PeakWorkingSetSize
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024

def main():
    root=Path(sys.argv[1]).resolve()
    manifest=json.loads((root/"approved-files.json").read_text(encoding="utf8"))
    if manifest["revision"]!="5617a9f61b028005a4858fdac845db406aefb181":raise ValueError("Wrong revision")
    for name,info in manifest["files"].items():
        path=(root/name).resolve()
        if not path.is_relative_to(root):raise ValueError("Invalid model path")
        digest=hashlib.sha256()
        with path.open("rb") as f:
            while block:=f.read(1024*1024):digest.update(block)
        if digest.hexdigest()!=info["sha256"]:raise ValueError("Model changed")
    if manifest["files"]["pytorch_model.bin"]["sha256"]!="b5e0ce3470abf5ef3831aa1bd5553b486803e83251590ab7ff35a117cf6aad38":
        raise ValueError("Unapproved weights")
    versions={p:importlib.metadata.version(p) for p in ("torch","transformers","sentence-transformers")}
    if versions!={"torch":"2.16.0","transformers":"5.27.1","sentence-transformers":"6.3.0"}:
        raise ValueError("Unapproved encoder environment")
    import torch
    from sentence_transformers import SentenceTransformer
    torch.set_num_threads(4)
    model=SentenceTransformer(str(root),device="cpu",trust_remote_code=False,local_files_only=True,
        model_kwargs={"weights_only":True,"attn_implementation":"eager","torch_dtype":torch.float32})
    model.max_seq_length=512
    print(json.dumps({"ready":True,"versions":versions,"peak_rss":peak_rss()}),flush=True)
    for line in sys.stdin:
        try:
            request=json.loads(line)
            if request.get("close"):break
            texts=request["texts"];limit=request["limit"]
            if not isinstance(texts,list) or len(texts)>128 or limit not in (256,512):raise ValueError("Invalid request")
            vectors=[]
            for text in texts:
                if not isinstance(text,str) or not text.strip():raise ValueError("Empty text")
                tokens=model.tokenizer(text,truncation=False,add_special_tokens=True)["input_ids"]
                if len(tokens)>limit:raise ValueError("Token budget exceeded; split required")
                vector=model.encode([text],batch_size=1,normalize_embeddings=True,convert_to_numpy=True,
                                    show_progress_bar=False,precision="float32")[0]
                vectors.append([float(v) for v in vector])
                if peak_rss()>8*1024**3:raise ValueError("Memory budget exceeded")
            print(json.dumps({"vectors":vectors,"peak_rss":peak_rss()}),flush=True)
        except Exception:
            print(json.dumps({"error":"Encoder input/resource failure"}),flush=True)

if __name__=="__main__":
    try:main()
    except Exception:
        print(json.dumps({"error":"Encoder setup failed"}),flush=True)
        sys.exit(2)
