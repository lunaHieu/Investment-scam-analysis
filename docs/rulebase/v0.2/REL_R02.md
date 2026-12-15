# REL_R02 — Khai nhận khoản rút rồi xuất hiện yêu cầu nạp vốn lớn hơn

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `REL_R02`. Vai trò: `RELATION_ONLY`.
- Slot bắt buộc khi kết luận PRESENT: `same_investment_target`, `actor_link`, `supporting_evidence_ids`, `provenance`.
- Điều kiện/guard: Tên quan hệ mô tả chuỗi được khai, không kết luận mồi nhử/chủ ý. So amount cùng currency, không tự đặt tỷ lệ hoặc coi lời khai là bank-confirmed.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Cùng gói A: khai nạp 1 triệu, khai đã nhận rút thử; sau đó bên mời thúc nạp 10 triệu.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Hai gói khác nhau; thiếu số tiền/đồng tiền để so lớn hơn; hoặc chỉ thấy lợi nhuận trên màn hình.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Không có severity để tự miễn cổng hoặc ép nhãn.
Không có hệ số tăng điểm mới.
Yêu cầu thứ tự thời gian: True. List order/recorded time không thay thế event time; hai DATE cùng ngày hoặc thời gian UNKNOWN không chứng minh trước/sau.

## Nguồn và điều kiện phát hành

- [RB-S03 — FBI / IC3](https://www.ic3.gov/CrimeInfo/Investment); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S13 — SSI](https://www.ssi.com.vn/tin-tuc/tin-tuc-chung/nhan-dien-va-phong-tranh-cac-hinh-thuc-lua-dao-dau-tu); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
