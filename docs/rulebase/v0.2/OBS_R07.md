# OBS_R07 — Đề nghị thu hồi khoản đầu tư với điều kiện trả trước

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `UPFRONT_INVESTMENT_RECOVERY_OFFER`. Vai trò: `OBSERVATION_ONLY`.
- Slot bắt buộc khi kết luận PRESENT: `recovery_promoter`, `prior_investment_loss_claim`, `upfront_payment_condition`.
- Điều kiện/guard: Chỉ phạm vi thu hồi khoản đầu tư; không gọi mọi phí tư vấn là lừa đảo. Giữ observation hỗ trợ, chưa thêm FIN runtime ID.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Người lạ hứa thu hồi vốn đã mất ở gói A nếu đóng trước phí mở hồ sơ.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Dịch vụ pháp lý có thỏa thuận và phạm vi rõ; không đủ thông tin để kết luận gian lận.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Không có severity để tự miễn cổng hoặc ép nhãn.
Không có hệ số tăng điểm mới.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S07 — FTC](https://consumer.ftc.gov/articles/refund-and-recovery-scams); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S13 — SSI](https://www.ssi.com.vn/tin-tuc/tin-tuc-chung/nhan-dien-va-phong-tranh-cac-hinh-thuc-lua-dao-dau-tu); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
