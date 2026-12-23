"""Bounded offline cross-encoder IPC. Only pinned safetensors are accepted."""
import hashlib
import json
import os
from pathlib import Path
import sys

from bge_encoder_worker import peak_rss

REVISION = "953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e"
WEIGHTS = "d9e3e081faff1eefb84019509b2f5558fd74c1a05a2c7db22f74174fcedb5286"
NAMES = {"config.json","tokenizer.json","tokenizer_config.json","special_tokens_map.json",
         "sentencepiece.bpe.model","model.safetensors"}


def main():
    path = Path(sys.argv[1])
    manifest = json.loads((path/"inventory.json").read_text("utf8"))
    if (manifest["revision"]!=REVISION or manifest["license"]!="apache-2.0"
            or set(manifest["files"])!=NAMES
            or {f.name for f in path.iterdir()}!=NAMES|{"inventory.json"}
            or manifest["files"]["model.safetensors"]["sha256"]!=WEIGHTS):
        raise ValueError("Pinned inventory required")
    for name, record in manifest["files"].items():
        file = path/name
        if not file.is_file() or file.stat().st_size!=record["bytes"]:
            raise ValueError("Incomplete artifact")
        with file.open("rb") as fh:
            if hashlib.file_digest(fh,"sha256").hexdigest()!=record["sha256"]:
                raise ValueError("Artifact mismatch")
    os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",TOKENIZERS_PARALLELISM="false")
    import torch
    from transformers import AutoModelForSequenceClassification,AutoTokenizer
    torch.set_num_threads(4)
    tok = AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
    model = AutoModelForSequenceClassification.from_pretrained(
        path,local_files_only=True,trust_remote_code=False,use_safetensors=True).eval()
    if peak_rss()>8*1024**3:
        raise ValueError("Memory cap")
    print(json.dumps({"ready":True,"revision":REVISION,"rss":peak_rss()}),flush=True)
    for line in sys.stdin:
        try:
            row = json.loads(line)
            q, passages = row["question"],row["passages"]
            if not isinstance(q,str) or not isinstance(passages,list) or len(passages)>20:
                raise ValueError("Invalid ranking batch")
            scores = []
            with torch.inference_mode():
                for passage in passages:
                    encoded = tok(q,passage,return_tensors="pt",truncation=False,verbose=False)
                    if encoded["input_ids"].shape[1]>512:
                        raise ValueError("Pair too long")
                    scores.append(float(model(**encoded).logits.reshape(-1)[0]))
            if peak_rss()>8*1024**3:
                raise ValueError("Memory cap")
            print(json.dumps({"scores":scores,"rss":peak_rss()},allow_nan=False),flush=True)
        except Exception:
            print(json.dumps({"error":"Reranker input or resource limit"}),flush=True)


if __name__=="__main__":
    try:
        main()
    except Exception:
        print('{"error":"Reranker setup failed"}',flush=True)
        sys.exit(2)
