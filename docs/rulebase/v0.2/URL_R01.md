# URL_R01 — Giả mạo thương hiệu/tên miền

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `BRAND_DOMAIN_INCONSISTENCY`. Vai trò: `CANDIDATE_SIGNAL`.
- Slot bắt buộc khi kết luận PRESENT: `parsed_host`, `registrable_domain`, `claimed_brand`, `independent_reference`.
- Điều kiện/guard: IDNA/PSL/confusable phải pin version; fuzzy match chỉ sinh candidate. Cần quan hệ tự nhận tổ chức và reference đúng phạm vi, không tự kết luận mạo danh.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Nguồn tự nhận thuộc tổ chức A nhưng host không khớp bộ domain chính thức đã được rà soát của A.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Tên tổ chức A chỉ nằm trong path bài báo trên domain của một tờ báo.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Severity baseline/thiết kế: HIGH. Chưa cấp quyền cho detector ảnh hưởng hai cổng; support-only không phát RuleMatch tác động policy.
Không có hệ số tăng điểm mới.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S05 — FCA](https://www.fca.org.uk/consumers/clone-firms-individuals); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S08 — Public Suffix List](https://publicsuffix.org/learn/); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S09 — Unicode Consortium](https://www.unicode.org/reports/tr39/tr39-34.html); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
