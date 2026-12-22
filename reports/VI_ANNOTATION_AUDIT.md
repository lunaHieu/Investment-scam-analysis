# ENG01 Vietnamese Annotation Audit, Leakage Check & Model Evaluation

**Policy tham chiếu:** `experiments/ml_kaggle_v1/acceptance_policy.json` (`max_fpr_at_warning_0_58=0.10`, `max_fpr_at_high_0_80=0.03`, `min_recall_at_warning_0_58=0.75`, `min_coverage_outside_0_42_0_58=0.70`, `max_ece_10=0.05`)

---

## 1. Kiểm toán rò rỉ dữ liệu (Data Leakage Audit) trên 2-Human Gold

Kiểm tra trùng lặp văn bản chuẩn hóa (`lower` + collapse whitespace + SHA-256) với `data/processed/eng01_vi_experiment_v2`:

| Tập Gold (2 người thật) | Số mẫu | `kappa` IAA | Trùng `train` (461) | Trùng `val` (124) | Trùng `cal` (83) | Trạng thái Benchmark |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `t_166_gold` (`T_166_gold_adjudicated.csv`) | 166 (`38+/128-`) | `0.9666` | **0** | **0** | **0** | **VALID_CLEAN_BENCHMARK (0% leak)** |
| `adv_48_gold` (`adv_48_gold.csv`) | 48 (`18+/30-`) | `1.0000` | **0** | **0** | **0** | **VALID_CLEAN_ADVERSARIAL (0% leak)** |
| `vi_36_gold` (`VI_36_gold_adjudicated.csv`) | 36 (`14+/22-`) | `0.9436` | **18** | **3** | **2** | **EXCLUDED_LEAKED (23/36 = 63.9% trùng tập học; chỉ 13 mẫu unseen)** |

> [!WARNING]
> Do `23/36` mẫu của `vi_36_gold` nằm trong `train/validation/calibration` của `eng01_vi_experiment_v2`, mọi điểm số trên toàn bộ `vi_36_gold` đều bị thổi phồng và **không được phép** dùng làm điểm nghiệm thu tổng quát.

---

## 2. Đánh giá chính thức trên các tập sạch `0%` leak (`t_166_gold` & `adv_48_gold`)

- **M1-VI v2:** `artifacts/ml_vi_v2/m1_vi_v2_selected` (`TF-IDF + LogisticRegression + sigmoid`)
- **M2 BamiBERT v7 (chưa smoothing):** `scriptVersionId=386233415`, `m2_bamibert_ht512_lr3e5` + `raw T=1.0`
- **M2 BamiBERT v8 (đã bật `label_smoothing=0.05` + `T >= 1.0`):** `scriptVersionId=386255680`, `m2_bamibert_ht512_lr2e5` + `temperature_scaling T=1.0`, `reports/local/ml-kaggle-v1/kaggle-m2-386255680/m2_bamibert_eval_results.json`

| Model & Tập sạch | Macro-F1 (@0.50) | Recall (@0.58) | FPR (@0.58) | FPR (@0.80) | ECE-10 | Coverage (abstained) | Cờ chất lượng |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `M1-VI v2` trên `t_166_gold` | `0.8995` (`FP=7, FN=5`) | `0.8158` | `0.0469` (`FP=6`) | `0.0156` (`FP=2`) | — | `0.9699` (`5`) | `EXPERIMENT_ONLY` |
| `M2 BamiBERT v7` trên `t_166_gold` | `0.9210` (`FP=3, FN=6`) | `0.8421` | `0.0234` (`FP=3`) | `0.0156` (`FP=2`) | `0.0356` | `1.0000` (`0`) | `OVERCONFIDENT_COVERAGE_1_0` |
| **`M2 BamiBERT v8` trên `t_166_gold`** | `0.8783` (`FP=6, FN=8`) | `0.7368` | `0.0469` (`FP=6`) | `0.0312` (`FP=4`) | `0.0963` | `0.9819` (`3`) | `ABSTENTION_RESTORED_BELOW_BAR` |
| `M1-VI v2` trên `adv_48_gold` | `0.7078` (`FP=12, FN=2`) | `0.8333` | `0.2667` (`FP=8`) | `0.1333` (`FP=4`) | — | `0.8750` (`6`) | `FAILS_ADVERSARIAL_FPR` |
| **`M2 BamiBERT v8` trên `adv_48_gold`** | `0.7699` (`FP=10, FN=1`) | `0.9444` | `0.2667` (`FP=8`) | `0.2667` (`FP=8`) | `0.2100` | `0.9167` (`4`) | `FAILS_ADVERSARIAL_FPR` |

### Kết luận khoa học
1. **Hết bão hòa `100%`:** Ở `M2 v8`, `label_smoothing=0.05` + `T >= 1.0` đã khôi phục vùng lưỡng lự `[0.42, 0.58]` (`abstained=3` trên `t_166_gold`, `4` trên `adv_48_gold`).
2. **Thực chất năng lực đối kháng (`adv_48_gold`, `0%` leak):** `M2 v8` đạt `Macro-F1 = 0.7699` (cao hơn `M1-VI v2` `0.7078`) và `Recall@0.58 = 0.9444` (`17/18`), nhưng **cả hai model đều bị `FPR@0.58 = 0.2667` (`8/30` âm tính bị báo nhầm)** do `train.csv` (`n=461`) còn thiếu các mẫu phủ định, vay hợp lệ và cue cuối câu.
3. **Quyết định:** Giữ nguyên trạng thái **`EXPERIMENT_ONLY`** (`F0`, không bật ML/Fusion mặc định) — đây là bằng chứng định lượng đầy đủ và trung thực cho báo cáo NCKH.
