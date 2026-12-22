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
> Do `23/36` mẫu của `vi_36_gold` nằm trong `train/validation/calibration` của `eng01_vi_experiment_v2`, mọi điểm số trên toàn bộ `vi_36_gold` đều bị thổi phồng và **không được phép** dùng làm điểm nghiệm thu tổng quát. Riêng trên **13 mẫu unseen** (`1+ / 12-`) của `vi_36_gold`, `M1-VI v2` mắc tới **5/12 FP (`41.7%`)**.

---

## 2. Đánh giá chính thức trên tập sạch `t_166_gold` (`n = 166`, `0%` leak)

| Model | Macro-F1 (@0.50) | Recall (@0.58) | FPR (@0.58) | FPR (@0.80) | ECE-10 | Coverage | Cờ chất lượng |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `M1-VI v2` (`m1_vi_v2_selected`) on `t_166_gold` | `0.8995` (`FP=7, FN=5`) | `0.8158` | `0.0469` (`FP=6`) | `0.0156` (`FP=2`) | — | `0.9699` | `EXPERIMENT_ONLY` |
| `M1-VI v2` (`m1_vi_v2_selected`) on `adv_48_gold` | `0.7078` (`FP=12, FN=2`) | `0.8333` | `0.2667` (`FP=8`) | `0.1333` (`FP=4`) | — | `0.8750` | `FAILS_ADVERSARIAL_FPR` |
| `M2 BamiBERT v7` (`scriptVersionId=386233415`, `raw T=1.0`) on `t_166_gold` | `0.9210` (`FP=3, FN=6`) | `0.8421` | `0.0234` (`FP=3`) | `0.0156` (`FP=2`) | `0.0356` | `1.0000` | **`OVERCONFIDENT_COVERAGE_1_0`** |

### Tự đánh giá lại sau Bước 1
1. **Điểm tốt:** Trên tập sạch `t_166_gold`, `M2 BamiBERT v7` vượt `M1-VI v2` về `Macro-F1` (`0.9210` vs `0.8995`) và giảm nửa `FPR@0.58` (`0.0234` vs `0.0469`).
2. **Điểm yếu cần sửa ở Bước 2:** `M2 v7` bị bão hòa xác suất (`127/166` mẫu ở `[0.0, 0.1)` với `avg_pred = 0.0096` nhưng vẫn lọt `5/127 = 3.94%` dương tính thật; `30/166` ở `[0.9, 1.0]`; **0 mẫu** trong vùng abstention `[0.42, 0.58]`, dẫn đến `Coverage = 1.0000` giả tạo). Cần thêm `label_smoothing` khi train và khóa `T >= 1.0` khi temperature scaling.
3. **Điểm yếu cần sửa ở Bước 3:** Sau khi loại `vi_36_gold` bị leak, hiện chưa có tập đối kháng sạch `0%` leak cho phủ định/vay hợp lệ — cần tạo và gán mù đôi bộ đối kháng mới hoàn toàn sạch.
