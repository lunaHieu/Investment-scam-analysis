# FIN_R01 — Phiếu rà SMS tiếng Việt v1

Ngày 14/12/2026. Chủ dự án đã duyệt cả 22 nhãn ngày 14/12/2026. Lưu bản đã duyệt ở `reports/local/fin-r01-natural-v1/fin_r01_vi_sms_natural_v1_approved.json` và giữ phiếu Excel sơ bộ trên ổ E. Phiếu và bản JSON đi cùng nằm trong thư mục `reports/local/fin-r01-natural-v1/` để giữ dữ liệu nội dung ngoài repo công khai.

| Nhãn đã duyệt | Số ca | Điều kiện |
| --- | ---: | --- |
| PRESENT | 4 | Tin nhắn nêu lời hứa, tỷ lệ và kỳ tính của cùng khoản |
| UNKNOWN | 8 | Có lời chào liên quan nhưng thiếu tỷ lệ, kỳ tính hoặc căn cứ về tính bảo đảm |
| ABSENT | 10 | Tỷ lệ hoặc nội dung thuộc lãi vay, hoàn tiền, tỷ lệ thắng, lịch sử lợi nhuận hoặc mục đích nằm ngoài FIN_R01 |

Dấu ⟦ ⟧ khoanh đoạn quyết định ở cả ba nhóm. Phiếu có lý do gán, hai cột để đổi nhãn hoặc ghi chú nếu cần và bảng tra mã SMS gốc. Bản JSON giữ vị trí Unicode theo khoảng nửa mở `[start, end)` trên văn bản đã che và vai trò đoạn trích. Các đoạn `EXCLUSION` và `CONTEXT` hỗ trợ rà nhãn tương ứng.

## Nguồn và quyền sử dụng

Bản phát hành *Vietnamese Quality-Assured SMS Scam Dataset* do Trần Nguyễn Thái Tuấn, Lê Hoàng Khang, Nguyễn Minh Tài, Nguyễn Văn Thắng và Mai Hoàng Đỉnh công bố dưới CC BY 4.0. Nhóm phát hành mô tả dữ liệu là SMS thực thu thập có sự đồng ý của người đóng góp. Nhóm dự án có thể truy đúng dòng phát hành qua `message_id`. Bản phát hành không kèm bản ghi nhận tin hoặc nguồn độc lập cho từng dòng, nên nguồn gốc thực tế ở cấp dòng dựa trên mô tả của nhóm phát hành. [Ghi công và mô tả tại phiên bản đã chốt](https://github.com/trannguyenthaituan251209/vietnamese_sms_dataset/blob/464a028878023598e16f2f344ee36f7d5d74257f/README.md) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Đã đọc đủ 2.991 dòng từ tệp theo mã phiên bản `464a028878023598e16f2f344ee36f7d5d74257f`. SHA-256 của tệp nguồn là `710cd7b56ef1b4aa82e72c1be0f46a5c89a5fdce8382b30874b3cea494d16e3e`. [Tệp nguồn theo phiên bản](https://github.com/trannguyenthaituan251209/vietnamese_sms_dataset/blob/464a028878023598e16f2f344ee36f7d5d74257f/full_dataset.csv)

Bộ lọc từ khóa và cấu trúc tỷ lệ đưa ra 110 ứng viên. Chọn có chủ đích 22 dòng để phủ các trường hợp có cam kết, thiếu dữ kiện và dễ báo nhầm. Đối chiếu trùng gần theo Jaccard cụm ba từ trên văn bản đã che. Trong số ứng viên có 11 dòng khác gần trùng với một mẫu đã chọn, các dòng đó đứng ngoài tập rà. Gán lại nhãn theo FIN_R01 và chỉ giữ nhãn spam của nguồn để truy vết. Dữ liệu gốc được giữ riêng. Bản rà che lại tên hiển thị đầu SMS, URL và các chuỗi định danh theo mẫu kiểm tra. Chỉ chuyển phần văn bản đã che vào phiếu.

## Phạm vi sử dụng

Đây là tập rà nhãn có chủ đích từ một bản phát hành SMS. Chưa có hội thoại Zalo, Telegram hoặc Facebook trong phiếu. Chưa xác minh các nhóm chiến dịch độc lập hoặc ngày đủ tin cậy để tra mốc theo thời điểm. Tập này phục vụ kiểm tra tình tiết và lỗi báo nhầm. Đo hiệu quả vận hành, độ phổ biến, đặt ngưỡng và bật luật cần dữ liệu và kiểm chứng riêng.

Duyệt cả phiếu theo xác nhận trong chat, giữ nguyên từng nhãn và đoạn bằng chứng. Bộ trích và cấu hình cảnh báo giữ ở giai đoạn thí điểm. [Lần chạy đầu](FIN_R01_SMS_REPLAY_V1.md) ghi nhận 4 ca bỏ sót. [Lần chạy sau cập nhật](FIN_R01_SMS_REPLAY_V2.md) khôi phục cả 4 ca. Tám ca chưa trả UNKNOWN và không phát nhầm PRESENT.
