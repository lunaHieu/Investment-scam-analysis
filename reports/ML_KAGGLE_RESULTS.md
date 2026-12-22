# ENG01 ML Kaggle v1 — Experiment & Evaluation Results

**Execution Mode:** `KAGGLE_NOTEBOOK_RUN` (Kaggle private run `https://www.kaggle.com/code/lunahieuu/notebook44641254a8?scriptVersionId=384080124`, Version 2, 131.8s CPU, dataset `https://www.kaggle.com/datasets/lunahieuu/eng01-ml-kaggle-v1`) + matching local verification (`local_Windows_AMD64`).
**Environment Note:** Kaggle container ran `Python 3.13.18`, `scikit-learn 1.6.1`, `numpy 2.1.3` (`Linux-6.18.55+-x86_64-with-glibc2.39`); backend `.venv` runs `Python 3.13.2`, `scikit-learn 1.10.0`, `numpy 2.5.5`. No `!pip install -U` was executed.
**Acceptance Policy Status:** `PENDING_ACCEPTANCE_POLICY` (overall candidate status: `EXPERIMENT_ONLY`).

## 1. Protocol & Model Selection (Validation + Calibration)
- 6 locked M1 candidates (TF-IDF word + char_wb + LogisticRegression) × 3 calibrators (`raw`, `sigmoid`, `isotonic` fit strictly on `calibration`, n=1,709).
- Selected on `validation` (n=2,561) by lowest post-calibration log-loss: **`m1_c2_balanced_c05` + `sigmoid`** (`eng01-m1-m1_c2_balanced_c05-v1`, `eng01-cal-sigmoid-v1`).
- Top validation trials:
  - `m1_c2_balanced_c05` + `sigmoid`: log_loss=0.3660, brier=0.1230, ece_10=0.0485, macro_f1=0.7807, pr_auc=0.9368
  - `m1_c4_unweighted_c1` + `sigmoid`: log_loss=0.3660, brier=0.1226, ece_10=0.0393, macro_f1=0.7868, pr_auc=0.9370
  - `m1_c1_balanced_c1` + `sigmoid`: log_loss=0.3665, brier=0.1226, ece_10=0.0389, macro_f1=0.7884, pr_auc=0.9373
- Determinism: `LogisticRegression(solver='lbfgs')` is deterministic (`max_abs_diff = 0.0` across seeds 17, 42, 2026); uncertainty is estimated via grouped bootstrap (`B=500` over `component_id`).

## 2. Final Test Results (n=2,559, 2,502 components)
- **Macro-F1 (@0.50):** `0.7838` (95% CI `[0.7656, 0.7997]`)
- **PR-AUC (AP):** `0.9352` (95% CI `[0.9256, 0.9440]`)
- **FPR (@0.50):** `0.2306` (95% CI `[0.2053, 0.2567]`) — **FP=243, FN=297**
- **Calibration:** Brier=`0.1246` (95% CI `[0.1168, 0.1324]`), Log-loss=`0.3704`, ECE-10=`0.0422`
- **Abstention (`[0.42, 0.58]`):** Coverage=`0.8460` (2,165/2,559 decided; 394 abstained), Selective Risk Error=`0.1580`

## 3. Slice Breakdown & Qualitative Probes
| Slice | Support | Macro-F1 | PR-AUC | FPR | Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| `crypto_v7` (`is_synthetic=True`) | 1,479 | 0.7836 | 0.9049 | 0.1885 | 0.1263 |
| `mendeley_v2` (`is_synthetic=False`) | 1,080 | 0.7639 | 0.9564 | 0.3195 | 0.1223 |
| `short_lt_15w` | 432 | 0.5417 | 0.6267 | 0.4554 | 0.2653 |
| `medium_15_60w` | 1,903 | 0.8147 | 0.9588 | 0.2017 | 0.1033 |
| `long_gt_60w` | 224 | 0.9630 | 0.9818 | 0.0227 | 0.0347 |
| `vi_or_mixed` / `url_only_like` | 0 / 0 | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` | `NOT_EVALUATED` |

Qualitative probes (non-benchmark):
- Negation (`"We do not guarantee profits or zero risk..."`): calibrated score **0.9133** (bag-of-ngrams fails negation).
- Legitimate loan/fee (`"Bank personal loan APR 8.5%..."`): calibrated score **0.6379** (false positive).
- Long benign prefix + end risk cue: calibrated score **0.4457** (abstained).

## 4. Latency, Memory, M2 & Fusion Status
- **Local CPU (`local_Windows_AMD64`):** 20 warm-up + 200 single calls: P50=`5.50 ms`, P95=`11.38 ms`, batch-200=`53.12 ms`, traced peak=`0.90 MB`. (Not a Kaggle GPU measurement or production SLA.)
- **Vietnamese Phase 2 (`M1-VI` on `eng01_vi_experiment_v1`, n_train=63, n_test=25, `EXPERIMENT_ONLY`):** `m1_c1_balanced_c1` + `raw` (portable JSON+NPZ): Macro-F1=`0.6305`, PR-AUC=`0.6836`, FPR@0.50=`0.2857`, Brier=`0.2303`, ECE-10=`0.0750`, Coverage=`0.2800`, CPU P95=`3.23 ms`.
- **Vietnamese Phase 3 (`M2` `Qualcomm-AI-Research/BamiBERT` on Kaggle GPU T4 x2):**
  - On `eng01_vi_experiment_v1` (n_train=63, Version 5 / `run/385991521`, 129.1s): `m2_bamibert_ht512_lr3e5` + `raw` (`T=1.0`), Test (`n=25`) Macro-F1=`0.5484`, PR-AUC=`0.5152`, FPR@0.50=`0.3571`, Brier=`0.2755`, ECE-10=`0.1525`.
  - On `eng01_vi_experiment_v2` (n_train=441, n_test=159, Version 6 / `run/386022346`, 514.7s): `m2_bamibert_ht512_lr3e5` + `temperature_scaling` (`T=1.7416`), Test (`n=159`) Macro-F1=`0.9103`, PR-AUC=`0.9650`, FPR@0.50=`0.0820`, FPR@0.58=`0.0820` (Recall=`0.9730`), FPR@0.80=`0.0656`, Brier=`0.0550`, ECE-10=`0.0664`.
  - On `eng01_vi_experiment_v3` (Version 10 / `run/386348759`, 572.1s, `label_smoothing=0.05` + closure fix): selected **`m2_bamibert_ht512_lr2e5`** + `temperature_scaling` (`T=1.0`, integration candidate, **default OFF**). Full bundle (`model.safetensors` `411.83 MB`, `onnx/model.onnx` `412.09 MB`, `tokenizer.json`, `calibrator.json`, `manifest.json` SHA-256 verified) exported to `artifacts/ml_vi_v3/m2_bamibert_v10_selected/` with ONNX vs GPU `reference_io.json` `max_abs_diff = 1.647e-06`. Local CPU ONNX (`CPUExecutionProvider`): dynamic-seq `P50 = 46.55 ms`, **`P95 = 124.75 ms`** (exceeds `50.0 ms` CPU limit; pad-512 `P95 = 884.37 ms`), process RSS `451.0 MB` (peak `508.8 MB`). On `t_166_gold` (`n=166`, exact-match leak=0): Macro-F1=`0.9276`, PR-AUC=`0.9830`, Recall@0.58=`0.7895`, FPR@0.58=`0.0078`, FPR@0.80=`0.0000`, ECE-10=`0.0351`, Coverage=`0.9940`; `vi_or_mixed` (`n=107`): Macro-F1=`0.9138`, ECE-10=`0.0640`; `short_lt_15w` (`n=3`, `0+/3-`): `Macro-F1`/`Recall` `UNDEFINED` (needs short-sample expansion). On `adv_48_gold` (`n=48`, exact-match leak=0, `vi_or_mixed` `n=48`, `short_lt_15w` `n=0`): Macro-F1=`0.9775`, PR-AUC=`1.0000`, Recall@0.58=`0.9444`, FPR@0.58=`0.0000`, FPR@0.80=`0.0000` (95% one-sided upper bound ~9.5%), ECE-10=`0.0350`, Coverage=`0.9792`. See [VI_ANNOTATION_AUDIT.md](file:///e:/nckh2026-2027/Investment-scam-analysis/reports/VI_ANNOTATION_AUDIT.md) for per-slice breakdown.
  - Lightweight CPU alternative (`M1-VI v3`, `m1_c3_balanced_c2` + `sigmoid`, `artifacts/ml_vi_v3/m1_vi_v3_selected`): CPU P50=`1.745 ms`, P95=`3.546 ms`, peak=`0.106 MB`, but remains `EXPERIMENT_ONLY` (`Recall@0.58=0.7368 < 0.75` on `t_166_gold`; `FPR@0.80=0.0667` and `ECE=0.0816` on `adv_48_gold`).
- **Fusion:** `F0_SINGLE_BRANCH_DEFAULT_F1_DEFERRED` (`EXPERIMENT_ONLY`; M2 v10 selected as integration candidate with default OFF pending M2 runtime packaging/CPU latency check, slice reporting for `vi_or_mixed` & `short_lt_15w`, and selective CORE compatibility verification).
