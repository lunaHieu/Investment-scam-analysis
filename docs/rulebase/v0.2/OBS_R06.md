# OBS_R06 — Người dùng khai đã nhận khoản rút tiền

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `WITHDRAWAL_RECEIPT_REPORTED`. Vai trò: `OBSERVATION_ONLY`.
- Slot bắt buộc khi kết luận PRESENT: `reporting_actor`, `investment_target`, `withdrawal_receipt_claim`.
- Điều kiện/guard: Luôn giữ mức được khai/hiện vật; chưa bank-confirmed. Không tự nhận giao dịch đã thực hiện thật.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Người dùng kể đã nhận khoản rút thử từ gói A.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Giao diện chỉ hiển thị nút rút thành công, chưa có lời khai đã nhận tiền hoặc căn cứ độc lập.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Không có severity để tự miễn cổng hoặc ép nhãn.
Không có hệ số tăng điểm mới.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S03 — FBI / IC3](https://www.ic3.gov/CrimeInfo/Investment); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S04 — SEC / Investor.gov](https://www.investor.gov/protect-your-investments/fraud/types-fraud/relationship-investment-scam); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
