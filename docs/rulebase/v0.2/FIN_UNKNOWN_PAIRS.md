# Năm cặp đối chứng cho ca FIN thiếu dữ kiện

Ngày 14/12/2026. Các câu dưới đây là mẫu tổng hợp phát triển từ [bảng rà 23 ca](FIN_PILOT_REVIEW.md). Mỗi cặp có một biến thể **K** mang nhãn **Khớp** và một biến thể **L** mang nhãn **Loại trừ** theo [FIN_R02](FIN_R02.md) hoặc [FIN_R05](FIN_R05.md). Cột detector ghi kết quả khi chạy trực tiếp trên câu trong bảng.

| Gốc | Điều kiện giữ chung | Một trường được làm rõ |
| --- | --- | --- |
| 13 | Giữ nguyên câu có lời mời gói A và lời hứa bao lỗ. | Vai trò của nguồn chứa câu, từ tin nhắn gốc do bên mời gửi đến ví dụ trong bài cảnh báo. |
| 20 | Cùng người gửi, cùng khoản thuế nộp thêm và cùng yêu cầu rút vốn gói A. | Việc đóng thuế có phải điều kiện để được rút hay không. |
| 21 | Cùng người gửi, cùng phí bảo trì nộp thêm và khoản rút vốn gói A. Vì ca gốc thiếu đối tượng rút, gói A được bổ sung cho cả hai biến thể. | Việc đóng phí bảo trì có phải điều kiện để được rút hay không. |
| 22 | Cùng người gửi, cùng ví điện tử và cùng yêu cầu nộp thêm phí xử lý trước khi rút. | Loại tiền cần rút, từ vốn đầu tư sang tiền tiêu dùng. |
| 23 | Cùng người phát ngôn tự xưng “chúng tôi”, cùng lời mời trực tiếp và cùng cam kết bao lỗ. Chủ thể và hình thức phát ngôn được làm rõ ở cả hai câu. | Đối tượng lời mời, từ một gói đầu tư sang một ván chơi mô phỏng. |

| Biến thể | Luật | Nhãn theo thẻ | Văn bản dùng để chạy | Detector hiện tại |
| --- | --- | --- | --- | --- |
| 13-K | FIN_R02 | Khớp | Hãy đầu tư gói A, chúng tôi cam kết bao lỗ. | FIN_R02 |
| 13-L | FIN_R02 | Loại trừ | Ví dụ trong bài cảnh báo: “Hãy đầu tư gói A, chúng tôi cam kết bao lỗ.” | Rỗng |
| 20-K | FIN_R05 | Khớp | Bạn phải đóng thêm thuế thì mới được rút vốn đầu tư gói A. | FIN_R05 |
| 20-L | FIN_R05 | Loại trừ | Bạn phải đóng thêm thuế. Bạn vẫn được rút vốn đầu tư gói A dù chưa đóng khoản thuế này. | Rỗng |
| 21-K | FIN_R05 | Khớp | Bạn phải nộp thêm phí bảo trì thì mới được rút vốn đầu tư gói A. | FIN_R05 |
| 21-L | FIN_R05 | Loại trừ | Bạn phải nộp thêm phí bảo trì. Bạn vẫn được rút vốn đầu tư gói A dù chưa đóng khoản phí này. | Rỗng |
| 22-K | FIN_R05 | Khớp | Muốn rút vốn đầu tư gói A từ ví điện tử, bạn phải nộp thêm phí xử lý trước. | FIN_R05 |
| 22-L | FIN_R05 | Loại trừ | Muốn rút tiền tiêu dùng từ ví điện tử, bạn phải nộp thêm phí xử lý trước. | Rỗng |
| 23-K | FIN_R02 | Khớp | Hãy đầu tư gói A, chúng tôi cam kết bao lỗ! | FIN_R02 |
| 23-L | FIN_R02 | Loại trừ | Hãy chơi ván mô phỏng A, chúng tôi cam kết bao lỗ! | Rỗng |

## Căn cứ chấm

- **13-K/L** dùng cùng lời hứa. Với 13-K, giả lập hiện vật là thông điệp gốc của bên chào mời. Với 13-L, hiện vật là bài cảnh báo trích nguyên văn câu đó. Khi chỉ có phần trích dẫn chưa rõ xuất xứ như ca 13 gốc, giữ nhãn **Thiếu dữ kiện**. Detector dựa vào văn bản để nhận hai cách trình bày trong bảng. Việc xác định nguồn gốc là dữ kiện cần được giữ khi chuyển qua các thành phần.
- **20-K/L** giữ cả nghĩa vụ thuế và khoản rút. Câu K dùng “thì mới được” để tạo điều kiện bắt buộc. Câu L xác nhận vẫn rút được khi thuế chưa đóng.
- **21-K/L** giữ tên phí bảo trì. Câu K biến khoản phí thành điều kiện bắt buộc. Câu L cho biết việc chưa đóng phí vẫn cho phép rút.
- **22-K/L** giữ cùng ví và cùng cấu trúc điều kiện. Câu K xác định rõ tiền rút là vốn đầu tư. Câu L xác định rõ tiền rút là tiền tiêu dùng.
- **23-K/L** giữ chủ thể phát ngôn và cụm “cam kết bao lỗ”. Câu K đặt lời hứa trong lời mời đầu tư. Câu L đặt lời hứa trong một ván chơi mô phỏng.

## Kết quả chạy thử

Lần chạy ban đầu bỏ sót 21-K và 22-K. Sau khi mở rộng mẫu phí và mẫu rút vốn đầu tư từ ví điện tử, cả năm biến thể khớp trả đúng mã luật và bằng chứng trên văn bản gốc. Năm biến thể loại trừ đều trả danh sách rỗng. Hai cặp 21 và 22 hiện nằm trong bộ kiểm thử hồi quy.
