# FIN_R01 — Chạy ngoại tuyến trên 22 SMS đã duyệt

Ngày 14/12/2026. Chạy trên toàn bộ SMS đã che định danh và được chủ dự án duyệt nhãn. Đầu vào là nguyên văn từng SMS trong bản rà. Bộ trích liên kết nhiều câu là đầu ra chính. Bộ trích lời hứa trực tiếp được chạy thêm để đối chứng. Giữ nguyên mã detector và nhãn trước, trong và sau khi chạy. [Hồ sơ dữ liệu và duyệt nhãn](FIN_R01_NATURAL_SMS_REVIEW.md)

| Nhãn đã duyệt | Số ca | PRESENT | UNKNOWN | NO_RESULT |
| --- | ---: | ---: | ---: | ---: |
| PRESENT | 4 | 0 | 0 | 4 |
| UNKNOWN | 8 | 0 | 0 | 8 |
| ABSENT | 10 | 0 | 0 | 10 |

Hai bộ trích đều trả rỗng cho cả 22 ca. Có **4 ca bỏ sót lời hứa đủ căn cứ**, **8 ca thiếu dữ kiện mà detector chưa trả được UNKNOWN**, và **0 ca phát nhầm PRESENT**. Mười ca loại trừ đều rơi vào trạng thái rỗng, giống mọi ca còn lại. Kết quả này chưa kiểm chứng được khả năng nhận đúng rồi loại trừ của detector. Phép chạy chỉ đánh giá tình tiết FIN_R01. Kết quả máy đọc được theo từng ca

## Từng ca bỏ sót lời hứa

| Mã ca | Lời hứa đã duyệt | Nguyên nhân bỏ sót |
| --- | --- | --- |
| R01-SMS-01 | Gói đầu tư khởi nghiệp, 30% theo tháng | SMS mở bằng mô tả dự án, rồi ghi lời hứa và điều kiện góp. Mẫu hiện tại đòi cấu trúc đầu tư vào khoản có tên ngắn hoặc lời hứa bắt đầu bằng chủ thể như “chúng tôi”. |
| R01-SMS-02 | Quỹ vàng số, cố định 3% theo tuần | Lời hứa đứng sau tên loại quỹ, có từ “cố định” trước tỷ lệ và có thông tin rút gốc cùng câu. Cấu trúc này chưa khớp cách đọc toàn câu. |
| R01-SMS-03 | Hợp đồng hợp tác, cố định 25% theo năm | Mức cố định nằm trong cụm mô tả hợp đồng ở thông báo mời ký. Bộ trích hiện chờ mẫu động từ cam kết tường minh rồi mới đọc tỷ lệ. |
| R01-SMS-04 | Căn hộ nghỉ dưỡng, 15% theo năm | Lời hứa gắn trực tiếp với mô tả suất mở bán. Mẫu khoản đầu tư hiện chưa nhận cụm mô tả bất động sản dài theo cách này. |

Cả bốn ca đều có 0 câu khớp mẫu nhận lời hứa. Kiểm tra chẩn đoán riêng cho hai dạng đầu vào rút gọn cũng cho 0 câu khớp: bỏ token tên bên gửi ở đầu tin, và chỉ lấy đoạn bằng chứng đã đánh dấu. Các phép thử rút gọn không tính vào lần đánh giá chính thức. Mẫu câu hiện tại và luồng trích

## Từng ca đáng lẽ trả UNKNOWN

| Mã ca | Dữ kiện được duyệt là chưa đủ | Nguyên nhân không có kết quả |
| --- | --- | --- |
| R01-SMS-05 | Nhân đôi sau một tuần, phạm vi của lời bảo đảm chưa rõ | Bộ trích chỉ đọc tỷ lệ phần trăm trong mẫu cam kết trực tiếp. Chưa có nhánh giữ lời chào dạng bội số hoặc ghi nhận phạm vi mơ hồ. |
| R01-SMS-06 | Có cổ tức trọn đời, thiếu tỷ lệ và kỳ tính | Cụm nhận cổ tức nằm ngoài mẫu lời hứa có tỷ lệ. |
| R01-SMS-07 | Nêu sinh lời mỗi ngày, thiếu tỷ lệ | Cụm sinh lời theo ngày chưa có phần trăm bắt buộc để bộ trích giữ quan sát. |
| R01-SMS-08 | Cam kết trả lãi gốc hàng tháng, thiếu tỷ lệ và kỳ tính | Mẫu không giữ lời hứa trả lãi khi vắng tỷ lệ. Lịch trả theo tháng không cung cấp kỳ tính. |
| R01-SMS-09 | Nêu 2% mỗi ngày, chưa rõ tính bảo đảm | Tin mô tả hiệu suất của hợp đồng và điều kiện rút gốc. Bộ trích chưa nhận cấu trúc này thành quan sát cần làm rõ. |
| R01-SMS-10 | Hứa tài sản gấp 10 lần sau IPO, thiếu kỳ tính | Dạng bội số và mốc sự kiện nằm ngoài mẫu tỷ lệ phần trăm gắn với kỳ tính. |
| R01-SMS-11 | Nêu lợi tức dài hạn, thiếu tỷ lệ và kỳ tính cụ thể | Cụm nhận lợi tức chưa có tỷ lệ số để khởi tạo quan sát. |
| R01-SMS-12 | Nêu khoảng 20–30% theo tháng, chưa rõ tính bảo đảm | Tin quảng bá nhóm có tỷ lệ và kỳ tính, thiếu mẫu phát ngôn trực tiếp mà bộ trích yêu cầu. |

Nhánh trả `UNKNOWN` hiện chỉ hoạt động sau khi đã nhận được một mẫu lời hứa đủ cấu trúc. Bản phát hành SMS cung cấp mẫu có chủ đích, từ một nguồn, nên kết quả chỉ dùng để tìm lỗi cú pháp và thiết kế hồi quy.

## Tái lập

```powershell
$env:PYTHONPATH = 'src'
python scripts/evaluate_fin_return_sms.py reports/local/fin-r01-natural-v1/fin_r01_vi_sms_natural_v1_approved.json
```

Trình chạy kiểm tra trạng thái duyệt, ID không trùng, tọa độ đoạn bằng chứng và ghi mã băm bộ dữ liệu cùng mã detector. Tệp máy đọc được chỉ chứa mã ca và kết quả. Dữ liệu SMS nằm ở thư mục cục bộ đã được bỏ qua bởi Git. Kiểm tra kiến trúc đạt, 409 test không tích hợp đạt và 20 ca tích hợp ngoài lần chạy.

Việc tiếp theo là dùng bốn ca bỏ sót làm ca phát triển cho lời hứa gắn trực tiếp với mô tả sản phẩm, sau đó chạy trên một tập SMS mới và giữ các ca loại trừ như lãi vay hoặc tỷ lệ thắng để kiểm tra báo nhầm.
