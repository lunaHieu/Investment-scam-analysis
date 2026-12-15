# REL_R03 — Thông tin tổ chức được tự nhận và quan hệ người nhận tiền cần đối chiếu

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `REL_R03`. Vai trò: `RELATION_ONLY`.
- Slot bắt buộc khi kết luận PRESENT: `same_investment_target`, `actor_link`, `supporting_evidence_ids`, `provenance`.
- Điều kiện/guard: Không tự gọi là mạo danh chỉ vì khác tên/cá nhân/ví. Cần entity resolution, phạm vi reference và giải thích quan hệ thụ hưởng; thiếu thì UNKNOWN.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Cùng giao dịch A: lời mời tự nhận quỹ A nhưng yêu cầu trả cho bên B; reference phù hợp không hỗ trợ quan hệ B đại diện A.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Khác tên nhưng có đại lý/đơn vị thanh toán hợp lệ; chưa rõ pháp nhân hoặc reference không bao phủ.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Không có severity để tự miễn cổng hoặc ép nhãn.
Không có hệ số tăng điểm mới.
Yêu cầu thứ tự thời gian: False. List order/recorded time không thay thế event time; hai DATE cùng ngày hoặc thời gian UNKNOWN không chứng minh trước/sau.

## Nguồn và điều kiện phát hành

- [RB-S02 — SEC / Investor.gov](https://www.investor.gov/protect-your-investments/fraud/how-avoid-fraud/red-flags-investment-fraud-checklist); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S05 — FCA](https://www.fca.org.uk/consumers/clone-firms-individuals); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
