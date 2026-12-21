"""Acquire verified open-license Vietnamese datasets (CC BY 4.0 / CC BY-NC 4.0) into data/raw/vi_open_sources."""
from __future__ import annotations

import hashlib
import json
import urllib.request
from pathlib import Path

SOURCES = {
    "vietnamese_sms_full.csv": (
        "https://huggingface.co/datasets/trannguyenthaituan/vietnamese_sms_dataset/resolve/a90e2bd7e8df2376939658075ba8094dcee488ad/full_dataset.csv",
        "CC BY 4.0",
    ),
    "vnphish_train.jsonl": (
        "https://huggingface.co/datasets/wikiepeidia/vnphish-dataset/resolve/06412ab3d6104d70eca6a692526ca57ec113a3f3/data/train.jsonl",
        "CC BY-NC 4.0",
    ),
    "vnphish_val.jsonl": (
        "https://huggingface.co/datasets/wikiepeidia/vnphish-dataset/resolve/06412ab3d6104d70eca6a692526ca57ec113a3f3/data/validation.jsonl",
        "CC BY-NC 4.0",
    ),
    "vnphish_test.jsonl": (
        "https://huggingface.co/datasets/wikiepeidia/vnphish-dataset/resolve/06412ab3d6104d70eca6a692526ca57ec113a3f3/data/test.jsonl",
        "CC BY-NC 4.0",
    ),
}


def main() -> None:
    out_dir = Path("data/raw/vi_open_sources")
    out_dir.mkdir(parents=True, exist_ok=True)
    hashes: dict[str, dict] = {}
    for fname, (url, lic) in SOURCES.items():
        dst = out_dir / fname
        if not dst.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "ENG01-Research/0.1"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
            dst.write_bytes(data)
        else:
            data = dst.read_bytes()
        hashes[fname] = {
            "url": url,
            "license": lic,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
    manifest_path = Path("data/manifests/vi_open_sources_acquisition.json")
    manifest_path.write_text(json.dumps(hashes, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(hashes, indent=2))


if __name__ == "__main__":
    main()
