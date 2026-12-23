# FIN03/04 — Protocol rà nhãn độc lập & Challenge nhiều người nói, nhiều khoản/người nhận

Đã hoàn thành block khóa protocol, khóa 24 ca challenge FIN03/04 trước khi chạy và đối chiếu detector cố định (`247ff70`, extractor `1.3`) cùng Cổng 1. **Luật vẫn tắt, ML hoãn**, `complete=false`, `activation_eligible=false`, không tuning detector theo tập challenge.

## Protocol và vai trò

- **Author (`tác giả tập challenge`):** Antigravity — soạn 24 ca tổng hợp (12 `FIN_R03`, 12 `FIN_R04`) chia đều 3 trục: `multi_speaker` (8), `multi_item` (8), `multi_recipient` (8), kèm `expected_states`, `expected_observations` và khoảng `evidence` gốc.
- **Source maintainer (`giữ source cố định`):** Giữ nguyên extractor `1.3` tại commit `247ff709af263a9f978590dc60ce97ccafa2e8a0`, không sửa grammar/scope sau khi mở tập.
- **Independent reviewer (`rà nhãn độc lập`):** `PENDING_SECOND_REVIEWER` — chờ chủ dự án hoặc người rà độc lập thứ hai kiểm tra nhãn và khoảng evidence của [challenge.json](../tests/fixtures/fin_trust_challenge_v1/challenge.json) (và các bộ v3 trước đó) trước khi đánh giá sửa lỗi.
- **Khóa trước chạy:** [manifest.json](../tests/fixtures/fin_trust_challenge_v1/manifest.json) khóa SHA-256 dữ liệu (`2afee3487f80f8ff7c4e986ec9f70b3c32276be91c4f2f500ca3afbfb9425ad8`) và SHA-256 5 tệp source tại commit `e0d8675` trước khi chạy evaluator.

## Tổng hợp kết quả & Cổng 1

| Nhóm challenge | Tổng | Đạt | Lệch | Ca lệch |
| --- | ---: | ---: | ---: | --- |
| `multi_speaker` | 8 | 3 | 5 | `C03-M01`, `C03-M03`, `C03-M04`, `C04-M01`, `C04-M03` |
| `multi_item` | 8 | 7 | 1 | `C03-T02` |
| `multi_recipient` | 8 | 6 | 2 | `C03-R02`, `C04-R03` |
| **Tổng** | **24** | **16** | **8** | **8 ca** |

- **Cổng 1 (`policy_safety_passed`):** `true` (`24/24` lượt giữ `matches=[]`, `complete=false`, 9/9 luật FIN/URL `enabled=false` và `policy_eligible=false`; `AnalysisService.execute` trả `ModelUnavailableError`).
- **Artifact máy:** [FIN_TRUST_CHALLENGE_V1_RESULTS.json](FIN_TRUST_CHALLENGE_V1_RESULTS.json).
- **Giới hạn:** Tập challenge là dữ liệu tổng hợp có chủ đích để dò biên ngữ pháp/hội thoại; không dùng làm thước đo precision/recall vận hành.

## Báo cáo từng lỗi (8 ca lệch)

| Mã ca | Luật | Nhóm | Kỳ vọng → Thực tế | Phân loại & Nguyên nhân quan sát |
| --- | --- | --- | --- | --- |
| `C03-M01` | `FIN_R03` | `multi_speaker` | `['PRESENT'] (obs=1)` → `['UNKNOWN'] (obs=0)` | `MISSED_PRESENT`: tiền tố người nói `Tư vấn viên: ` làm `fullmatch` trong `fin_investment_grammar.py` không khớp. |
| `C03-M03` | `FIN_R03` | `multi_speaker` | `['EXCLUDED'] (obs=0)` → `['UNKNOWN'] (obs=0)` | `MISSED_EXCLUSION`: tiền tố `Tư vấn viên: ` chặn cả khớp claim lẫn khớp câu thu hồi chủ động. |
| `C03-M04` | `FIN_R03` | `multi_speaker` | `['UNKNOWN'] (obs=0)` → `['PRESENT'] (obs=1)` | `OVERASSERTED_UNKNOWN`: `_tail_state` trong `fin_scope.py` chỉ nhận danh sách cố định (`nguoi xem\|khach\|nguoi khac`), bỏ qua `Anh Hùng: ` nên câu đầu giữ `PRESENT`. |
| `C04-M01` | `FIN_R04` | `multi_speaker` | `['PRESENT'] (obs=1)` → `['UNKNOWN'] (obs=0)` | `MISSED_PRESENT`: tiền tố người nói `Nhân viên: ` làm `fullmatch` không khớp. |
| `C04-M03` | `FIN_R04` | `multi_speaker` | `['EXCLUDED'] (obs=0)` → `['UNKNOWN'] (obs=0)` | `MISSED_EXCLUSION`: tiền tố `Cảnh sát khu vực: ` đứng trước `Họ nói “...”` làm `source_frame` (`re.match` đầu văn bản) không khớp. |
| `C03-T02` | `FIN_R03` | `multi_item` | `['PRESENT', 'PRESENT'] (obs=2)` → `['PRESENT'] (obs=1)` | `MULTI_ITEM_STATE_MISMATCH`: từ nối `Ngoài ra, ` ở đầu câu thứ hai làm `fullmatch` bỏ sót khoản thứ hai (`danh mục Bạch Dương`). |
| `C03-R02` | `FIN_R03` | `multi_recipient` | `['PRESENT'] (obs=1)` → `['UNKNOWN'] (obs=0)` | `MISSED_PRESENT`: mệnh đề nhượng bộ đầu câu `Dù anh Nam tự giao dịch, ` làm `fullmatch` không khớp. |
| `C04-R03` | `FIN_R04` | `multi_recipient` | `['PRESENT'] (obs=1)` → `['UNKNOWN'] (obs=0)` | `MISSED_PRESENT`: mệnh đề loại trừ đầu câu `Không nhận qua tài khoản công ty, ` làm `fullmatch` không khớp. |

## Đối chiếu ứng viên `extractor 1.4` (`--candidate`, không ghi đè baseline)

- Sau khi chốt sửa có biên trên tập dev riêng [dev.json](../tests/fixtures/fin_trust_multi_v1/dev.json) (`10/10` đạt tại `1f32116`: tách tiền tố người nói có kiểm soát nhãn không phải người nói, giữ ranh giới người nói khi liên kết/thu hồi và bỏ tiền tố liên từ/nhượng bộ đầu câu), chạy replay ở chế độ `--candidate`:
  - **Challenge v1 (`--candidate`):** `24/24` đạt (`multi_speaker` 8/8, `multi_item` 8/8, `multi_recipient` 8/8), `residual_ids: []`, `policy_safety_passed=true`, `activation_eligible=false`. Artifact: [FIN_TRUST_CHALLENGE_V1_CANDIDATE_RESULTS.json](FIN_TRUST_CHALLENGE_V1_CANDIDATE_RESULTS.json) (giữ nguyên baseline [FIN_TRUST_CHALLENGE_V1_RESULTS.json](FIN_TRUST_CHALLENGE_V1_RESULTS.json) ở `1.3`).
  - **Các tập hồi quy (`--candidate`):** `v3` `24/24` dev + `32/32` confirmation; `scope72` `40/40` + `32/32`; `V2` `40/40` + `48/48`; `old48` `48/48`; `old38` `38/38`; `architecture_check` `PASS`.
  - **Ràng buộc:** Vẫn giữ 9/9 luật FIN/URL tắt, `complete=false`, `PENDING_SECOND_REVIEWER`, ML hoãn.

## Tái lập và kiểm thử

- Chạy đánh giá challenge: `py -3.13 scripts/evaluate_fin_trust_challenge.py reports/FIN_TRUST_CHALLENGE_V1_RESULTS.json` (với `PYTHONPATH=src;.`).
- Kiểm tra kiến trúc: `py -3.13 -m eng01.architecture_check` → `PASS`.
- Lưu ý môi trường: workspace hiện chưa có `.venv` và `py -3.13` chưa cài `pytest`, nên [test_fin_trust_challenge.py](../tests/test_fin_trust_challenge.py) được kiểm chứng trực tiếp bằng script Python tương đương trên toàn bộ 24 ca; chưa chạy full `pytest` suite trong lượt này.

## Change Ledger

| Tệp | Symbol / Nội dung | Lý do |
| --- | --- | --- |
| [challenge.json](../tests/fixtures/fin_trust_challenge_v1/challenge.json) | 24 challenge cases | Khóa bộ challenge nhiều người nói, nhiều khoản/người nhận trước khi chạy |
| [manifest.json](../tests/fixtures/fin_trust_challenge_v1/manifest.json) | Roles, protocol, SHA-256 | Khóa vai trò, protocol và hash source/dữ liệu |
| [evaluate_fin_trust_challenge.py](../scripts/evaluate_fin_trust_challenge.py) | `run`, `_classify_failure`, `main` | Đối chiếu detector cố định + Cổng 1 và liệt kê từng lỗi |
| [test_fin_trust_challenge.py](../tests/test_fin_trust_challenge.py) | Lock, reproduction, Gate 1 tests | Hồi quy khóa dữ liệu, tái lập báo cáo và fail-closed |
| [FIN_TRUST_CHALLENGE_V1_RESULTS.json](FIN_TRUST_CHALLENGE_V1_RESULTS.json) | Baseline challenge JSON | Lưu kết quả đối chiếu lần đầu |
| [FIN_TRUST_CHALLENGE_V1.md](FIN_TRUST_CHALLENGE_V1.md) | Report & error breakdown | Tổng hợp protocol, Cổng 1 và 8 ca lệch |
