# MFI_06_Prototype_v0.9

> Bản chuyển Markdown ngày 13/12/2026 từ `MFI_06_Prototype_v0.9.html`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `11d6b3e95db665b8604c4ca237dab4d4db15cdd84a231e403a46b8c5d8680e97`.

[Phụ lục đầy đủ dữ liệu/mã nhúng và sơ đồ](<MFI_06_Prototype_v0.9_embedded.md>)

**Phạm vi v0.9:** Agent V2 tập trung, KN-First, ngân sách 0–1 lần LLM/analysis_id và duyệt kb_candidates là yêu cầu thiết kế cam kết v0.9. COMMITTED_V09 không đồng nghĩa đã triển khai hoặc nghiệm thu. Prototype chỉ mô phỏng cục bộ. Feedback opt-in (CaseFeedback) là phần mở rộng P2 riêng; P2 Shadow là tên điểm ngữ cảnh, không phải mức ưu tiên phạm vi.



Có cập nhật mới ↓





### Thêm bằng chứng vào phiên



Ảnh, audio, video, text hoặc HTML · không gửi ra ngoài











## Các tình huống được định nghĩa trong prototype

> Phần này trích chuỗi mô tả từ JavaScript, không chạy prototype. Các màn hình sản phẩm, Research Workspace, Knowledge Admin và MLOps/Operations chỉ là mô phỏng. Toàn bộ logic giao diện nằm trong phụ lục mã nguồn nhúng.

| Mã | Tên tình huống | Mô tả nguồn |
| --- | --- | --- |
| normal | Phân tích nhiều nguồn | Có kết quả sớm, cảnh báo và câu hỏi kiểm chứng. |
| phishing | Đường link đáng ngờ | Kết quả URL; chưa kiểm tra nội dung trang. |
| low | Ít dấu hiệu trong dữ liệu mẫu | Không gọi là an toàn tuyệt đối. |
| insufficient | Chưa đủ căn cứ | Đã xử lý nhưng không có điểm thay thế. |
| degraded | Phân tích có giới hạn | Video chỉ đánh giá hình; thiếu âm thanh. |
| partialerror | Một phần phân tích thất bại | Giữ kết quả dùng được, cho thử lại. |
| unavailable | Nguồn chưa được hỗ trợ | Không có mô hình phù hợp trong tình huống mẫu; không tạo điểm thay thế. |
| allerror | Lỗi toàn bộ tác vụ | Không tạo nhãn rủi ro từ lỗi kỹ thuật. |
| extraction | Không trích xuất được | Sửa/nhập thủ công hoặc chỉ dùng media gốc. |
| long | Phân tích kéo dài | Giữ phần đang chờ; thử tiếp tục hoặc dừng. |
| offline | Mất kết nối khi theo dõi | Đọc bản cuối; nối lại cùng lần phân tích. |
| unknown | Chưa rõ đã nhận yêu cầu | Đối soát; không tự tạo tác vụ trùng. |
| cancelerror | Chưa dừng được xử lý | Giữ trạng thái thật; có ngừng theo dõi. |
| assistantError | Trợ lý tạm lỗi | Kết quả phân tích vẫn xem được. |
| storageError | Không lưu được trên thiết bị | Giữ phiên; cho xuất riêng, không báo lưu giả. |
| expired | Lần phân tích hết hạn | Không cập nhật tiếp; phần đã nhận còn đọc được. |
| conflict | Các nguồn chưa thống nhất | Lời khai và dấu hiệu được giữ riêng. |
| text | text | Văn bản |
| url | link | Đường link |
| image | image | Hình ảnh |
| audio | audio | Âm thanh |
| video | video | Video |
| html | code | HTML tĩnh |
