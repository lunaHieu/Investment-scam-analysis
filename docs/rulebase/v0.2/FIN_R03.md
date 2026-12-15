# FIN_R03 — Kéo vốn hoặc ủy thác nhóm kín

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `DELEGATED_OR_DIRECTED_INVESTMENT`. Vai trò: `CANDIDATE_SIGNAL`.
- Slot bắt buộc khi kết luận PRESENT: `promoter`, `investment_action`, `delegated_control_or_order`.
- Điều kiện/guard: Phải có hành vi ủy thác/quyền giao dịch/hướng dẫn đặt lệnh; nhóm kín và liên hệ lạ là các quan sát khác, không đủ để kết luận.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Chuyển vốn vào gói A để đội của tôi giao dịch thay bạn theo lệnh trong nhóm.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Nhóm kín này chỉ học kiến thức, không nhận tiền hoặc giao dịch thay thành viên.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Severity baseline/thiết kế: MEDIUM. Chưa cấp quyền cho detector ảnh hưởng hai cổng; support-only không phát RuleMatch tác động policy.
Không có hệ số tăng điểm mới.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S06 — FINRA](https://www.finra.org/investors/insights/investment-group-imposter-scams); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S13 — SSI](https://www.ssi.com.vn/tin-tuc/tin-tuc-chung/nhan-dien-va-phong-tranh-cac-hinh-thuc-lua-dao-dau-tu); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
