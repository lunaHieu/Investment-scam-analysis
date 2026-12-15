# Kế hoạch tích hợp KN thử nghiệm

Chia sẻ bộ truy xuất PostgreSQL giữa bộ đánh giá và adapter runtime. Đọc nguồn và đoạn từ release đã khóa. Application gọi cổng đọc KN. Agent dựng câu trả lời từ kết quả truy xuất và khai báo nguồn và mức độ bao phủ. Bootstrap đăng ký một endpoint thử nghiệm khi cờ được bật.

Chạy M04, ca đối chứng và 32 câu qua endpoint bằng PostgreSQL. Kiểm tra lỗi truy cập kho, trích dẫn và truy vấn có vế thiếu căn cứ. Sau khi duyệt bật mặc định, chạy lại 32 câu không đặt cờ opt-in, kiểm tra tắt bằng cấu hình và so sánh API phân tích rủi ro giữa hai trạng thái.
