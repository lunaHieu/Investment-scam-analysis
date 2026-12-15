# Feature 007 — Đối chiếu lợi nhuận FIN_R01

Tạo bảng tham chiếu tiếng Việt theo loại sản phẩm, thị trường, đồng tiền, cơ sở tính tỷ lệ, kỳ tính và kỳ hạn. Từng mốc cần truy được đến nguồn công khai và thời điểm xác nhận.

Công cụ ngoại tuyến trả mốc và vị trí của khoảng tỷ lệ được nhập so với các mốc tương thích. Trả `UNKNOWN` khi thiếu dữ kiện, khác cơ sở, ngoài phạm vi thời gian hoặc không tìm được mốc. Kết quả phục vụ kiểm tra thiết kế FIN_R01. Pipeline cảnh báo và catalog vẫn ở chế độ thí điểm.

Tập đối chứng E2 viết mới kiểm tra chính xác tập mã mốc hoặc trường/lý do UNKNOWN khi dữ kiện được gán tay. Tập kèm lời chào tổng hợp và đoạn quyết định. Việc tự trích dữ kiện cần phép kiểm tra riêng.
