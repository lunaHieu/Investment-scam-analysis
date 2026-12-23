"""Fetch only approved immutable BGE-M3 files; no executable hub code."""
import argparse,hashlib,json,os,urllib.request
from pathlib import Path
REVISION="5617a9f61b028005a4858fdac845db406aefb181"
WEIGHT_SHA="b5e0ce3470abf5ef3831aa1bd5553b486803e83251590ab7ff35a117cf6aad38"
NAMES=("config.json","modules.json","sentence_bert_config.json","config_sentence_transformers.json",
       "tokenizer.json","tokenizer_config.json","special_tokens_map.json","sentencepiece.bpe.model",
       "1_Pooling/config.json","pytorch_model.bin")

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("destination",type=Path);args=ap.parse_args()
    root=args.destination.resolve();root.mkdir(parents=True,exist_ok=True)
    pinned=json.loads((Path(__file__).resolve().parents[1]/"requirements/embedding-b04-model.json").read_text(encoding="utf8"))
    if pinned["revision"]!=REVISION or set(pinned["files"])!=set(NAMES):raise ValueError("Invalid approved inventory")
    api="https://huggingface.co/api/models/BAAI/bge-m3/revision/"+REVISION+"?blobs=true"
    with urllib.request.urlopen(api,timeout=60) as r:metadata=json.load(r)
    if metadata["sha"]!=REVISION:raise ValueError("Revision changed")
    rows={r["rfilename"]:r for r in metadata["siblings"] if r["rfilename"] in NAMES}
    if set(rows)!=set(NAMES) or sum(r["size"] for r in rows.values())>3*1024**3:raise ValueError("Unexpected model inventory")
    if rows["pytorch_model.bin"]["lfs"]["sha256"]!=WEIGHT_SHA:raise ValueError("Unexpected weights")
    proof={}
    for name in NAMES:
        row=rows[name];path=root/name;path.parent.mkdir(parents=True,exist_ok=True)
        if not path.exists():
            temp=path.with_suffix(path.suffix+".partial")
            with urllib.request.urlopen("https://huggingface.co/BAAI/bge-m3/resolve/"+REVISION+"/"+name,timeout=120) as source,temp.open("wb") as target:
                total=0
                while block:=source.read(1024*1024):
                    total+=len(block)
                    if total>row["size"]:raise ValueError("Model file exceeded pinned size")
                    target.write(block)
                    if total%(128*1024**2)==0:print(name,total,flush=True)
            if temp.stat().st_size!=row["size"]:raise ValueError("Truncated model download")
            temp.replace(path)
        sha=hashlib.sha256();git=hashlib.sha1(b"blob "+str(path.stat().st_size).encode()+b"\0")
        with path.open("rb") as f:
            while block:=f.read(1024*1024):sha.update(block);git.update(block)
        if row.get("lfs"):
            if sha.hexdigest()!=row["lfs"]["sha256"]:raise ValueError("Model SHA256 mismatch")
        elif git.hexdigest()!=row["blobId"]:raise ValueError("Config Git-blob mismatch")
        proof[name]={"bytes":path.stat().st_size,"sha256":sha.hexdigest()}
        if proof[name]!=pinned["files"][name]:raise ValueError("Artifact differs from source-pinned inventory")
        print(name,"verified",flush=True)
    (root/"approved-files.json").write_text(json.dumps({"revision":REVISION,"files":proof},indent=2)+"\n",encoding="utf8")

if __name__=="__main__":main()
