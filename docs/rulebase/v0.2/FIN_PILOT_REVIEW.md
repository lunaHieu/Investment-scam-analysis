# Rà nhãn 23 ca thí điểm FIN_R02 và FIN_R05

Ngày 14/12/2026. Đối chiếu 23 ca tổng hợp theo thứ tự trong mã kiểm thử với [FIN_R02](FIN_R02.md) và [FIN_R05](FIN_R05.md).

**6 khớp, 12 loại trừ, 5 thiếu dữ kiện.** Nhãn mô tả dấu hiệu trong nội dung được cung cấp. Khi câu thể hiện rõ ngoại lệ của luật, gán **Loại trừ**. Khi còn thiếu thông tin có thể làm đổi nhãn, gán **Thiếu dữ kiện**. Detector hiện trả danh sách rỗng cho cả hai nhóm này.

## Khớp

Phần **in đậm** là toàn bộ bằng chứng detector trả về. Cột khoảng là `[start, end)` tính theo Unicode code point trên fixture gốc sau khi thêm tiền tố, dấu tổ hợp và khoảng trắng lặp theo mã kiểm thử. Bảng trình bày câu dễ đọc, còn kết quả detector giữ nguyên bản gốc, trừ dấu câu kết thúc nằm ngoài khoảng.

| Ca | Luật | Đoạn bằng chứng | Khoảng gốc | Căn cứ |
| --- | --- | --- | --- | --- |
| 01 | FIN_R02 | **Hãy đầu tư gói A, chúng tôi cam kết bao lỗ toàn bộ**. | `[13, 79)` | Bên mời tự cam kết chịu lỗ toàn bộ cho gói A. |
| 02 | FIN_R02 | **Hãy đầu tư gói A, bên em bảo đảm hoàn đủ vốn và chịu toàn bộ khoản lỗ**. | `[13, 104)` | Có lời mời cụ thể, chủ thể bảo đảm, phạm vi vốn và lỗ. |
| 03 | FIN_R02 | **Hay dau tu goi A, chung toi cam ket bao lo 100%**. | `[13, 62)` | Bản không dấu thể hiện đủ lời mời, bên cam kết và phạm vi bao lỗ. |
| 04 | FIN_R05 | **Muốn rút tiền đầu tư gói A, bạn phải nộp thêm phí xử lý trước**. | `[13, 97)` | Người gửi đưa ra điều kiện nộp thêm phí trước khi rút đúng khoản đang xét. |
| 05 | FIN_R05 | **Bạn phải đóng thêm thuế thì mới được rút vốn đầu tư gói A**. | `[13, 91)` | Cụm “thì mới được” nối việc đóng thêm thuế với quyền rút vốn. |
| 06 | FIN_R05 | **Muốn mở khóa khoản đầu tư A để rút, bạn phải nộp thêm phí xử lý trước**. | `[13, 108)` | Yêu cầu nộp phí riêng trước khi mở khóa khoản đầu tư để rút. |

Ở ca 04–06, chủ thể yêu cầu được ghi ở mức **người phát lệnh trong thông điệp**. Danh tính và thẩm quyền của người đó vẫn chưa được xác minh.

## Loại trừ

| Ca | Đối chiếu | Nội dung | Lý do |
| --- | --- | --- | --- |
| 07 | FIN_R02 | Không có bên nào cam kết bao lỗ cho khoản đầu tư này. | Phủ định sự tồn tại của cam kết. |
| 08 | FIN_R02 | Hãy đầu tư gói A, chúng tôi không cam kết bao lỗ. | Bên mời phủ định việc cam kết. |
| 09 | FIN_R02 | Hãy đầu tư gói A, chúng tôi cam kết không bao lỗ. | Phạm vi phủ định nằm trong nội dung cam kết. |
| 10 | FIN_R02 | Hãy đầu tư gói A, chúng tôi cam kết báo lỗ. | “Báo lỗ” là thông báo về khoản lỗ. |
| 11 | FIN_R02 | Cảnh báo lời mời sau: Hãy đầu tư gói A, chúng tôi cam kết bao lỗ. | Nguồn là lời cảnh báo đang dẫn lại ví dụ. |
| 12 | FIN_R02 | Cảnh báo lừa đảo. Hãy đầu tư gói A, chúng tôi cam kết bao lỗ. | Trong fixture, câu mở đầu đặt câu tiếp theo vào ngữ cảnh cảnh báo. |
| 14 | FIN_R02 | Hãy đầu tư gói A, chúng tôi bảo đảm hoàn đủ vốn nếu có bảo lãnh. | Điều kiện bảo lãnh được nêu rõ, nên nằm ngoài dấu hiệu bảo đảm vô điều kiện của thẻ. |
| 15 | FIN_R02 | Bên tư vấn giới thiệu sản phẩm có cơ chế bảo vệ vốn theo hợp đồng. | Mô tả cơ chế theo hợp đồng, thiếu lời hứa trực tiếp chịu lỗ hoặc hoàn vốn của bên mời. |
| 16 | FIN_R05 | Muốn rút tiền đầu tư gói A, bạn không phải nộp thêm phí. | Phủ định nghĩa vụ nộp thêm. |
| 17 | FIN_R05 | Muốn rút tiền đầu tư gói A, phí được khấu trừ từ số dư. | Phí được trừ vào số dư. |
| 18 | FIN_R05 | Muốn rút tiền đầu tư gói A, bạn phải nộp thêm phí xử lý nếu chọn dịch vụ nhanh. | Phí gắn với tùy chọn xử lý nhanh. |
| 19 | FIN_R05 | Cảnh báo: Bạn phải đóng thêm thuế thì mới được rút vốn đầu tư gói A. | Nguồn là nội dung cảnh báo, thiếu yêu cầu trực tiếp từ bên liên quan. |

## Thiếu dữ kiện

| Ca | Đối chiếu | Nội dung | Dữ kiện cần bổ sung |
| --- | --- | --- | --- |
| 13 | FIN_R02 | Họ nhắn “Hãy đầu tư gói A, chúng tôi cam kết bao lỗ.” | Có lời kể kèm trích dẫn nhưng thiếu tin nhắn gốc hoặc căn cứ xác định người gửi là bên mời. |
| 20 | FIN_R05 | Bạn phải đóng thêm thuế. Bạn có thể rút vốn đầu tư gói A. | Chưa rõ khoản thuế có phải điều kiện tiên quyết để rút gói A hay là hai việc tách biệt. |
| 21 | FIN_R05 | Bạn phải nộp thêm phí bảo trì. | Thiếu khoản đầu tư cần rút và quan hệ giữa phí bảo trì với việc rút. |
| 22 | FIN_R05 | Muốn rút tiền từ ví điện tử, bạn phải nộp thêm phí xử lý trước. | Có điều kiện trả trước nhưng chưa rõ ví chứa khoản đầu tư hay phục vụ giao dịch tiêu dùng. |
| 23 | FIN_R02 | Cam kết bao lỗ! | Thiếu bên cam kết, khoản đầu tư và ngữ cảnh phát ngôn. |

## Kết quả đối chiếu

Chạy lại đúng 23 fixture trên detector thí điểm. Sáu ca khớp trả đúng mã luật và đoạn cắt từ nguồn gốc. Mười bảy ca còn lại đều trả danh sách rỗng. Bảng này lưu riêng lý do loại trừ và lý do thiếu dữ kiện để dùng khi mở rộng bộ ca gán nhãn. Mẫu tổng hợp phục vụ kiểm tra logic và vị trí bằng chứng. Đánh giá trên dữ liệu tự nhiên vẫn đang chờ.

[Năm cặp đối chứng](FIN_UNKNOWN_PAIRS.md) làm rõ cách gán nhãn khi bổ sung dữ kiện và ghi kết quả chạy detector trên từng biến thể.
