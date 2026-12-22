# ENG01 Vietnamese Annotation Audit & M1-VI v2 Evaluation

**Nguồn đối chiếu:** `E:\labbeling\` (`blind_annotator_1_labeled-v3.csv`, `blind_annotator_2_v2.csv`, `adjudicated_849_v2.csv`, `KEY_khong_gui_nguoi_gan.csv`, `VI_labels_AI_prelabel.csv`, `GHI_CHU_NOP_BAI.md`, `HUONG_DAN_v2.md`)  
**Policy tham chiếu:** `experiments/ml_kaggle_v1/acceptance_policy.json`

---

## 1. Kiểm toán nguồn gốc & độ đồng thuận (IAA)

- **Tập 849 mẫu (`eng01_vi_experiment_v2` + `unknown_oos`):**
  - `blind_annotator_1_labeled-v3.csv`: `0`: 454, `1`: 87, `UNKNOWN`: 308 (`evidence_span`: 849/849).
  - `blind_annotator_2_v2.csv`: `0`: 643, `1`: 205, `UNKNOWN`: 1 (`evidence_span`: 849/849).
  - `adjudicated_849_v2.csv`: `0`: 645, `1`: 204 (khớp `KEY_khong_gui_nguoi_gan.csv` **831/834 = 99.64%** trên tập `0/1`, và **831/849 = 97.88%** toàn tập).
  - **IAA (`A1_v3` vs `A2_v2`, n=849):** đồng thuận thô **56.89%** (`483/849`), **`Cohen's kappa = 0.2435`**; trên **541 ca** cùng gán `0/1`: đồng thuận **89.09%**, **`Cohen's kappa = 0.6319`**.
  - **Provenance:** Theo `GHI_CHU_NOP_BAI.md`, tệp nộp `blind_annotator_2_v2.csv` ghi nhận có sự tham gia review/ghi đè bởi AI (theo giải thích của chủ dự án là do người gán đưa qua AI review và bị ghi đè). Do đó, bộ `adjudicated_849_v2.csv` được ghi nhận minh bạch là **`RECONCILED_WITH_AI_REVIEW`**, chưa đủ điều kiện gắn nhãn *2-human independent gold* cho công bố khoa học.
- **Tập 36 mẫu challenge (`VI_labels_AI_prelabel.csv`):**
  - `0`: 16, `1`: 14, `OOS`: 5, `UNKNOWN`: 1; 0 bất đồng giữa `annotator_1_label` và `annotator_2_label` (`kappa = 1.0000`).

---

## 2. Kết quả kiểm thử `M1-VI v2` (`artifacts/ml_vi_v2/m1_vi_v2_selected`)

| Tập đánh giá | Support | Macro-F1 (@0.50) | Recall (@0.58) | FPR (@0.58) | FPR (@0.80) | Coverage ngoài `[0.42, 0.58]` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `adjudicated_849_v2 [test]` | 166 (`38+ / 128-`) | `0.8995` (`FP=7, FN=5`) | `0.8158` | `0.0469` (`FP=6`) | `0.0156` (`FP=2`) | `0.9699` (`161/166`) |
| `VI_labels_AI_prelabel [0/1]` | 30 (`14+ / 16-`) | `0.8316` (`FP=5, FN=0`) | `1.0000` | `0.2500` (`FP=4`) | `0.1250` (`FP=2`) | `0.9667` (`29/30`) |

### Nhận xét
- Trên `adjudicated_849_v2 [test]` (`n=166`), `M1-VI v2` đạt toàn bộ ngưỡng tỷ lệ lỗi & độ phủ (`Recall@0.58 >= 0.75`, `FPR@0.58 <= 0.10`, `FPR@0.80 <= 0.03`, `Coverage >= 0.70`).
- Trên lát cắt đối kháng khó `VI_labels_AI_prelabel [0/1]` (`n=30`), `M1-VI v2` vẫn vướng **false positive** ở ngưỡng `0.58` (`FPR = 0.2500 > 0.10`) và `0.80` (`FPR = 0.1250 > 0.03`), tiếp tục là bằng chứng giữ trạng thái **`EXPERIMENT_ONLY`** (chưa mở F1/Fusion).
