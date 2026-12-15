# FIN_R05 — Thu phí hoặc thuế trước khi cho rút

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Điều kiện khớp

- Concept: `PAYMENT_REQUIRED_FOR_WITHDRAWAL`. Vai trò: `CANDIDATE_SIGNAL`.
- Xác định chủ thể yêu cầu (`demanding_actor`) từ người nói hoặc vai trò phát lệnh trong nguồn. Xác định khoản vốn, lợi nhuận hoặc tài khoản đầu tư cần rút hay mở khóa (`withdrawal_target`).
- Nguồn thể hiện một yêu cầu nộp thêm phí hoặc thuế từ bên ngoài số dư (`additional_payment`). Yêu cầu này phải là điều kiện bắt buộc để rút hoặc mở khóa đúng khoản đang xét (`conditional_link`).
- Mẫu thí điểm bao phủ cả phí bảo trì khi nó là điều kiện bắt buộc để rút, và câu rút vốn từ ví điện tử khi nêu rõ khoản đầu tư. [Cặp hồi quy 21 và 22](FIN_UNKNOWN_PAIRS.md)
- Lưu nguyên văn yêu cầu trả thêm và mệnh đề điều kiện, cùng vị trí code point và nguồn. Nếu chưa rõ phí được khấu trừ hay phải nộp riêng, giữ `UNKNOWN` để xác minh.

## Trường hợp loại trừ

- Biểu phí rút thông thường hoặc khoản phí được khấu trừ từ số tiền rút.
- Phí tùy chọn, chẳng hạn chọn dịch vụ xử lý nhanh trong khi luồng rút tiêu chuẩn vẫn dùng được.
- Câu phủ định, cảnh báo, giả định hoặc lời kể thiếu chỉ dẫn gốc. Hai câu nhắc phí và rút tiền riêng rẽ chưa đủ chứng minh mối quan hệ bắt buộc.
- Phí cho giao dịch ngoài phạm vi đầu tư, chẳng hạn phí rút tiền từ ví tiêu dùng.

## Ví dụ thiết kế

Các ví dụ là dữ liệu tổng hợp. Bộ ca thí điểm kiểm tra yêu cầu nộp trước, phí khấu trừ và các câu thiếu mối liên hệ.

- Candidate cần đánh giá: Muốn mở khóa khoản đầu tư A để rút, bạn phải nộp thêm phí xử lý trước.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Biểu phí rút được công bố trước và khấu trừ từ số dư; chưa có yêu cầu nộp thêm để mở khóa.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

**Mức cảnh báo thiết kế `HIGH`.** Yêu cầu này đặt người dùng trước quyết định chuyển thêm tiền để lấy lại vốn. Câu giải thích đề xuất là “Nguồn yêu cầu nộp thêm một khoản trước khi cho rút tiền đầu tư. Hãy kiểm tra điều kiện rút và khoản phí qua kênh chính thức trước khi chuyển thêm tiền.”

Detector thí điểm tạo ứng viên để rà soát. Luật đang tắt trong catalog, quyền tác động đến hai cổng quyết định và P1/P2 đang chờ kết quả đánh giá.

## Nguồn và điều kiện phát hành

- RB-S01 mô tả trường hợp yêu cầu người đầu tư nộp thuế hoặc phí sau khi họ muốn rút tiền từ ứng dụng. [Bộ Công an](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-thong-qua-cac-hoi-nhom-nhom-chat-dau-tu-chung-khoan-d2-t38878)
- RB-S03 và RB-S04 mô tả yêu cầu trả thêm tiền làm điều kiện giải phóng khoản đầu tư. [FBI / IC3](https://www.ic3.gov/CrimeInfo/Investment), [SEC / Investor.gov](https://www.investor.gov/protect-your-investments/fraud/types-fraud/relationship-investment-scam)

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
