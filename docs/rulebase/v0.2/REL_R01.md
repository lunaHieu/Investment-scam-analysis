# REL_R01 — Điều kiện rút được hứa trước khác yêu cầu trả thêm về sau

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `REL_R01`. Vai trò: `RELATION_ONLY`.
- Slot bắt buộc khi kết luận PRESENT: `same_investment_target`, `actor_link`, `supporting_evidence_ids`, `provenance`.
- Điều kiện/guard: So đúng phạm vi và điều kiện lời hứa; không suy mâu thuẫn khi chỉ thiếu một phần hợp đồng.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Cùng gói A: bên mời nói được rút không cần nộp thêm; sau đó yêu cầu đóng phí trước mới mở khóa rút.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Lời hứa có điều kiện công bố từ đầu hoặc không biết thứ tự/không biết có cùng gói đầu tư.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Không có severity để tự miễn cổng hoặc ép nhãn.
Không có hệ số tăng điểm mới.
Yêu cầu thứ tự thời gian: True. List order/recorded time không thay thế event time; hai DATE cùng ngày hoặc thời gian UNKNOWN không chứng minh trước/sau.

## Nguồn và điều kiện phát hành

- [RB-S01 — Bộ Công an](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-thong-qua-cac-hoi-nhom-nhom-chat-dau-tu-chung-khoan-d2-t38878); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S03 — FBI / IC3](https://www.ic3.gov/CrimeInfo/Investment); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S04 — SEC / Investor.gov](https://www.investor.gov/protect-your-investments/fraud/types-fraud/relationship-investment-scam); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
