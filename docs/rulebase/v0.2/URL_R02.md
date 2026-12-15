# URL_R02 — TLD và ngữ cảnh tài chính

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `URL_SUFFIX_CONTEXT`. Vai trò: `SUPPORT_ONLY`.
- Slot bắt buộc khi kết luận PRESENT: `parsed_host`, `investment_context`, `dated_reference_feature`.
- Điều kiện/guard: Chưa có danh sách TLD rủi ro đủ căn cứ cho ENG01. Không tạo blacklist từ ví dụ; chỉ SUPPORT_ONLY và không phát RuleMatch ảnh hưởng policy.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Ghi nhận suffix của một URL trong lời mời đầu tư để đánh giá đặc trưng sau.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Chỉ có suffix .top hoặc .vip, không có dữ liệu nền/nhãn để suy rủi ro.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Severity baseline/thiết kế: MEDIUM. Chưa cấp quyền cho detector ảnh hưởng hai cổng; support-only không phát RuleMatch tác động policy.
Không có hệ số tăng điểm mới.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S08 — Public Suffix List](https://publicsuffix.org/learn/); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S10 — Muzammil et al. / WWW 2025](https://www.securitee.org/files/crimson_www2025.pdf); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
