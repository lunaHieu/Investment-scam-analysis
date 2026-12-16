# Nguồn nghiên cứu điều chỉnh phạm vi ENG01

Ngày tra cứu: 13/12/2026, Asia/Saigon. Phục vụ [phương án phạm vi](../proposals/2026-12-13-scope-and-evaluation-proposal.md). Nguồn công khai được đọc bằng công cụ web; không tải dataset/model, không đăng ký tài khoản sàn hoặc thực hiện giao dịch. Các nhận định thiết kế trong phương án là đề xuất của người phân tích, không phải yêu cầu do nguồn bên ngoài ban hành cho ENG01.

## S0 — Kế hoạch dự án nội bộ hiện có

[Kế hoạch dự án ENG01](../context/project-proposal.md), tên đề tài, §2.1, §4 và §5. Tên tập trung lừa đảo đầu tư trực tuyến; mục tiêu hiện ưu tiên trước quyết định đầu tư, đầu vào text/URL/cam kết tài chính. Dữ liệu hành vi tài khoản chưa thuộc phần bắt buộc. Bản đang đọc là Markdown chuyển từ Word, không tự chứng minh trạng thái đã được nhóm dự án duyệt.

## S1 — Bộ Công an, 04/05/2024

[Cảnh báo thủ đoạn lừa đảo thông qua các hội nhóm, nhóm chat đầu tư chứng khoán](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-thong-qua-cac-hoi-nhom-nhom-chat-dau-tu-chung-khoan-d2-t38878). Trạng thái: READ. Locator: phần mô tả các bước thủ đoạn, từ nhóm giả danh đến nạp/rút và đòi thêm phí.

Nguồn mô tả người mời tự nhận thuộc tổ chức có tên tuổi, dùng giấy tờ và thông tin có vẻ hợp lệ, tạo lợi nhuận hiển thị để khuyến khích nạp thêm rồi đặt điều kiện khi rút. Người nhận tiền có thể mang tên công ty/quỹ; điều này phản bác cách giả định chỉ tài khoản cá nhân mới đáng xem xét. Có cơ sở để phân tích quan hệ giữa lời hứa và yêu cầu sau đó. Không có precision của detector hoặc tần suất đại diện cho từng rule.

## S2 — Bộ Công an, 02/05/2025

[Cảnh báo thủ đoạn dụ dỗ tham gia đầu tư tài chính, sàn chứng khoán, tiền ảo trên không gian mạng](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-du-do-tham-gia-dau-tu-tai-chinh-san-chung-khoan-tien-ao-tren-khong-gian-mang-d22-t44828). Trạng thái: READ. Locator: phần phương thức thủ đoạn.

Nguồn mô tả tạo quan hệ với người được tiếp cận trước khi chuyển sang lời mời đầu tư và gây khó khi rút. Hỗ trợ xem xét lịch sử nội dung trong một case thay vì chỉ một câu độc lập. Không chứng minh tất cả trường hợp theo cùng thứ tự, cũng không xác nhận chất lượng mô hình phân tích hội thoại.

## S3 — SEC Investor.gov, Relationship Investment Scams

[Relationship Investment Scams — Protect Yourself](https://www.investor.gov/protect-your-investments/fraud/types-fraud/relationship-investment-scam). Trạng thái: READ; trang không dùng ngày xuất bản suy đoán. Locator: phần nền tảng giả/hiển thị giao dịch và phần yêu cầu thêm tiền để giải phóng khoản tiền.

Nguồn nêu việc tạo vẻ hợp lệ qua website/app và dữ liệu giao dịch hiển thị, cùng yêu cầu khoản phí/thuế khi người dùng muốn rút. App ở cửa hàng phổ biến không tự chứng minh hoạt động hợp lệ. Đây là cơ sở phân biệt observation trên giao diện/lời kể với giao dịch thật, và giữ trạng thái chưa xác minh. Không dùng nguồn Mỹ để tự kết luận giấy phép ở Việt Nam.

## S4 — FTC Consumer Advice, Investment Scams

[Investment Scams](https://consumer.ftc.gov/articles/investment-scams). Trạng thái: READ. Locator: What To Know / Signs / Research Investment Opportunities.

Nguồn bao quát nhiều sản phẩm đầu tư và các cách chào mời như hứa dễ sinh lời, ít rủi ro, chương trình chuyên gia và lời kể thành công. Dùng để phân biệt phạm vi thủ đoạn đầu tư với phạm vi sản phẩm tài chính đơn lẻ. Nguồn cảnh báo không phải nhãn huấn luyện cho mọi nội dung có từ đầu tư/lợi nhuận.

## S5 — Nghiên cứu Crimson, ACM Web Conference 2025

M. Muzammil, A. Pitumpe, X. Li, A. Rahmati, N. Nikiforakis. *The Poorest Man in Babylon: A Longitudinal Study of Cryptocurrency Investment Scams*. [Bản tác giả](https://www.securitee.org/files/crimson_www2025.pdf), [DOI](https://doi.org/10.1145/3696410.3714588). Trạng thái: READ bản tác giả, 12 trang; DOI là locator thư mục, không tuyên bố đã đọc toàn văn từ ACM.

Locator: §2.2–2.4, hình pipeline và §5 Limitations. Hệ thống nghiên cứu website đầu tư crypto dùng nội dung được thu thập, OCR và phân loại hỗ trợ LLM; có thành phần đăng ký/đăng nhập để tìm dữ liệu sau xác thực và phân tích ví. Phạm vi và dữ liệu khác với việc người dùng nộp tin nhắn tiếng Việt. Dùng làm căn cứ tách phân tích URL, nội dung trang và điều tra hoạt động sau đăng nhập; không sao chép toàn bộ pipeline vào ENG01 và không chuyển số liệu của bài thành kết quả ENG01. Tác giả cũng nêu hạn chế liên quan phân loại và truy cập trang.

## S6 — FCA Synthetic Data Expert Group, 08/2025

[Generating and Using Synthetic Data for Models in Financial Services: Governance Considerations](https://www.fca.org.uk/publication/corporate/synthetic-data-models-financial-services-governance.pdf). Trạng thái: READ, 46 trang PDF. Locator: §4.7–4.20, §4.39–4.45; trang PDF 28–33.

Nguồn phân biệt tương đồng thống kê với chất lượng sử dụng downstream; đề cập Train-Synthetic-Test-Real và nguy cơ leakage/không khớp cấu trúc khi đánh giá. Dùng để tách kiểm thử phần mềm bằng mock khỏi xác nhận chất lượng ngoài thực tế. Không đòi ENG01 phải có dữ liệu ngân hàng thật; nếu thiếu dữ liệu thật tương ứng thì giới hạn suy luận phải được công bố. Đây là thảo luận governance, không phải chứng nhận dataset mô phỏng của dự án.

## S7 — NIST AI RMF 1.0, 2023

[Bản công bố AI RMF 1.0](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10), [phần Valid and Reliable](https://airc.nist.gov/airmf-resources/airmf/3-sec-characteristics/). Trạng thái: READ. Locator: §3.1 và nội dung explainability/transparency trong cùng trang.

Nguồn nhấn mạnh đánh giá theo mục đích sử dụng và điều kiện triển khai, bao gồm validity/reliability và khả năng giải thích. Dùng để yêu cầu phép đo đúng claim của từng phần và không đánh đồng demo chạy được với khái quát hóa. Trang có nhắc tài liệu mới hơn/draft; phương án này chỉ viện dẫn phần AI RMF 1.0 đã xác định, không suy draft thành chuẩn bắt buộc.

## S8 — OWASP SSRF Prevention Cheat Sheet

[Server Side Request Forgery Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html). Trạng thái: READ. Locator: Application and Network protections; redirects/IP/domain validation.

Nếu sau này server tải URL người dùng gửi, parse hợp lệ không tự đủ để bảo đảm an toàn của đích truy cập. Dùng làm căn cứ để tách optional public-page fetch khỏi normalizer hiện tại và kiểm tra redirect/network bounds trong feature đó. Không cần cài hoặc triển khai fetch trong lần nghiên cứu phạm vi.

## Nguồn không dùng để làm bằng chứng chính

- Trang danh mục [khuyến cáo UBCKNN](https://ssc.gov.vn/webcenter/portal/ubck/pages_r/m/nhadautu/khuyencaonhadautu) chỉ trả thông báo cần JavaScript trong lần mở: ACCESS_LIMITED. Snippet tìm kiếm không thay thế nội dung đã đọc; không lấy các claim cụ thể từ snippet làm căn cứ kết luận.
- Một URL cẩm nang trên miền phụ Báo Chính phủ và URL FBI không có query không đọc được trong công cụ: không dùng chúng để bổ sung số liệu hoặc kết luận còn thiếu. Không xem lỗi truy cập là website không tồn tại.
- Không sử dụng bài SEO, lời quảng cáo model, nội dung tổng hợp trên mạng xã hội hoặc search result counts làm ước lượng prevalence.

## Cách dùng nguồn trong báo cáo

Các cảnh báo tạo căn cứ cho taxonomy/observation, không xác nhận severity/trọng số/precision. Nghiên cứu website không tự đại diện tin nhắn tiếng Việt hoặc mọi sàn. FCA/NIST cung cấp nguyên tắc đánh giá, không thay kết quả thực nghiệm. Khi đưa tài liệu vào KB thật vẫn phải kiểm tra quyền dùng, locator, nội dung, checksum và publish/review theo cơ chế dự án.
