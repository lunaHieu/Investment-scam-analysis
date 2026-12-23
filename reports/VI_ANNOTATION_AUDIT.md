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

- **Ứng viên tích hợp đề xuất (giữ mặc định TẮT, `EXPERIMENT_ONLY`):** **`M2 BamiBERT v10`** (`scriptVersionId=386348759`, `m2_bamibert_ht512_lr2e5` + `temperature_scaling T=1.0`), đã đóng gói đầy đủ tại `artifacts/ml_vi_v3/m2_bamibert_v10_selected/` (`model.safetensors` `411.83 MB`, `onnx/model.onnx` `412.09 MB`, `tokenizer.json`, `calibrator.json`, `manifest.json` khớp SHA-256).
  - **Cấu hình mục tiêu chốt để benchmark & vận hành GPU theo nhu cầu:** AWS EC2 **`g4dn.xlarge`** (`4 vCPU`, `16 GiB RAM`, `1x NVIDIA T4 16 GiB VRAM`, `us-east-1`, đã được AWS duyệt quota `4 vCPU`; bật/tắt theo nhu cầu để giữ trade-off giữa chi phí ~$0.526/h và độ chính xác `FP32` nguyên bản). Script đo chuẩn: `scripts/bench_m2_v10_runtime.py`.
  - **Parity ONNX vs Kaggle GPU (`reference_io.json`, n=10):** `max_abs_diff = 1.647e-06`.
  - **Hiệu năng CPU thực tế (`onnxruntime` `CPUExecutionProvider`):**
    - *Dynamic seq (100 calls):* `P50 = 46.55 ms`, **`P95 = 124.75 ms`** (**vượt ngưỡng `max_cpu_p95_ms <= 50.0 ms`**), `mean = 56.10 ms`.
    - *Pad-512 cố định (30 calls):* `P50 = 667.02 ms`, `P95 = 884.37 ms`.
    - *RAM (process RSS):* trước khi nạp `45.3 MB` → sau khi nạp `model.onnx` **`451.0 MB`** (`delta = +405.7 MB`, `peak = 508.8 MB`).
- **Nhánh baseline CPU nhẹ (chưa đạt đủ ngưỡng chất lượng):** **`M1-VI v3`** (`artifacts/ml_vi_v3/m1_vi_v3_selected`, `CPU P50 = 1.745 ms`, `P95 = 3.546 ms`, `peak = 0.106 MB`): chưa đạt `Recall@0.58 >= 0.75` trên `t_166_gold` (`0.7368`) và vượt `FPR@0.80 <= 0.03` (`0.0667`), `ECE <= 0.05` (`0.0816`) trên `adv_48_gold`.

| Model & Tập đánh giá | Macro-F1 (@0.50) | PR-AUC | Recall (@0.58) | FPR (@0.58) | FPR (@0.80) | ECE-10 | Coverage | Runtime đo được |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`M2 v10`** · `t_166_gold` (`n=166`) | `0.9276` (`FP=1, FN=7`) | `0.9830` | `0.7895` | `0.0078` | `0.0000` | `0.0351` | `0.9940` | CPU ONNX dyn `P95 = 124.75 ms`, RSS `451 MB` |
| **`M2 v10`** · `adv_48_gold` (`n=48`) | `0.9775` (`FP=0, FN=1`) | `1.0000` | `0.9444` | `0.0000` | `0.0000` | `0.0350` | `0.9792` | CPU ONNX dyn `P95 = 124.75 ms`, RSS `451 MB` |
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
- **Hai lát cắt bắt buộc trong `acceptance_policy.json` (đo trực tiếp trên `M2 v10 ONNX`):**
  - `vi_or_mixed` trên `t_166_gold` (`n=107`, `37+/70-`): `Macro-F1 = 0.9138`, `PR-AUC = 0.9830`, `Recall@0.58 = 0.7838`, `FPR@0.58 = 0.0143`, `FPR@0.80 = 0.0000`, `ECE-10 = 0.0640` (`> 0.05`), `Coverage = 0.9907`.
  - `vi_or_mixed` trên `adv_48_gold` (`n=48`, `18+/30-`): `Macro-F1 = 0.9775`, `PR-AUC = 1.0000`, `Recall@0.58 = 0.9444`, `FPR@0.58 = 0.0000`, `FPR@0.80 = 0.0000`, `ECE-10 = 0.0350`, `Coverage = 0.9792`.
  - `short_lt_15w` trên `t_166_gold` (`n=3`, `0+/3-`): `Macro-F1 = UNDEFINED`, `Recall@0.58 = UNDEFINED`, `FPR@0.58 = 0.0000`, `FPR@0.80 = 0.0000`, `ECE-10 = 0.0218` (cỡ mẫu quá nhỏ, 0 mẫu dương → cần bổ sung mẫu `< 15` từ nếu muốn đánh giá lát cắt này).
  - `short_lt_15w` trên `adv_48_gold`: `support = 0`.
