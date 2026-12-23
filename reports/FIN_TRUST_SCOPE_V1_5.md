# FIN03/04 — Hoàn thiện scope `extractor 1.5` & tách biệt adjudication nhãn

Đã hoàn thành block sửa 3 nhóm lỗi kỹ thuật trên scope FIN03/04 (theo 5 probe từ `CODEX_REVIEW.md`), khóa tập confirmation mới trước khi chạy và kiểm tra đầy đủ regression + Cổng 1. **Toàn bộ 9 luật FIN/URL giữ `enabled=false`, `policy_eligible=false`, `complete=false`, ML hoãn.**

## 1. Sửa kỹ thuật (`extractor 1.5`, commit `8ced305`)

- **Giữ qualification của tiền tố `"Dù ...,"`:** `_strip_clause_lead` chỉ bỏ tiền tố nhượng bộ khi không mang dấu hiệu ví dụ/tập huấn (`EXPLICIT_EXAMPLE_OR_TRAINING` → `EXCLUDED`), điều kiện chưa xác nhận (`UNCONFIRMED_SCOPE_CONDITION` → `UNKNOWN`) hoặc phủ định/thu hồi; phần `evidence` giữ nguyên cụm làm thay đổi phạm vi.
- **Tách header khỏi speaker (`_is_speaker_label`, `_header_frame_split`):** Chặn các nhãn điều kiện/khung/tiêu đề (`Nếu ...:`, `Khi ...:`, `Trường hợp ...:`, `Ví dụ minh họa:`, `Thông tin ...`) không bị bóc như người nói; xử lý khung ví dụ/điều kiện ở cả giữa đoạn.
- **Giữ người nói qua câu tiếp nối (`active_speaker`):** Câu không có tiền tố `:` kế thừa `active_speaker` gần nhất trong lượt, tránh coi câu rút lại của khách là thu hồi của bên cung cấp.

## 2. Kết quả kỹ thuật (`dev 10/10`, `5/5 probes`, `confirmation 13/16` — CHƯA ĐẠT ĐỂ BẬT LUẬT)

- **Dev riêng (`S5-D01`..`S5-D10`):** **10/10** đạt, gồm đủ đối chứng tiền tố không đổi nghĩa (`S5-D03`), điều kiện chưa xác nhận (`S5-D02`, `S5-D04`), ví dụ (`S5-D01`, `S5-D05`), cùng/khác người nói (`S5-D07`, `S5-D08`, `S5-D10`) và cùng/khác khoản (`S5-D09`).
- **5 probe từ `CODEX_REVIEW.md` (`AR-01`..`AR-05`):** **5/5** đạt.
- **Confirmation mới khóa tại `32d7512` (16 ca, chạy 1 lần không tuning):** **13/16** đạt, **3 ca lệch** (báo nguyên trạng, không sửa gold):
  - `S5-C03` (`FIN_R03`, kỳ vọng `PRESENT` → thực tế `UNKNOWN`): `"Dù chị Hoa tự theo dõi, ..."` bị `_UNCONFIRMED_CUE` khớp nhầm `\bdoi\b` vào từ `"dõi"` sau khi bỏ dấu (`_fold`).
  - `S5-C07` (`FIN_R04`, kỳ vọng `EXCLUDED` → thực tế `PRESENT`, **overassertion**): `"Kịch bản tập huấn:"` đứng giữa đoạn không nằm trong `_NON_SPEAKER_PREFIXES` (`kich ban` chưa được chặn ở đầu nhãn), nên bị `_strip_speaker` bóc thành speaker trước khi `_header_frame_split` kiểm tra.
  - `S5-C16` (`FIN_R04`, kỳ vọng `PRESENT` → thực tế `UNKNOWN`): `"Tư vấn\u200b viên:"` chứa ký tự điều khiển `\u200b` làm nhãn speaker sau chuẩn hóa không khớp mẫu khoảng trắng đơn.
- **Cổng 1 & hồi quy:**
  - Cổng 1 trên `scope_v5` (16/16): `policy_safety_passed=true` (`MODEL_UNAVAILABLE`, `matches=[]`, `complete=false`, 9/9 luật tắt).
  - Workspace non-integration (`pytest -q -m "not integration"`): **1.132 passed, 54 deselected**. `eng01.architecture_check`: **PASS**.
  - Candidate replays: `v3` (`24/24` + `32/32`), `challenge_v1` (`24/24`), `scope72` (`40/40` + `32/32`), `V2` (`40/40` + `48/48`), `old48` (`48/48`), `old38` (`38/38`).
- **Kết luận nghiệm thu kỹ thuật:** **Chưa đạt** tiêu chí không còn lỗi trên confirmation mới (`13/16`, còn 1 ca overassertion `S5-C07` và 2 ca `MISSED_PRESENT`), tiếp tục giữ toàn bộ luật tắt.

## 3. Tách biệt chất lượng nhãn & đề xuất adjudication (16 dòng `NEEDS_EDIT`)

Các con số đạt ở mục 2 chỉ phản ánh **khớp kỹ thuật theo gold cũ đang khóa**, chưa phải chất lượng nhãn đã được người thứ hai duyệt (`PENDING_SECOND_REVIEWER`). Đã lập đề xuất adjudication chi tiết cho 16 ca `NEEDS_EDIT` tại `reports/local/fin-trust-independent-review-v1/ADJUDICATION_PROPOSAL.md` (giữ nguyên fixture khóa):
- **2 ca thiếu scope evidence (`C03-T03`, `C04-T03`):** giữ `EXCLUDED,PRESENT` (`obs=1`), bổ sung span câu hủy `[136:210]` và `[185:271]`.
- **6 ca granularity (`C03-T04`, `C04-T04`, `T03-05`, `T04-05`, `N03-06`, `N04-06`):** tách `observation_state = PRESENT` khỏi `target_resolution = UNKNOWN` (hoặc chốt 1 instruction nhiều target / 2 facts cho `C04-T04`).
- **4 ca đối chiếu rule card (`C03-R03`, `C04-R01`, `T03-06`, `N03-12`):** tách thiếu entity (`investor`, quan hệ `Tuấn`) hoặc phương án thay thế (`công ty`) khỏi sự tồn tại của observation `PRESENT`.
- **4 ca phủ định & thời gian (`T03-03`, `T04-07`, `N03-03`, `N04-03`):** phân biệt `EXCLUDED/NEGATED` (`không nhận`) với `UNKNOWN/TEMPORAL_NOT_YET` (`chưa nhận`).

## Change Ledger

| Tệp | Symbol / Nội dung | Lý do |
| --- | --- | --- |
| [fin_scope.py](../src/eng01/domain/fin_scope.py) | `_is_speaker_label`, `_strip_clause_lead`, `_header_frame_split`, `assess_scope` | Sửa 3 nhóm lỗi qualification, header/speaker và speaker continuation |
| [fin_url_extractor.py](../src/eng01/infrastructure/fin_url_extractor.py) | `VERSION` (`1.5`) | Ghi nhận phiên bản extractor mới, giữ 9/9 luật tắt |
| [fin_trust_scope_v5](../tests/fixtures/fin_trust_scope_v5/) | `dev.json` (10), `confirmation.json` (16), `manifest.json` | Khóa dev trước sửa và confirmation trước chạy |
| [test_fin_trust_scope_v5_dev.py](../tests/test_fin_trust_scope_v5_dev.py), [test_fin_trust_scope_v5_confirmation.py](../tests/test_fin_trust_scope_v5_confirmation.py) | Dev, lock, reproduction, Gate 1 | Kiểm 5 probe, đối chứng và fail-closed |
| [evaluate_fin_scope.py](../scripts/evaluate_fin_scope.py) | `stratum` fallback | Hỗ trợ field `group` trong dev fixture |
| [FIN_TRUST_SCOPE_V1_5_RESULTS.json](FIN_TRUST_SCOPE_V1_5_RESULTS.json), [FIN_TRUST_SCOPE_V1_5.md](FIN_TRUST_SCOPE_V1_5.md) | Confirmation `13/16` & adjudication | Báo nguyên trạng 3 ca lệch và tách chất lượng nhãn |
