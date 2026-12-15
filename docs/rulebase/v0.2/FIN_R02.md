# FIN_R02 — Cam kết bảo toàn vốn hoặc bao lỗ

Version thiết kế: eng01-rulebase-0.2.0. Trạng thái: DEFINITION_ONLY; enabled=false; policy_eligible=false. Chất lượng và prevalence: NOT_EVALUATED.

## Điều kiện khớp

- Concept: `CAPITAL_PROTECTION_GUARANTEE`. Vai trò: `CANDIDATE_SIGNAL`.
- Xác định bên mời đầu tư (`promoter`) và khoản đầu tư cụ thể (`investment_target`).
- Chính bên mời đưa ra lời bảo đảm giữ vốn, hoàn vốn hoặc chịu lỗ cho nhà đầu tư (`guarantee_scope`). Lời bảo đảm phải gắn với khoản đầu tư đang xét.
- Lưu câu gốc có lời mời và cam kết, vị trí code point và nguồn cung cấp. Nếu thiếu chủ thể, đối tượng hoặc phạm vi cam kết, nhãn rà soát là `UNKNOWN`.

## Trường hợp loại trừ

- Phủ định cam kết hoặc nêu khả năng mất vốn. Ví dụ, “Chúng tôi không cam kết bao lỗ.”
- Câu cảnh báo, giả định hoặc lời kể chỉ nhắc lại cụm từ bao lỗ. Nếu hồ sơ có tin nhắn gốc của bên mời, đánh giá tin nhắn đó theo điều kiện khớp.
- Mô tả cơ chế bảo vệ vốn có điều kiện hoặc theo hợp đồng. Nếu điều kiện bị cắt khỏi đoạn trích, giữ `UNKNOWN` để rà phần còn thiếu.
- Chỉ dự báo lợi nhuận hoặc nêu kết quả lịch sử. Các trường hợp này thiếu cam kết về vốn hoặc khoản lỗ.

## Ví dụ thiết kế

Các ví dụ là dữ liệu tổng hợp. Bộ ca thí điểm có mẫu khớp, phủ định và kiểm tra vị trí trên nguồn gốc.

- Candidate cần đánh giá: Hãy đầu tư gói A, chúng tôi bảo đảm hoàn đủ vốn và chịu toàn bộ khoản lỗ.
- Negative hoặc UNKNOWN cần tách theo điều kiện: Không có bên nào cam kết bao lỗ cho khoản đầu tư này.
- Biến thể bổ sung bắt buộc: tiếng Việt tổ hợp/không dấu, emoji/whitespace, đổi speaker, đảo phủ định, cùng nội dung dưới dạng cảnh báo và bản sao nguồn. Mỗi biến thể cần nhãn observation và span riêng trước khi đưa vào suite.

## Tác động và giới hạn

**Mức cảnh báo thiết kế `HIGH`.** Lời hứa chịu lỗ hoặc bảo toàn vốn có thể khiến người đọc đánh giá thấp rủi ro trước khi quyết định đầu tư. Câu giải thích đề xuất là “Bên mời cam kết bảo toàn vốn hoặc chịu lỗ cho khoản đầu tư này. Hãy đối chiếu phạm vi cam kết và điều khoản hợp đồng qua nguồn độc lập.”

Detector thí điểm tạo ứng viên để rà soát. Luật đang tắt trong catalog, quyền tác động đến hai cổng quyết định và P1/P2 đang chờ kết quả đánh giá.

## Nguồn và điều kiện phát hành

- RB-S02 liệt kê lời chào mời đầu tư được quảng bá là không có rủi ro và các lời hứa bảo đảm sinh lời trong nhóm dấu hiệu cần xem xét. [SEC / Investor.gov](https://www.investor.gov/protect-your-investments/fraud/how-avoid-fraud/red-flags-investment-fraud-checklist)
- RB-S13 cung cấp bối cảnh tiếng Việt về lời mời đầu tư hứa bao lời hoặc loại bỏ rủi ro. [SSI](https://www.ssi.com.vn/tin-tuc/tin-tuc-chung/nhan-dien-va-phong-tranh-cac-hinh-thuc-lua-dao-dau-tu)

Nguồn hỗ trợ việc rà thiết kế trong phạm vi đã ghi, không xác nhận detector đúng hoặc luật có độ phổ biến cụ thể. Activation cần implementation/config có version, corpus gán nhãn độc lập, holdout/error review/operating point và source review theo [protocol](EVALUATION.md). Reviewer: PENDING_PROJECT_REVIEW; chưa có xác nhận chuyên gia bên ngoài.
