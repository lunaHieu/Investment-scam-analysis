"""Train, temperature-scale, lock, and evaluate M2 BamiBERT encoder on Kaggle GPU (ADR-001/004)."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import sys
import time
from pathlib import Path
from typing import Any

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

import numpy as np

from eng01.contracts import ModelManifest
from eng01.mlops.evaluation import evaluate_predictions, grouped_bootstrap_ci
from eng01.mlops.training import extract_text_features_and_labels, load_partition_rows


def _load_tokenizer_compat(ckpt: str) -> Any:
    """Load HF tokenizer, working around transformers 5.20.2 XLMRobertaTokenizer dict-vocab TypeError."""
    from transformers import AutoTokenizer, PreTrainedTokenizerFast

    try:
        return AutoTokenizer.from_pretrained(ckpt, use_fast=True)
    except TypeError:
        from huggingface_hub import hf_hub_download

        try:
            tok_json = hf_hub_download(ckpt, "tokenizer.json")
            return PreTrainedTokenizerFast(
                tokenizer_file=tok_json,
                bos_token="<s>",
                eos_token="</s>",
                unk_token="<unk>",
                sep_token="</s>",
                cls_token="<s>",
                pad_token="<pad>",
            )
        except Exception:
            import tokenizers.models as tok_models

            orig_unigram = tok_models.Unigram

            def _compat_unigram(*args: Any, **kwargs: Any) -> Any:
                vocab = kwargs.get("vocab")
                if isinstance(vocab, dict):
                    kwargs["vocab"] = [
                        (tok, -float(idx))
                        for idx, (tok, _) in enumerate(sorted(vocab.items(), key=lambda kv: kv[1]))
                    ]
                return orig_unigram(*args, **kwargs)

            tok_models.Unigram = _compat_unigram
            try:
                return AutoTokenizer.from_pretrained(ckpt, use_fast=False)
            finally:
                tok_models.Unigram = orig_unigram


def head_tail_encode(tokenizer: Any, texts: list[str], max_length: int = 512) -> dict[str, Any]:
    """Preserve both head and tail tokens so end-of-message risk cues are not truncated."""
    half = (max_length - 2) // 2
    cls_id = (
        tokenizer.cls_token_id
        if tokenizer.cls_token_id is not None
        else (getattr(tokenizer, "bos_token_id", None) if getattr(tokenizer, "bos_token_id", None) is not None else 0)
    )
    sep_id = (
        tokenizer.sep_token_id
        if tokenizer.sep_token_id is not None
        else (getattr(tokenizer, "eos_token_id", None) if getattr(tokenizer, "eos_token_id", None) is not None else 2)
    )
    pad_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 1

    input_ids_list: list[list[int]] = []
    attention_masks: list[list[int]] = []
    for text in texts:
        ids = tokenizer.encode(text, add_special_tokens=False)
        if len(ids) > max_length - 2:
            ids = ids[:half] + ids[-(max_length - 2 - half) :]
        full = [cls_id] + ids + [sep_id]
        pad_len = max_length - len(full)
        input_ids_list.append(full + [pad_id] * pad_len)
        attention_masks.append([1] * len(full) + [0] * pad_len)
    return {"input_ids": input_ids_list, "attention_mask": attention_masks}


def fit_temperature_scaler(logits_pos_diff: np.ndarray, labels: np.ndarray) -> float:
    """Fit scalar temperature T >= 1.0 on calibration logits (logit_1 - logit_0) via NLL minimization."""
    from scipy.optimize import minimize_scalar

    def nll(temp: float) -> float:
        scaled = logits_pos_diff / temp
        # Numerically stable binary cross-entropy
        loss = np.logaddexp(0.0, scaled) - labels * scaled
        return float(np.mean(loss))

    res = minimize_scalar(nll, bounds=(1.0, 10.0), method="bounded")
    return float(res.x)


def apply_temperature(logits_pos_diff: np.ndarray, temperature: float) -> np.ndarray:
    scaled = np.clip(logits_pos_diff / temperature, -50.0, 50.0)
    return 1.0 / (1.0 + np.exp(-scaled))


def _sha256_dir(folder: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(folder.rglob("*")):
        if p.is_file():
            h.update(p.relative_to(folder).as_posix().encode("utf-8"))
            h.update(p.read_bytes())
    return h.hexdigest()


def run_m2_experiment(
    *,
    data_dir: Path,
    manifest_dir: Path,
    candidates_path: Path,
    policy_path: Path,
    artifact_dir: Path,
    report_dir: Path,
    gold_dir: Path | None = None,
) -> dict[str, Any]:
    import torch
    from torch.utils.data import DataLoader, TensorDataset
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
    if len(candidates) > 2:
        raise ValueError(f"Task 4 caps M2 candidates at 2, got {len(candidates)}")
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    data_manifest = json.loads((manifest_dir / f"{data_dir.name}_manifest.json").read_text(encoding="utf-8"))

    train_rows = load_partition_rows(data_dir, "train")
    val_rows = load_partition_rows(data_dir, "validation")
    cal_rows = load_partition_rows(data_dir, "calibration")
    test_rows = load_partition_rows(data_dir, "test")

    x_train, y_train = extract_text_features_and_labels(train_rows, expected_partition="train")
    x_val, y_val = extract_text_features_and_labels(val_rows, expected_partition="validation")
    x_cal, y_cal = extract_text_features_and_labels(cal_rows, expected_partition="calibration")
    x_test, y_test = extract_text_features_and_labels(test_rows, expected_partition="test")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    trials: list[dict[str, Any]] = []
    trained_artifacts: dict[str, dict[str, Any]] = {}

    for cfg in candidates:
        seed = int(cfg["seed"])
        torch.manual_seed(seed)
        np.random.seed(seed)

        ckpt = cfg["checkpoint"]
        max_len = int(cfg["max_length"])
        tokenizer = _load_tokenizer_compat(ckpt)
        model = AutoModelForSequenceClassification.from_pretrained(ckpt, num_labels=2).to(device)

        enc_tr = head_tail_encode(tokenizer, x_train, max_length=max_len)
        ds_tr = TensorDataset(
            torch.tensor(enc_tr["input_ids"], dtype=torch.long),
            torch.tensor(enc_tr["attention_mask"], dtype=torch.long),
            torch.tensor(y_train, dtype=torch.long),
        )
        loader_tr = DataLoader(ds_tr, batch_size=int(cfg["batch_size"]), shuffle=True)
        opt = torch.optim.AdamW(model.parameters(), lr=float(cfg["learning_rate"]), weight_decay=float(cfg["weight_decay"]))
        loss_fn = torch.nn.CrossEntropyLoss(label_smoothing=0.05)

        model.train()
        t_start = time.perf_counter()
        for _ in range(int(cfg["epochs"])):
            for ids, mask, lbls in loader_tr:
                opt.zero_grad()
                out = model(input_ids=ids.to(device), attention_mask=mask.to(device))
                loss = loss_fn(out.logits, lbls.to(device))
                loss.backward()
                opt.step()
        train_sec = time.perf_counter() - t_start

        def predict_logits_diff(
            texts: list[str],
            _model: Any = model,
            _tok: Any = tokenizer,
            _max_len: int = max_len,
        ) -> np.ndarray:
            _model.eval()
            enc = head_tail_encode(_tok, texts, max_length=_max_len)
            ds = TensorDataset(
                torch.tensor(enc["input_ids"], dtype=torch.long),
                torch.tensor(enc["attention_mask"], dtype=torch.long),
            )
            dl = DataLoader(ds, batch_size=16, shuffle=False)
            diffs: list[np.ndarray] = []
            with torch.no_grad():
                for ids, mask in dl:
                    logits = _model(input_ids=ids.to(device), attention_mask=mask.to(device)).logits
                    diffs.append((logits[:, 1] - logits[:, 0]).detach().cpu().numpy())
            return np.concatenate(diffs, axis=0).astype(np.float64)

        cal_logits = predict_logits_diff(x_cal)
        val_logits = predict_logits_diff(x_val)

        # Compare raw (T=1.0) vs temperature scaling on calibration split
        temp = fit_temperature_scaler(cal_logits, y_cal)
        for cal_name, t_val in [("raw", 1.0), ("temperature_scaling", temp)]:
            val_probs = apply_temperature(val_logits, t_val)
            m = evaluate_predictions(y_val, val_probs, threshold=0.50)
            trials.append({
                "candidate_id": cfg["candidate_id"],
                "calibration_method": cal_name,
                "temperature": t_val,
                "train_seconds": train_sec,
                "validation_metrics": m,
            })

        trained_artifacts[cfg["candidate_id"]] = {
            "cfg": cfg,
            "model": model,
            "tokenizer": tokenizer,
            "predict_logits_diff": predict_logits_diff,
            "temperature": temp,
        }

    best = min(trials, key=lambda t: (t["validation_metrics"]["log_loss"], t["validation_metrics"]["brier"]))
    win_cid = best["candidate_id"]
    win_cal = best["calibration_method"]
    win_temp = float(best["temperature"])
    win_art = trained_artifacts[win_cid]

    # Lock & export M2 bundle
    bundle_dir = artifact_dir / "m2_bamibert_selected"
    model_dir = bundle_dir / "hf_model"
    model_dir.mkdir(parents=True, exist_ok=True)
    win_art["model"].save_pretrained(model_dir)
    win_art["tokenizer"].save_pretrained(model_dir)
    cal_path = bundle_dir / "calibrator.json"
    cal_path.write_text(
        json.dumps({"method": win_cal, "temperature": win_temp, "fit_split": "calibration"}, indent=2) + "\n",
        encoding="utf-8",
    )
    manifest = ModelManifest(
        model_version=f"eng01-m2-{win_cid}-v1",
        calibration_version=f"eng01-cal-{win_cal}-v1",
        data_manifest_id=data_manifest["data_manifest_id"],
        split_manifest_id=data_manifest["split_manifest_id"],
        model_sha256=_sha256_dir(model_dir),
        calibrator_sha256=hashlib.sha256(cal_path.read_bytes()).hexdigest(),
        calibration_fit_split="calibration",
        supported_profiles=("TEXT", "TEXT_URL"),
        positive_label_meaning="Vietnamese investment-risk signal (EXPERIMENT_ONLY)",
    )
    (bundle_dir / "manifest.json").write_text(
        json.dumps(manifest.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Evaluate on test once
    test_logits = win_art["predict_logits_diff"](x_test)
    test_probs = apply_temperature(test_logits, win_temp)
    test_overall = evaluate_predictions(y_test, test_probs, threshold=0.50)
    test_ci = grouped_bootstrap_ci(y_test, test_probs, [r["component_id"] for r in test_rows], n_resamples=300)

    by_slice = {}
    for sname in sorted({r["slice_name"] for r in test_rows}):
        idxs = [i for i, r in enumerate(test_rows) if r["slice_name"] == sname]
        by_slice[sname] = evaluate_predictions(y_test[idxs], test_probs[idxs], threshold=0.50)

    gold_eval: dict[str, Any] = {}
    if gold_dir is not None and gold_dir.exists():
        for gpath in sorted(gold_dir.glob("*.csv")):
            with gpath.open("r", encoding="utf-8-sig") as f:
                grows = [r for r in csv.DictReader(f) if r.get("label", "").strip() in ("0", "1")]
            if not grows:
                continue
            gx = [r["text"] for r in grows]
            gy = np.array([int(r["label"].strip()) for r in grows], dtype=np.int64)
            gp = apply_temperature(win_art["predict_logits_diff"](gx), win_temp)
            g_metrics = evaluate_predictions(gy, gp, threshold=0.50)
            pos_n = int((gy == 1).sum())
            neg_n = int((gy == 0).sum())
            gold_eval[gpath.stem] = {
                **g_metrics,
                "recall_at_0_58": float(((gp >= 0.58) & (gy == 1)).sum() / pos_n) if pos_n else 0.0,
                "fpr_at_0_58": float(((gp >= 0.58) & (gy == 0)).sum() / neg_n) if neg_n else 0.0,
                "fpr_at_0_80": float(((gp >= 0.80) & (gy == 0)).sum() / neg_n) if neg_n else 0.0,
                "coverage_outside_0_42_0_58": float(((gp < 0.42) | (gp > 0.58)).sum() / len(gy)),
            }

    # Reference parity samples
    val_probs_ref = apply_temperature(win_art["predict_logits_diff"](x_val[:10]), win_temp)
    (bundle_dir / "reference_io.json").write_text(
        json.dumps(
            [{"sample_id": r["sample_id"], "text": r["text"], "calibrated_score": float(p)} for r, p in zip(val_rows[:10], val_probs_ref)],
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    report_dir.mkdir(parents=True, exist_ok=True)
    out = {
        "environment": {
            "python_version": platform.python_version(),
            "torch_version": torch.__version__,
            "device": str(device),
        },
        "selected": {"candidate_id": win_cid, "calibration_method": win_cal, "temperature": win_temp},
        "validation_trials": trials,
        "test_overall": test_overall,
        "test_ci95": test_ci,
        "by_slice": by_slice,
        "gold_eval": gold_eval,
        "policy_id": policy["policy_id"],
    }
    (report_dir / "m2_bamibert_eval_results.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and evaluate M2 BamiBERT encoder.")
    parser.add_argument("--data-dir", type=Path, default=Path("data/processed/eng01_vi_experiment_v1"))
    parser.add_argument("--manifest-dir", type=Path, default=Path("data/manifests"))
    parser.add_argument("--candidates", type=Path, default=Path("experiments/ml_kaggle_v1/m2_candidates.json"))
    parser.add_argument("--policy", type=Path, default=Path("experiments/ml_kaggle_v1/acceptance_policy.json"))
    parser.add_argument("--artifact-dir", type=Path, default=Path("artifacts/ml_vi_v1"))
    parser.add_argument("--report-dir", type=Path, default=Path("reports/local/ml-kaggle-v1"))
    parser.add_argument("--gold-dir", type=Path, default=None)
    args = parser.parse_args()

    res = run_m2_experiment(
        data_dir=args.data_dir,
        manifest_dir=args.manifest_dir,
        candidates_path=args.candidates,
        policy_path=args.policy,
        artifact_dir=args.artifact_dir,
        report_dir=args.report_dir,
        gold_dir=args.gold_dir,
    )
    print(json.dumps(res["selected"], indent=2))
    print(json.dumps({k: res["test_overall"][k] for k in ("support", "macro_f1", "pr_auc", "fpr", "brier", "ece_10", "coverage")}, indent=2))


if __name__ == "__main__":
    main()
