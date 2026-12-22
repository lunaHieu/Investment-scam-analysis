# ENG01 Vietnamese Annotation Audit, Leakage Check & Model Evaluation

**Policy tham chiếu:** `experiments/ml_kaggle_v1/acceptance_policy.json` (`max_fpr_at_warning_0_58=0.10`, `max_fpr_at_high_0_80=0.03`, `min_recall_at_warning_0_58=0.75`, `min_coverage_outside_0_42_0_58=0.70`, `max_ece_10=0.05`)

---

## 1. Kiểm toán rò rỉ dữ liệu (Data Leakage Audit) trên 2-Human Gold

Kiểm tra trùng lặp văn bản chuẩn hóa (`lower` + collapse whitespace + SHA-256) với `data/processed/eng01_vi_experiment_v2` và `eng01_vi_experiment_v3`:

| Tập Gold (2 người thật) | Số mẫu | `kappa` IAA | Trùng `train/val/cal` | Trạng thái Benchmark |
| :--- | ---: | ---: | ---: | :--- |
| `t_166_gold` (`T_166_gold_adjudicated.csv`) | 166 (`38+/128-`) | `0.9666` | **0** | **VALID_CLEAN_BENCHMARK (0% leak)** |
| `adv_48_gold` (`adv_48_gold.csv`) | 48 (`18+/30-`) | `1.0000` | **0** | **VALID_CLEAN_ADVERSARIAL (0% leak)** |
| `vi_36_gold` (`VI_36_gold_adjudicated.csv`) | 36 (`14+/22-`) | `0.9436` | **23/36** (v2) | **EXCLUDED_LEAKED (loại khỏi nghiệm thu tổng)** |

---

## 2. Đối chiếu các phiên bản trên 2 tập sạch `0%` leak (`t_166_gold` & `adv_48_gold`)

- **M1-VI v2:** `artifacts/ml_vi_v2/m1_vi_v2_selected` (train trên `v2`)
- **M1-VI v3:** `m1_c3_balanced_c2` + `sigmoid` (train trên `eng01_vi_experiment_v3`)
- **M2 BamiBERT v8:** `scriptVersionId=386255680` (train trên `v2` + `label_smoothing=0.05`)
- **M2 BamiBERT v10 (đã sửa closure bug + train trên `v3`):** `scriptVersionId=386348759`, `m2_bamibert_ht512_lr2e5` + `temperature_scaling T=1.0`, `reports/local/ml-kaggle-v1/kaggle-m2-386348759/m2_bamibert_eval_results.json`

| Model & Tập sạch | Macro-F1 (@0.50) | Recall (@0.58) | FPR (@0.58) | FPR (@0.80) | ECE-10 | Coverage (abstained) | Đạt Policy (5 tiêu chí chất lượng) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `M1-VI v2` trên `t_166_gold` | `0.8995` | `0.8158` | `0.0469` | `0.0156` | — | `0.9699` | `EXPERIMENT_ONLY` |
| `M1-VI v3` trên `t_166_gold` | `0.9095` | `0.7368` | `0.0156` | `0.0000` | `0.0472` | `0.9759` | `Recall@0.58` sát dưới `0.75` |
| **`M2 BamiBERT v10` trên `t_166_gold`** | **`0.9276`** (`FP=1, FN=7`) | **`0.7895`** | **`0.0078`** (`FP=1`) | **`0.0000`** (`FP=0`) | **`0.0351`** | **`0.9940`** (`1`) | **PASS 5/5** |
| `M1-VI v2` trên `adv_48_gold` | `0.7078` | `0.8333` | `0.2667` (`FP=8`) | `0.1333` (`FP=4`) | — | `0.8750` | `FAIL_FPR` |
| `M1-VI v3` trên `adv_48_gold` | `0.8901` | `0.8889` | `0.0667` (`FP=2`) | `0.0667` (`FP=2`) | `0.0816` | `0.9792` | `FAIL_FPR_0_80 & ECE` |
| `M2 BamiBERT v8` trên `adv_48_gold` | `0.7699` | `0.9444` | `0.2667` (`FP=8`) | `0.2667` (`FP=8`) | `0.2100` | `0.9167` | `FAIL_FPR` |
| **`M2 BamiBERT v10` trên `adv_48_gold`** | **`0.9775`** (`FP=0, FN=1`) | **`0.9444`** | **`0.0000`** (`FP=0`) | **`0.0000`** (`FP=0`) | **`0.0350`** | **`0.9792`** (`1`) | **PASS 5/5** |

### Kết luận
- **M2 BamiBERT v10 (`386348759`) đạt toàn bộ 5/5 tiêu chí chất lượng** trên cả hai tập **2-human independent gold sạch `0%` leak**: `t_166_gold` (`Macro-F1=0.9276`, `PR-AUC=0.9830`, `FPR@0.80=0.0000`, `ECE-10=0.0351`) và `adv_48_gold` (`Macro-F1=0.9775`, `PR-AUC=1.0000`, `FPR@0.58=0.0000`, `FPR@0.80=0.0000`, `ECE-10=0.0350`).
- **Lưu ý duy nhất trước khi mở runtime/Fusion:** Chưa đo `max_cpu_p95_ms <= 50.0` cho BamiBERT trên CPU backend (hiện `M1-VI` chạy CPU `0.56 ms`; còn BamiBERT là encoder cần kiểm chứng latency/deployment profile hoặc chạy qua GPU/ONNX nếu bật runtime).
