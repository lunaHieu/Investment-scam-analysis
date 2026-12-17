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
- **M2 Encoder:** `DEFERRED` (corpus is English/ASCII, no Vietnamese/multilingual gold data, no remote Kaggle GPU session, `torch`/`transformers` not in `mlops.lock.txt`).
- **Fusion:** `F0_SINGLE_BRANCH_DEFAULT_F1_DEFERRED` (`BLOCKED_FUSION_POLICY`: only 1 branch evaluated).
