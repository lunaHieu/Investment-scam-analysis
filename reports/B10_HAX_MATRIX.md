# B10 · Ma trận HAX và kiểm giao diện

Đối chiếu 18 hướng dẫn trong kế hoạch đã duyệt. Các quan sát chứng minh hành vi phần mềm trong môi trường nội bộ. Chưa có nghiên cứu khả dụng với người dùng thực hoặc chứng nhận accessibility.

| HAX | Thiết kế có thể kiểm |
|---|---|
| 01 · Nêu khả năng | Từng màn mô tả được xem, được sửa và thành phần đang tắt. |
| 02 · Nêu chất lượng | Tách kiểm phần mềm khỏi chất lượng model. Metric có cohort, mẫu số, hạn chế. |
| 03 · Đúng thời điểm | Cảnh báo quyền/hiệu lực khi chuẩn bị duyệt hoặc xuất. Không tự mở modal trong lúc nhập. |
| 04 · Đúng ngữ cảnh | Câu hỏi và lỗi gắn đúng subject, revision và trường cần sửa. |
| 05 · Phù hợp giao tiếp | Tiếng Việt trung tính, thời gian có múi giờ, hành động nhất quán. |
| 06 · Giảm thiên kiến | Không xếp nghi vấn theo danh tính người gửi. Thông tin nhân thân không thành tín hiệu risk hoặc quality. |
| 07 · Dễ bắt đầu | Tìm theo ID, menu theo quyền, filter có reset. |
| 08 · Dễ từ chối | Hủy preview, bỏ nháp có xác nhận, thoát mà không duyệt tự động. |
| 09 · Dễ sửa | Sửa draft, đối chiếu conflict, rollback theo quyền và giữ lịch sử. |
| 10 · Thu hẹp khi chưa chắc | Thiếu artifact hoặc trace thì nêu giới hạn, chặn hành động phụ thuộc. |
| 11 · Giải thích | Chỉ rõ căn cứ trạng thái, validation, hash, source locator và lý do gate chưa đạt. |
| 12 · Nhớ tương tác | Giữ filter và nháp trong cùng phiên, giữ khóa retry. Đổi principal xóa dữ liệu. |
| 13 · Thích nghi | Tùy chọn nhớ bộ lọc gần nhất trong phiên, người dùng bật trước. Không học từ raw. |
| 14 · Thay đổi thận trọng | Preview trước ghi, thông báo capability đổi, không tự xuất bản hoặc chọn phiên bản mới. |
| 15 · Nhận phản hồi | Rà soát feedback đúng bản, ghi lý do theo mục, không tự tạo nhãn huấn luyện. |
| 16 · Nêu hệ quả | Xem đối tượng bị ảnh hưởng và hành vi sau publish/revoke/rollback trước xác nhận. |
| 17 · Quyền kiểm soát | Tắt tự làm mới, xóa filter, bỏ nhớ trong phiên, ngắt kết nối. Runtime switch chỉ đọc. |
| 18 · Báo thay đổi | Hiện revision/release mới hoặc grant hết hiệu lực, yêu cầu đối chiếu trước ghi tiếp. |

## Minh chứng giao diện

102 ca giữ nguyên khóa ea1d1ef. 85ca API/DB kiểm workflow và guard, 17ca A01-06 đến A17-06 đi qua trình duyệt thật. Mỗi ca tương tác kiểm focus tiêu đề, Tab tới điều khiển có nhãn, cây Accessibility và khung360px không tràn ngang.

Các bài browser bổ sung thực hiện hai người duyệt KN, lost-response retry, publish/revoke, mở đúng P1 khi reviewer xử lý feedback, và batch tạo/hủy/mở lại/xuất CSV đã lọc. Policy so điểm70 giữa hai bản tổng hợp phải có kết quả HIGH/MEDIUM thực sự trả từ API.

Desktop1440px và menu mobile có nút mở/đóng, aria-expanded và aria-controls. Năm nhóm điều hướng theo kế hoạch giữ17mã chức năng. Các chức năng yêu cầu grant được kiểm ở API và giới hạn menu theo quyền hiện tại.

Nhớ bộ lọc chỉ trong phiên khi người dùng bật. Ngắt kết nối xóa token, bản nháp, dữ liệu và khóa retry khỏi state. Bản xuất dùng filter/snapshot ban đầu. Trạng thái tắt, chưa chạy, thiếu dữ liệu và thu hồi giữ khác nhau. Artifact thiếu không tạo model ready.

Kiểm đọc thành tiếng bằng trình đọc màn hình tiếp tục theo VAL-06 cải thiện sau. B10 giữ kiểm bàn phím, nhãn và focus. Không đánh dấu phần đọc thành tiếng đã đạt.

![Admin cài đặt](B10/admin-settings.png)

![Policy tổng hợp](B10/admin-policy.png)
