# ENG01 Vietnamese Annotation Audit, Leakage Scope & Model Evaluation

**Policy tham chiếu:** `experiments/ml_kaggle_v1/acceptance_policy.json` (`max_fpr_at_warning_0_58=0.10`, `max_fpr_at_high_0_80=0.03`, `min_recall_at_warning_0_58=0.75`, `min_coverage_outside_0_42_0_58=0.70`, `max_ece_10=0.05`, `max_cpu_p95_ms=50.0`)

---

## 1. Phạm vi kiểm toán rò rỉ (Normalized Exact-Match) & Độ bất định

Kiểm tra trùng khớp **văn bản chuẩn hóa chính xác** (`lower` + collapse whitespace + SHA-256) với `eng01_vi_experiment_v2` / `v3`:

| Tập Gold (2 người thật) | Số mẫu | `kappa` IAA | Trùng khớp chính xác `train/val/cal` | Trạng thái |
| :--- | ---: | ---: | ---: | :--- |
| `t_166_gold` (`T_166_gold_adjudicated.csv`) | 166 (`38+/128-`) | `0.9666` | **0** | `CLEAN_EXACT_MATCH` |
| `adv_48_gold` (`adv_48_gold.csv`) | 48 (`18+/30-`) | `1.0000` | **0** | `CLEAN_EXACT_MATCH` |
| `vi_36_gold` (`VI_36_gold_adjudicated.csv`) | 36 (`14+/22-`) | `0.9436` | **23/36** (v2) | `EXCLUDED_LEAKED` |

> [!NOTE]
> - "0 trùng lặp" mới được chứng minh trong phạm vi **so khớp văn bản chuẩn hóa chính xác**, chưa loại trừ hoàn toàn gần trùng (near-duplicate), cùng mẫu kịch bản, hoặc ảnh hưởng do dùng lại tập đánh giá qua nhiều vòng cải tiến.
> - Với `adv_48_gold` (`0/30` FP), cận trên một phía 95% (Clopper-Pearson: $1 - 0.05^{1/30}$) là **~9.50%**.

---

## 2. Kết quả tách riêng từng Model (KHÔNG gộp chéo chất lượng M2 với tốc độ M1)

- **Ứng viên tích hợp đề xuất (giữ mặc định TẮT, `EXPERIMENT_ONLY`):** **`M2 BamiBERT v10`** (`scriptVersionId=386348759`, `m2_bamibert_ht512_lr2e5` + `temperature_scaling T=1.0`). **Chưa đo hiệu năng CPU/ONNX** (`max_cpu_p95_ms <= 50.0` chưa kiểm chứng).
- **Nhánh baseline CPU nhẹ (chưa đạt đủ ngưỡng chất lượng):** **`M1-VI v3`** (`artifacts/ml_vi_v3/m1_vi_v3_selected`, `CPU P50 = 1.745 ms`, `P95 = 3.546 ms`, `peak = 0.106 MB`): chưa đạt `Recall@0.58 >= 0.75` trên `t_166_gold` (`0.7368`) và vượt `FPR@0.80 <= 0.03` (`0.0667`), `ECE <= 0.05` (`0.0816`) trên `adv_48_gold`.

| Model & Tập đánh giá | Macro-F1 (@0.50) | PR-AUC | Recall (@0.58) | FPR (@0.58) | FPR (@0.80) | ECE-10 | Coverage | Runtime đo được |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`M2 v10`** · `t_166_gold` (`n=166`) | `0.9276` (`FP=1, FN=7`) | `0.9830` | `0.7895` | `0.0078` | `0.0000` | `0.0351` | `0.9940` | GPU T4 x2 (`572.1s`), **chưa đo CPU** |
| **`M2 v10`** · `adv_48_gold` (`n=48`) | `0.9775` (`FP=0, FN=1`) | `1.0000` | `0.9444` | `0.0000` | `0.0000` | `0.0350` | `0.9792` | GPU T4 x2, **chưa đo CPU** |
| `M1-VI v3` · `t_166_gold` (`n=166`) | `0.9095` (`FP=2, FN=8`) | `0.9678` | `0.7368` | `0.0156` | `0.0000` | `0.0472` | `0.9759` | CPU `P95 = 3.546 ms` |
| `M1-VI v3` · `adv_48_gold` (`n=48`) | `0.8901` (`FP=2, FN=3`) | `0.9510` | `0.8889` | `0.0667` | `0.0667` | `0.0816` | `0.9792` | CPU `P95 = 3.546 ms` |

---

## 3. Phân rã lát cắt của `M2 v10` (`t_166_gold`) & Khoảng trống lát cắt bắt buộc

- Theo `by_slice` trong `m2_bamibert_eval_results.json` (một số lát cắt chỉ có **2–8 mẫu** và vẫn có ca sai):
  - `benign_loan_fee_commission` (`n=6`, `0+/6-`): `FPR = 0.1667` (`1/6` FP)
  - `e3_owner_approved` (`n=2`, `1+/1-`): `Macro-F1 = 0.3333`, `FPR = 0.0`
  - `end_of_message_cue` (`n=2`, `1+/1-`): `Macro-F1 = 0.3333`, `FPR = 0.0`
  - `negation_and_warning` (`n=8`, `0+/8-`): `FPR = 0.0`
  - `unaccented_teencode` (`n=6`, `4+/2-`): `Macro-F1 = 0.4857`, `FPR = 0.0`
  - `vi_sms_real_benign` (`n=90`, `0+/90-`): `FPR = 0.0` | `vi_sms_real_scam` (`n=16`, `16+/0-`): `16` dương
  - `vnphish_benign` (`n=20`, `0+/20-`): `FPR = 0.0` | `vnphish_zalo_social_engineering` (`n=10`, `10+/0-`): `10` dương
- **Hai lát cắt bắt buộc trong `acceptance_policy.json` chưa xuất riêng trong file kết quả M2:**
  - `short_lt_15w`: hiện chỉ có `n = 3` mẫu trong `t_166_gold` và `n = 0` trong `adv_48_gold`.
  - `vi_or_mixed`: `n = 160` trong `t_166_gold` và `n = 48` trong `adv_48_gold` (chưa tách metric riêng trong `m2_bamibert_eval_results.json`).
