# OBS_R03 — Yêu cầu cài ứng dụng đầu tư và tuyến cài đặt

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Quan sát và điều kiện

- Concept: `APP_INSTALL_SOURCE`. Vai trò: `OBSERVATION_ONLY`.
- Slot bắt buộc khi kết luận PRESENT: `requesting_actor`, `investment_app`, `installation_route`.
- Điều kiện/guard: APK/beta/off-store là tuyến cài khai báo, không kết luận malware. Trong store cũng không xác nhận an toàn.
- Bằng chứng phải có Source gốc, locator, ngữ cảnh phát ngôn và provenance. Phân biệt lời mời, phủ định, cảnh báo, trích dẫn, giả định và lời kể. Chưa đọc đủ phạm vi hoặc thiếu liên kết bắt buộc trả UNKNOWN; không dùng thiếu dữ liệu làm ABSENT.

## Ví dụ thiết kế

**SYNTHETIC_DESIGN_EXAMPLE — chưa chạy detector, không phải case thật.**

- Candidate cần đánh giá: Bên mời gói A yêu cầu cài file APK gửi trực tiếp để nạp vốn.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Người dùng chỉ nói đã cài app, chưa biết nguồn cài hoặc nhà phát triển.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

Không tự sửa P1/P2. Không có severity để tự miễn cổng hoặc ép nhãn.
Không có hệ số tăng điểm mới.
Không suy thời gian, người nhận, tính hợp pháp hoặc giao dịch thật khi nguồn không cho biết.

## Nguồn và điều kiện phát hành

- [RB-S12 — FBI / IC3](https://www.ic3.gov/PSA/2023/PSA230814); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).
- [RB-S13 — SSI](https://www.ssi.com.vn/tin-tuc/tin-tuc-chung/nhan-dien-va-phong-tranh-cac-hinh-thuc-lua-dao-dau-tu); locator và giới hạn ở [source register](../../research/2026-12-14-rulebase-sources.md).

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
