# URL_R04 — Liên kết rút gọn trong lời mời

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `SHORTENED_LINK_CONTEXT`. Vai trò: `SUPPORT_ONLY`.
- Slot bắt buộc khi kết luận PRESENT: `exact_shortener_host`, `investment_solicitation_context`.
- Điều kiện/guard: Danh sách host cần nguồn/version; không follow redirect. Không biết đích phải giữ UNKNOWN, không gọi link rút gọn là link độc hại.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Bên mời đầu tư gửi URL có host khớp chính xác danh sách dịch vụ rút gọn đã rà.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Chuỗi tên dịch vụ rút gọn xuất hiện trong path của website khác.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Severity baseline/thiết kế: MEDIUM. Chưa cấp quyền cho detector ảnh hưởng hai cổng; support-only không phát RuleMatch tác động policy.
Không có hệ số tăng điểm mới.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S04 — SEC / Investor.gov](https://www.investor.gov/protect-your-investments/fraud/types-fraud/relationship-investment-scam); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S08 — Public Suffix List](https://publicsuffix.org/learn/); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
