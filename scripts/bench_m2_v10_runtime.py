"""Benchmark M2 v10 BamiBERT on target runtime (PyTorch CUDA on g4dn.xlarge or CPU ONNX/PyTorch)."""
from __future__ import annotations

import argparse
import csv
import json
import os
import time
from pathlib import Path
from typing import Any

import numpy as np


def _load_tokenizer(hf_dir: Path) -> Any:
    from transformers import PreTrainedTokenizerFast

    return PreTrainedTokenizerFast(
        tokenizer_file=str(hf_dir / "tokenizer.json"),
        bos_token="<s>",
        eos_token="</s>",
        unk_token="<unk>",
        sep_token="</s>",
        cls_token="<s>",
        pad_token="<pad>",
    )


def _encode(tokenizer: Any, text: str, *, max_length: int = 512, pad_to_max: bool = False) -> tuple[np.ndarray, np.ndarray]:
    half = (max_length - 2) // 2
    cls_id = tokenizer.cls_token_id if tokenizer.cls_token_id is not None else 0
    sep_id = tokenizer.sep_token_id if tokenizer.sep_token_id is not None else 2
    pad_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 1

    ids = tokenizer.encode(text, add_special_tokens=False)
    if len(ids) > max_length - 2:
        ids = ids[:half] + ids[-(max_length - 2 - half) :]
    full = [cls_id] + ids + [sep_id]
    if pad_to_max and len(full) < max_length:
        pad_len = max_length - len(full)
        mask = [1] * len(full) + [0] * pad_len
        full = full + [pad_id] * pad_len
    else:
        mask = [1] * len(full)
    return np.array([full], dtype=np.int64), np.array([mask], dtype=np.int64)


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark M2 v10 on GPU (g4dn.xlarge) or CPU.")
    parser.add_argument("--bundle-dir", type=Path, default=Path("artifacts/ml_vi_v3/m2_bamibert_v10_selected"))
    parser.add_argument("--gold-csv", type=Path, default=Path("data/processed/eng01_vi_gold_v1/t_166_gold.csv"))
    parser.add_argument("--backend", choices=("pt", "onnx"), default="pt")
    parser.add_argument("--device", choices=("auto", "cuda", "cpu"), default="auto")
    parser.add_argument("--calls", type=int, default=100)
    parser.add_argument("--pad-to-max", action="store_true")
    parser.add_argument("--out", type=Path, default=Path("reports/local/ml-kaggle-v1/m2_v10_target_runtime_bench.json"))
    args = parser.parse_args()

    hf_dir = args.bundle_dir / "hf_model"
    cal = json.loads((args.bundle_dir / "calibrator.json").read_text(encoding="utf-8"))
    temp = float(cal["temperature"])
    ref_io = json.loads((args.bundle_dir / "reference_io.json").read_text(encoding="utf-8"))
    tok = _load_tokenizer(hf_dir)

    with args.gold_csv.open("r", encoding="utf-8-sig") as f:
        texts = [r["text"] for r in csv.DictReader(f)][: max(1, args.calls)]

    vram_peak_mb: float | None = None
    if args.backend == "pt":
        import torch
        from transformers import AutoModelForSequenceClassification

        dev_name = ("cuda" if torch.cuda.is_available() else "cpu") if args.device == "auto" else args.device
        device = torch.device(dev_name)
        model = AutoModelForSequenceClassification.from_pretrained(str(hf_dir), local_files_only=True).to(device)
        model.eval()
        if device.type == "cuda":
            torch.cuda.reset_peak_memory_stats(device)

        def score_one(txt: str, pad: bool) -> float:
            ids_np, mask_np = _encode(tok, txt, pad_to_max=pad)
            with torch.no_grad():
                logits = model(
                    input_ids=torch.from_numpy(ids_np).to(device),
                    attention_mask=torch.from_numpy(mask_np).to(device),
                ).logits
                if device.type == "cuda":
                    torch.cuda.synchronize(device)
                diff = float((logits[0, 1] - logits[0, 0]).detach().cpu().item())
            return float(1.0 / (1.0 + np.exp(-np.clip(diff / temp, -50.0, 50.0))))

        runtime_label = f"pytorch:{dev_name}"
    else:
        import onnxruntime as ort

        onnx_path = args.bundle_dir / "onnx" / "model.onnx"
        use_cuda = (args.device == "cuda") or (args.device == "auto" and "CUDAExecutionProvider" in ort.get_available_providers())
        providers = ["CUDAExecutionProvider", "CPUExecutionProvider"] if use_cuda else ["CPUExecutionProvider"]
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = os.cpu_count() or 4
        sess = ort.InferenceSession(str(onnx_path), sess_options=opts, providers=providers)

        def score_one(txt: str, pad: bool) -> float:
            ids_np, mask_np = _encode(tok, txt, pad_to_max=pad)
            logits = sess.run(["logits"], {"input_ids": ids_np, "attention_mask": mask_np})[0]
            diff = float(logits[0, 1] - logits[0, 0])
            return float(1.0 / (1.0 + np.exp(-np.clip(diff / temp, -50.0, 50.0))))

        runtime_label = f"onnx:{sess.get_providers()[0]}"

    ref_diffs = [abs(score_one(item["text"], True) - float(item["calibrated_score"])) for item in ref_io]
    for txt in texts[: min(10, len(texts))]:
        _ = score_one(txt, args.pad_to_max)

    lats: list[float] = []
    for txt in texts:
        t0 = time.perf_counter()
        _ = score_one(txt, args.pad_to_max)
        lats.append((time.perf_counter() - t0) * 1000.0)

    if args.backend == "pt" and runtime_label.endswith("cuda"):
        import torch
        vram_peak_mb = float(torch.cuda.max_memory_allocated() / (1024 * 1024))

    result = {
        "runtime": runtime_label,
        "pad_to_max": args.pad_to_max,
        "calls": len(lats),
        "reference_io_max_abs_diff": float(max(ref_diffs)),
        "p50_ms": float(np.percentile(lats, 50)),
        "p95_ms": float(np.percentile(lats, 95)),
        "mean_ms": float(np.mean(lats)),
        "vram_peak_mb": vram_peak_mb,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
