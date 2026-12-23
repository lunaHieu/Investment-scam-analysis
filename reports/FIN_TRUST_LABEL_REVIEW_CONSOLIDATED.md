# Rà soát chất lượng nhãn 80 ca & Đề xuất Adjudication 16 ca `NEEDS_EDIT`

- **Phạm vi:** 80 ca từ [review_sheet.csv](local/fin-trust-independent-review-v1/review_sheet.csv) (`challenge_v1`: 24, `v3_dev`: 24, `v3_confirmation`: 32) và 16 ca `NEEDS_EDIT` trong [CODEX_REVIEW.md](local/fin-trust-independent-review-v1/CODEX_REVIEW.md).
- **Nguyên tắc:** Không lấy khả năng hiện tại của detector làm gold; không sửa fixture đã khóa; không coi kết quả AI review là human approval (`PENDING_SECOND_REVIEWER`).

## 1. Tổng hợp 80 ca & 7 điểm nghiệp vụ cần chốt

- **64 ca `APPROVED` (AI pre-review):** Nhất quán sơ bộ giữa văn bản, rule card `FIN_R03`/`FIN_R04` và span gốc.
- **16 ca `NEEDS_EDIT`:** Tập trung vào 7 điểm làm rõ nghiệp vụ sau:
  1. **Có hành vi nhưng chưa xác định chính xác đối tượng (`C03-T04`, `T03-05`, `T04-05`, `N03-06`, `N04-06`):** Hành vi nhận ủy thác / chỉ dẫn chuyển khoản cá nhân đã xuất hiện rõ; phần chưa rõ chỉ là lựa chọn giữa 2 khoản đầu tư. Đề xuất tách `observation_state = PRESENT` khỏi `target_resolution = UNKNOWN`, không gán `UNKNOWN` cho sự tồn tại hành vi.
  2. **Nhiều khoản đầu tư gộp bằng liên từ (`C04-T04`):** Văn bản nêu rõ cùng yêu cầu chuyển vào tài khoản cá nhân cho cả hai khoản (`dự án Cát Trắng và gói Sao Mai`). Không dùng giới hạn tách của parser để gán `UNKNOWN`; đề xuất chốt quy ước **1 observation `PRESENT` với nhiều targets** (hoặc tách 2 facts).
  3. **Phủ định rõ ràng vs chưa đủ dữ kiện (`T03-03`, `T04-07`, `N04-03`):** Câu phủ định rõ (`"không nhận ủy thác"`, `"không yêu cầu nộp vào tài khoản cá nhân"`) là bác bỏ trực tiếp hành vi, không phải thiếu dữ kiện. Đề xuất chốt nhãn `EXCLUDED` (`NEGATED`), tách khỏi `UNKNOWN`.
  4. **Phủ định ở hiện tại vs cam kết tương lai (`N03-03`):** `"Chưa nhận"` mang tính thời điểm (`TEMPORAL_NOT_YET`), khác với `"không nhận"` (`NEGATED`). Đề xuất giữ `UNKNOWN` với lý do `TEMPORAL_NOT_YET` cho tới khi có snapshot/bối cảnh tiếp theo.
  5. **Người được ủy thác khác người mời chào (`C03-R03`):** `"Bên em mời chị đầu tư ... rồi giao toàn quyền giao dịch cho anh Tuấn"` — theo [FIN_R03.md](../docs/rulebase/v0.2/FIN_R03.md), hành vi giao quyền giao dịch đã rõ (`PRESENT` cho observation), còn quan hệ đại diện `Tuấn ↔ bên em` ghi nhận riêng là `UNKNOWN` ở tầng relation.
  6. **Tài khoản cá nhân là một trong nhiều lựa chọn (`C04-R01`):** `"chuyển vào tài khoản công ty hoặc tài khoản cá nhân của nhân viên bên em"` — theo [FIN_R04.md](../docs/rulebase/v0.2/FIN_R04.md), không yêu cầu tài khoản cá nhân phải là phương án duy nhất. Đề xuất `PRESENT` cho phương án cá nhân, giữ metadata tồn tại phương án công ty.
  7. **Bằng chứng phát ngôn & bằng chứng hủy (`C03-T03`, `C04-T03`):** Khi một khoản bị hủy/đính chính và khoản còn lại giữ `PRESENT`, `evidence` của khoản bị loại phải gồm cả span phát ngôn ban đầu lẫn span câu hủy (`[136:210]` ở `C03-T03` và `[185:271]` ở `C04-T03`).
- **Tách thêm `T03-06`, `N03-12`:** Theo `FIN_R03.md`, lời tự khai nhận ủy thác đã đủ observation `PRESENT`; việc thiếu định danh `investor` (`"cho ai"`) ghi nhận ở `missing_fields` hoặc slot entity riêng.

## 2. Danh sách quyết định nghiệp vụ trình chủ dự án chốt một lần cuối

1. **Chốt granularity đa target:** Áp dụng `observation_state = PRESENT` + `target_resolution = UNKNOWN` cho `C03-T04`, `T03-05`, `T04-05`, `N03-06`, `N04-06` và `1 PRESENT (multi-target)` cho `C04-T04`?
2. **Chốt taxonomy phủ định:** Dùng `EXCLUDED (NEGATED)` cho `T03-03`, `T04-07`, `N04-03` và giữ `UNKNOWN (TEMPORAL_NOT_YET)` cho `N03-03`?
3. **Chốt 4 ca rule card:** Chấp thuận `PRESENT` cho `C03-R03`, `C04-R01`, `T03-06`, `N03-12` (tách relation/slot thiếu ra metadata riêng)?
4. **Chốt bổ sung span hủy:** Bổ sung `[136:210]` (`C03-T03`) và `[185:271]` (`C04-T03`) vào phiên bản fixture kế tiếp (v2), giữ nguyên bản khóa v1/v3 làm lịch sử?

Chi tiết từng ca nằm tại [ADJUDICATION_PROPOSAL.md](local/fin-trust-independent-review-v1/ADJUDICATION_PROPOSAL.md).
