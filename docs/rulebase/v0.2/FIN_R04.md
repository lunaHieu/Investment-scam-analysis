# FIN_R04 — Chuyển tiền vào tài khoản cá nhân

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `INVESTMENT_PAYMENT_RECIPIENT`. Vai trò: `CANDIDATE_SIGNAL`.
- Slot bắt buộc khi kết luận PRESENT: `payment_request`, `investment_target`, `recipient_claim`, `recipient_basis`.
- Điều kiện/guard: Chỉ ghi nhận căn cứ người nhận được khai là cá nhân/bên thứ ba. Không suy từ tên/NER/số tài khoản; tên công ty/quỹ không chứng minh an toàn.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Để nạp vốn gói A, chuyển cho người nhận được bên mời giới thiệu là tài khoản cá nhân của họ.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Chỉ có một chuỗi số tài khoản; chưa có yêu cầu đầu tư hoặc thông tin loại người nhận.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Severity baseline/thiết kế: HIGH. Chưa cấp quyền cho detector ảnh hưởng hai cổng; support-only không phát RuleMatch tác động policy.
Không có hệ số tăng điểm mới.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S02 — SEC / Investor.gov](https://www.investor.gov/protect-your-investments/fraud/how-avoid-fraud/red-flags-investment-fraud-checklist); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S01 — Bộ Công an](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-thong-qua-cac-hoi-nhom-nhom-chat-dau-tu-chung-khoan-d2-t38878); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
