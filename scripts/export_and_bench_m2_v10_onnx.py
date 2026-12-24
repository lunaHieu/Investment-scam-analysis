"""Export M2 v10 BamiBERT to ONNX, verify reference_io parity, benchmark CPU P50/P95/RAM, and report required slices."""
from __future__ import annotations

import csv
import json
import os
import re
import sys
import time
import tracemalloc
from pathlib import Path
from typing import Any

import numpy as np
import onnxruntime as ort
import torch
from transformers import AutoModelForSequenceClassification, PreTrainedTokenizerFast

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from eng01.mlops.evaluation import evaluate_predictions  # noqa: E402


_VI_DIACRITIC_RE = re.compile(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]")


def _head_tail_encode_np(
    tokenizer: PreTrainedTokenizerFast,
    text: str,
    *,
    max_length: int = 512,
    pad_to_max: bool = False,
) -> tuple[np.ndarray, np.ndarray]:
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
        input_ids = full + [pad_id] * pad_len
        attention_mask = [1] * len(full) + [0] * pad_len
    else:
        input_ids = full
        attention_mask = [1] * len(full)
    return (
        np.array([input_ids], dtype=np.int64),
        np.array([attention_mask], dtype=np.int64),
    )


def _apply_temp(logits: np.ndarray, temperature: float) -> float:
    diff = float(logits[0, 1] - logits[0, 0])
    scaled = float(np.clip(diff / temperature, -50.0, 50.0))
    return float(1.0 / (1.0 + np.exp(-scaled)))


def _slice_metrics(rows: list[dict[str, str]], probs: np.ndarray) -> dict[str, Any]:
    y = np.array([int(r["label"]) for r in rows], dtype=np.int64)
    m = evaluate_predictions(y, probs, threshold=0.50)
    pos = int((y == 1).sum())
    neg = int((y == 0).sum())
    return {
        "support": int(len(y)),
        "pos_support": pos,
        "neg_support": neg,
        "macro_f1": m["macro_f1"],
        "pr_auc": m["pr_auc"],
        "ece_10": m["ece_10"],
        "coverage": m["coverage"],
        "recall_at_0_58": float(((probs >= 0.58) & (y == 1)).sum() / pos) if pos else "UNDEFINED",
        "fpr_at_0_58": float(((probs >= 0.58) & (y == 0)).sum() / neg) if neg else "UNDEFINED",
        "fpr_at_0_80": float(((probs >= 0.80) & (y == 0)).sum() / neg) if neg else "UNDEFINED",
    }


def main() -> None:
    bundle_dir = Path("artifacts/ml_vi_v3/m2_bamibert_v10_selected")
    hf_dir = bundle_dir / "hf_model"
    onnx_dir = bundle_dir / "onnx"
    onnx_dir.mkdir(parents=True, exist_ok=True)
    onnx_path = onnx_dir / "model.onnx"

    cal = json.loads((bundle_dir / "calibrator.json").read_text(encoding="utf-8"))
    temp = float(cal["temperature"])
    ref_io = json.loads((bundle_dir / "reference_io.json").read_text(encoding="utf-8"))

    tokenizer = PreTrainedTokenizerFast(
        tokenizer_file=str(hf_dir / "tokenizer.json"),
        bos_token="<s>",
        eos_token="</s>",
        unk_token="<unk>",
        sep_token="</s>",
        cls_token="<s>",
        pad_token="<pad>",
    )

    if not onnx_path.exists():
        pt_model = AutoModelForSequenceClassification.from_pretrained(str(hf_dir), local_files_only=True)
        pt_model.eval()
        dummy_ids = torch.ones((1, 32), dtype=torch.long)
        dummy_mask = torch.ones((1, 32), dtype=torch.long)
        torch.onnx.export(
            pt_model,
            (dummy_ids, dummy_mask),
            str(onnx_path),
            input_names=["input_ids", "attention_mask"],
            output_names=["logits"],
            dynamic_axes={
                "input_ids": {0: "batch", 1: "seq"},
                "attention_mask": {0: "batch", 1: "seq"},
                "logits": {0: "batch"},
            },
            opset_version=17,
            dynamo=False,
        )

    sess_opts = ort.SessionOptions()
    sess_opts.intra_op_num_threads = os.cpu_count() or 4
    sess = ort.InferenceSession(str(onnx_path), sess_options=sess_opts, providers=["CPUExecutionProvider"])

    def predict_onnx(text: str, *, pad_to_max: bool = False) -> float:
        ids, mask = _head_tail_encode_np(tokenizer, text, max_length=512, pad_to_max=pad_to_max)
        logits = sess.run(["logits"], {"input_ids": ids, "attention_mask": mask})[0]
        return _apply_temp(logits, temp)

    # 1. Parity vs reference_io.json (pad_to_max=True matches Kaggle training/eval)
    ref_diffs = []
    for item in ref_io:
        p_onnx = predict_onnx(item["text"], pad_to_max=True)
        ref_diffs.append(abs(p_onnx - float(item["calibrated_score"])))
    max_ref_diff = float(max(ref_diffs))

    # 2. CPU latency & RAM benchmark on t_166_gold (10 warmup + 100 calls)
    with Path("data/processed/eng01_vi_gold_v1/t_166_gold.csv").open("r", encoding="utf-8-sig") as f:
        t166_rows = list(csv.DictReader(f))
    bench_texts = [r["text"] for r in t166_rows[:100]]

    for t in bench_texts[:10]:
        _ = predict_onnx(t, pad_to_max=False)

    tracemalloc.start()
    lat_dyn = []
    for t in bench_texts:
        t0 = time.perf_counter()
        _ = predict_onnx(t, pad_to_max=False)
        lat_dyn.append((time.perf_counter() - t0) * 1000.0)
    _, peak_dyn_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    lat_512 = []
    for t in bench_texts[:30]:
        t0 = time.perf_counter()
        _ = predict_onnx(t, pad_to_max=True)
        lat_512.append((time.perf_counter() - t0) * 1000.0)

    # 3. Required slices (vi_or_mixed & short_lt_15w) on t_166_gold & adv_48_gold
    gold_slices: dict[str, Any] = {}
    for gname in ("t_166_gold", "adv_48_gold"):
        with Path(f"data/processed/eng01_vi_gold_v1/{gname}.csv").open("r", encoding="utf-8-sig") as f:
            grows = list(csv.DictReader(f))
        probs = np.array([predict_onnx(r["text"], pad_to_max=True) for r in grows], dtype=np.float64)
        vi_idx = [
            i for i, r in enumerate(grows)
            if _VI_DIACRITIC_RE.search(r["text"].lower()) or "vi" in r.get("orig_sample_id", "").lower()
        ]
        s15_idx = [i for i, r in enumerate(grows) if len(r["text"].split()) < 15]
        gold_slices[gname] = {
            "overall": _slice_metrics(grows, probs),
            "vi_or_mixed": _slice_metrics([grows[i] for i in vi_idx], probs[vi_idx]) if vi_idx else {"support": 0},
            "short_lt_15w": _slice_metrics([grows[i] for i in s15_idx], probs[s15_idx]) if s15_idx else {"support": 0},
        }

    out = {
        "onnx_model_bytes": onnx_path.stat().st_size,
        "onnx_external_data_bytes": sum(p.stat().st_size for p in onnx_dir.glob("model.onnx*")) - onnx_path.stat().st_size,
        "reference_io_max_abs_diff": max_ref_diff,
        "cpu_benchmark_dynamic_seq_100_calls": {
            "p50_ms": float(np.percentile(lat_dyn, 50)),
            "p95_ms": float(np.percentile(lat_dyn, 95)),
            "mean_ms": float(np.mean(lat_dyn)),
            "traced_peak_mb": float(peak_dyn_bytes / (1024 * 1024)),
        },
        "cpu_benchmark_pad512_30_calls": {
            "p50_ms": float(np.percentile(lat_512, 50)),
            "p95_ms": float(np.percentile(lat_512, 95)),
            "mean_ms": float(np.mean(lat_512)),
        },
        "gold_slices": gold_slices,
    }
    Path("reports/local/ml-kaggle-v1/m2_v10_onnx_cpu_benchmark.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
