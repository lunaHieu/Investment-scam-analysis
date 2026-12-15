# OBS_R04 — Tự nhận danh tính tổ chức/chuyên gia

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `CLAIMED_INSTITUTIONAL_IDENTITY`. Vai trò: `OBSERVATION_ONLY`.
- Slot bắt buộc khi kết luận PRESENT: `speaker_or_page`, `claimed_entity`, `claimed_role`.
- Điều kiện/guard: Chỉ CLAIMED; logo/chứng chỉ/screenshot không thành xác minh. Đối chiếu cần đúng entity/product/jurisdiction/time.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Trang cung cấp tự nhận là kênh của quỹ A và bên chat tự nhận làm việc cho quỹ đó.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Bài báo chỉ nhắc tên quỹ A, không tự nhận thuộc quỹ.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Không có severity để tự miễn cổng hoặc ép nhãn.
Không có hệ số tăng điểm mới.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S05 — FCA](https://www.fca.org.uk/consumers/clone-firms-individuals); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S06 — FINRA](https://www.finra.org/investors/insights/investment-group-imposter-scams); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
