# CTX_R06 — Yêu cầu chuyển tiền cá nhân/bên thứ ba

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `INVESTMENT_PAYMENT_RECIPIENT`. Vai trò: `GAP_FILLING_ONLY`.
- Slot bắt buộc khi kết luận PRESENT: `recipient_claim`, `recipient_basis`.
- Điều kiện/guard: Không auto-confirm sự thật từ text. Cùng fact không cộng lại; nhiều nguồn sao chép không là bằng chứng độc lập. Delta baseline bị tắt và chưa được validation.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Chỉ hỏi các slot còn thiếu; câu trả lời được lưu với provenance và liên kết fact cũ nếu có.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Dữ liệu đã có không cần hỏi lại; UNKNOWN/SKIPPED không tạo delta. Người dùng nói đã kiểm tra không thành xác minh chính thức.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Không có severity để tự miễn cổng hoặc ép nhãn.
Delta baseline: 0.18; UNVALIDATED_BASELINE_DISABLED. CTX chỉ hỏi slot thiếu, không ghi đè fact/source hoặc áp delta lần hai.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S02 — SEC / Investor.gov](https://www.investor.gov/protect-your-investments/fraud/how-avoid-fraud/red-flags-investment-fraud-checklist); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S01 — Bộ Công an](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-thong-qua-cac-hoi-nhom-nhom-chat-dau-tu-chung-khoan-d2-t38878); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
