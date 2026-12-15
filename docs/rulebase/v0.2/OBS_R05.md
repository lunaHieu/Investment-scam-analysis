# OBS_R05 — Dùng lợi nhuận hiển thị/lời chứng thực để chào mời

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `PROMOTIONAL_PROFIT_OR_TESTIMONIAL`. Vai trò: `OBSERVATION_ONLY`.
- Slot bắt buộc khi kết luận PRESENT: `promotional_context`, `speaker_or_display`, `profit_or_testimonial_claim`.
- Điều kiện/guard: Nhận diện việc dùng lời chứng thực/hiển thị lợi nhuận, không tự xác nhận nội dung giả. Không phân tích deepfake hoặc dùng mọi chữ AI/bot thành fraud.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Trong lời mời gói A, bên gửi dùng ảnh lãi và lời người khác để thúc người nhận nạp vốn.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Báo cáo lịch sử có nguồn, phương pháp và cảnh báo rủi ro, chưa có lời chào mời.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Không có severity để tự miễn cổng hoặc ép nhãn.
Không có hệ số tăng điểm mới.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S04 — SEC / Investor.gov](https://www.investor.gov/protect-your-investments/fraud/types-fraud/relationship-investment-scam); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S02 — SEC / Investor.gov](https://www.investor.gov/protect-your-investments/fraud/how-avoid-fraud/red-flags-investment-fraud-checklist); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
