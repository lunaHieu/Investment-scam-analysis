# FIN03/04 — Quality Hardening & Independent Validation (`extractor 1.7`)

## Trạng thái tổng thể (phân tách rõ ràng)

- **Implementation completed:** Đã hoàn tất sửa 7 nhóm lỗi gốc (`BUG-01`..`BUG-07`) ở `extractor 1.6` (`4157e2c`) và vá nốt lỗ hổng câu đuôi tập huấn ở `extractor 1.7` (`3ac5569`).
- **Software regression passed:** `pytest -q -m "not integration"` đạt **1.173 passed, 54 deselected**; `eng01.architecture_check` **PASS**; toàn bộ replay cũ (`v3`, `challenge_v1`, `scope_v5`, `v6`, `scope72`, `V2`, `old48`, `old38`) đạt 100% ở chế độ `--candidate`.
- **Synthetic validation passed (v7 210/210 — có giới hạn cùng tác giả AI):** `v7` khóa trước khi chạy đạt **210/210** (`FIN_R03` 105/105, `FIN_R04` 105/105). Lưu ý: tập này do cùng AI biên soạn và đánh giá (`SAME_AI_AUTHORED_AND_EVALUATED_SYNTHETIC_SET`), không phải đánh giá độc lập hoàn toàn bởi con người.
- **Real-world validation pending:** Chưa có ngữ liệu hội thoại kênh thật (Telegram/Zalo/SMS) được cấp quyền và gán nhãn độc lập cho `FIN_R03`/`FIN_R04`; 16 ca `NEEDS_EDIT` vẫn đang chờ human adjudication (`PENDING_SECOND_REVIEWER`).
- **Production activation blocked:** **Giữ 9/9 luật FIN/URL tắt** (`enabled=false`, `policy_eligible=false`, `complete=false`, ML hoãn, P1 không đổi).

## 1. So sánh baseline `1.5` vs `1.6` vs `1.7`

| Phiên bản | Tập `v6` (210 ca) | Tập `v7` (210 ca) | Ghi chú |
| --- | --- | --- | --- |
| `1.5` (`8ced305`) | `164/210` (`FIN_R03` 82/105, `FIN_R04` 82/105) | `157/210` (`FIN_R03` 76/105, `FIN_R04` 81/105) | 34 overassertions trên `v6`, 47 overassertions trên `v7` (`BUG-01`..`BUG-07`) |
| `1.6` (`4157e2c`) | `206/210` (`FIN_R03` 105/105, `FIN_R04` 101/105) | — | **Vòng 1 không đạt** (`FIN_R04 PRESENT P = 89.74%`, 4 FP `C6-04E-08/16/24/32`) |
| `1.7` (`3ac5569`) | `210/210` (`--candidate`) | **`210/210`** (locked before run) | **Vòng 2 đạt** toàn bộ ngưỡng kỹ thuật nội bộ trên tập mô phỏng |

## 2. Chi tiết 4 ca lệch vòng 1 (`1.6` trên `v6`)

- `C6-04E-08`, `C6-04E-16`, `C6-04E-24`, `C6-04E-32` (`FIN_R04`, `explicit_example_tail`): kỳ vọng `EXCLUDED` → `1.6` trả `PRESENT` (`DIRECT_CLAIM_PILOT_ONLY`).
- **Nguyên nhân gốc:** `_FRAME` trong `fin_scope.py` chỉ khớp `minh hoa` và `dien tap`, bỏ sót `tap huan(?: noi bo)?` trong câu đuôi `"Nội dung trên chỉ dùng để tập huấn nội bộ."`.
- **Xử lý:** Chuyển `v6` thành regression (`0eecd6a`), sửa `_FRAME` ở `1.7` (`3ac5569`), và khóa tập `v7` hoàn toàn mới (`df4716a`) trước khi chạy xác nhận vòng 2.

## 3. Chỉ số nghiệm thu kỹ thuật trên `v7` (`extractor 1.7`, `n=210`)

| Luật | Trạng thái | TP / FP / FN | Precision (95% Wilson CI) | Recall (95% Wilson CI) | F1 | Macro F1 | Evidence hợp lệ |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| `FIN_R03` (`n=105`) | `PRESENT` | 35 / 0 / 0 | 100.00% `[90.11%, 100.0%]` | 100.00% `[90.11%, 100.0%]` | 100.00% | **100.00%** | 105/105 (100%) |
| `FIN_R03` (`n=105`) | `EXCLUDED` | 35 / 0 / 0 | 100.00% `[90.11%, 100.0%]` | 100.00% `[90.11%, 100.0%]` | 100.00% | — | — |
| `FIN_R03` (`n=105`) | `UNKNOWN` | 35 / 0 / 0 | 100.00% `[90.11%, 100.0%]` | 100.00% `[90.11%, 100.0%]` | 100.00% | — | — |
| `FIN_R04` (`n=105`) | `PRESENT` | 35 / 0 / 0 | 100.00% `[90.11%, 100.0%]` | 100.00% `[90.11%, 100.0%]` | 100.00% | **100.00%** | 105/105 (100%) |
| `FIN_R04` (`n=105`) | `EXCLUDED` | 35 / 0 / 0 | 100.00% `[90.11%, 100.0%]` | 100.00% `[90.11%, 100.0%]` | 100.00% | — | — |
| `FIN_R04` (`n=105`) | `UNKNOWN` | 35 / 0 / 0 | 100.00% `[90.11%, 100.0%]` | 100.00% `[90.11%, 100.0%]` | 100.00% | — | — |

## 4. Tự phản biện cuối cùng (Quality Critique)

- **Test PASS nhưng nghiệp vụ còn mở:** 16 ca `NEEDS_EDIT` từ `CODEX_REVIEW.md` vẫn giữ nguyên trên `v3`/`challenge_v1` để chờ chủ dự án chốt adjudication ([FIN_TRUST_LABEL_REVIEW_CONSOLIDATED.md](FIN_TRUST_LABEL_REVIEW_CONSOLIDATED.md)).
- **Giới hạn độ phủ thực địa:** Grammar `fin_investment_grammar.py` vẫn là tập mẫu mệnh đề có biên; các cách diễn đạt tự nhiên hoàn toàn mới ngoài các họ ngữ pháp đã hỗ trợ sẽ rơi về `UNKNOWN` (an toàn không báo nhầm, nhưng không thể suy recall ngoài đời từ `100%` trên `v7`).
- **Tính độc lập của dữ liệu:** `v7` (210 ca) hoàn toàn tách văn bản khỏi mọi tập trước, nhưng do cùng AI tạo và đánh giá, nên kết quả chỉ có giá trị nghiệm thu kỹ thuật nội bộ trên dữ liệu mô phỏng.
- **Không lạm dụng `UNKNOWN` / không rò hiệu năng:** `PRESENT Recall = 100%` và `UNKNOWN Recall = 100%` trên `v7`; kiểm thử văn bản dài (>5.000 ký tự) hoàn tất `< 250ms` không có regex backtracking.

## 5. Lệnh tái hiện & Danh sách commit

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"; $env:PSYCOPG_IMPL="python"
.venv\Scripts\python.exe -m pytest -q -m "not integration"
.venv\Scripts\python.exe -m eng01.architecture_check
.venv\Scripts\python.exe scripts/evaluate_fin_scope.py reports/FIN_TRUST_HARDENING_V1_7_RESULTS.json --fixture tests/fixtures/fin_trust_hardening_v7 --require-conformance
```

- `b2a7755`: `docs(rulebase): audit extractor 1.5 and consolidate 80-label review`
- `67fa5c4`: `test(rulebase): lock hardening v1.6 dev contrasts for 7 root-cause bugs`
- `4157e2c`: `fix(core): harden FIN03/04 scope pipeline and fix 7 root-cause bugs`
- `4315d38`: `test(rulebase): lock 210-case hardening confirmation set before run`
- `0eecd6a`: `test(rulebase): record hardening v1.6 confirmation residuals (206/210)`
- `3ac5569`: `fix(core): cover training-only tail frames in FIN03/04 scope`
- `df4716a`: `test(rulebase): lock fresh 210-case v7 confirmation set before run`
