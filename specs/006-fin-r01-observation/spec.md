# Feature 006 — Trích lời cam kết lợi nhuận FIN_R01

Phạm vi thí điểm là một lời chào đầu tư trực tiếp có dấu tiếng Việt trong `NormalizedTextContext`. Nhận dạng bên mời tự bảo đảm mức lãi cho một khoản đầu tư cụ thể, rồi trả tỷ lệ dạng thập phân chính xác, khoảng tỷ lệ nếu có, kỳ tính, nhịp chi trả nếu được nêu và khoảng nguồn gốc. Một điều khoản rút vốn liền sau có thể đi cùng lời chào nhưng đứng riêng với kỳ tính. Kỳ tính định kỳ và lợi nhuận tổng trong một thời hạn được giữ ở hai dạng khác nhau.

Khi nhận diện đủ bên mời, khoản đầu tư, lời hứa và tỷ lệ nhưng thiếu kỳ tính, trả tình tiết `UNKNOWN`. Khi không có mẫu đủ căn cứ để trích lời cam kết, trả `None`. Trạng thái `PRESENT` mô tả nội dung lời cam kết. Mức bất thường của lợi nhuận thuộc bước đối chiếu sau khi có căn cứ theo sản phẩm, thị trường và kỳ hạn. Kết quả thí điểm đứng riêng với đường cảnh báo API và catalog duy trì `enabled=false`.
