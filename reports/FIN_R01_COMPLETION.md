# FIN_R01 — Chốt phần thí điểm và đánh giá

Ngày 14/12/2026. Phần triển khai và kiểm tra ngoại tuyến của FIN_R01 đã hoàn tất trong phạm vi thí điểm. Luật dùng cho cảnh báo vẫn ở trạng thái `DEFINITION_ONLY`, `enabled=false` và `policy_eligible=false`.

| Đầu việc | Kết quả |
| --- | --- |
| Định nghĩa và giới hạn áp dụng | [Rule card](../docs/rulebase/v0.2/FIN_R01.md) phân biệt lời hứa, mức bất thường và quyết định cảnh báo |
| Trích lời hứa trực tiếp | Chạy lại E2 v2. Nhận 4/5 ca có lời hứa đầy đủ, giữ đúng 2/2 ca thiếu kỳ tính và 0/3 báo nhầm |
| Rà tài liệu công khai | Sáu nhãn E3 đã được chủ dự án duyệt. Có 3 ca khớp, 2 loại trừ và 1 thiếu dữ kiện. [Nhãn E3](../docs/rulebase/v0.2/FIN_R01_E3_REVIEW.md) |
| Liên kết nhiều câu | Tập phát triển khớp 16/16 khi chạy lại sau sửa. Tập mới khóa trước lần chạy khớp 20/24 |
| Chọn mốc theo sản phẩm và kỳ hạn | 11 mốc Việt Nam trong snapshot v1. Bộ đối chiếu đạt 24/24 từ dữ kiện gán tay. [Kết quả chọn mốc](FIN_R01_REFERENCE_E2_V1.md) |
| Kiểm thử phần mềm | 409 test không tích hợp đạt. 20 ca tích hợp nằm ngoài lần chạy. Kiểm tra kiến trúc đạt |

## Tập ngoại tuyến mới

Tập 24 ca tổng hợp có đoạn quyết định, nhãn dự kiến và lý do cho từng ca. Tập và mã bộ trích được băm trước lần chạy. Lần đánh giá này giữ nguyên cả hai. Người viết tập ca gán nhãn. Rà soát bởi người thứ hai còn chờ. Kết quả từng ca

| Nhóm | Khớp toàn bộ nhãn | Quan sát |
| --- | ---: | --- |
| Một lời hứa có nhiều khoản được nhắc | 8/8 | Kỳ tính, kỳ hạn, loại sản phẩm và cơ sở tính được gắn đúng trong các mẫu đã thử |
| Mơ hồ, xung đột hoặc thiếu trường | 6/6 | Trường thiếu để trống. Ba ca xung đột ghi đúng tên trường |
| Loại trừ hoặc ngoài hợp đồng một lời hứa | 6/6 | Không trả kết quả ở các ca này |
| Cách diễn đạt mới | 0/4 | Bộ trích dừng toàn ca |

Bốn ca bỏ sót lần lượt có hai kỳ hạn đặt cạnh nhau (`FRESH-21`), kỳ tính diễn đạt bằng “mỗi quý gửi” (`FRESH-22`), lời hứa mở đầu bằng “Với gói” (`FRESH-23`) và kỳ hạn viết “hai năm” (`FRESH-24`). Các đoạn này giữ nguyên để làm mốc đánh giá vòng sau. Tổng 20/24 là số ca khớp toàn bộ nhãn có chủ đích, chưa phản ánh mức chính xác hoặc độ phổ biến trên tin nhắn thực tế.

Chạy lại từ gốc repo bằng môi trường Python hiện có.

```powershell
$env:PYTHONPATH = 'src'
python scripts/evaluate_fin_return_context.py data/evaluation/fin_r01_context_holdout_e2_v2.json
```

## Điều kiện để xét bật cảnh báo

- Cần tập tin nhắn tiếng Việt được phép sử dụng, có nhiều bối cảnh và gán nhãn độc lập theo [protocol](../docs/rulebase/v0.2/EVALUATION.md). Tập phải lưu đoạn gốc có thể truy vết, đối tượng, người nói, kỳ tính, kỳ hạn và trạng thái đủ dữ kiện theo từng khoản. Đánh giá các lời mời thực, phủ định, trích dẫn và điều kiện đi kèm theo nhóm nguồn hoặc vụ việc tách biệt.
- Cần xác minh loại sản phẩm, cơ sở tính, tiền tệ, thị trường và ngày trước khi tra mốc. Các mốc v1 có phạm vi hẹp. Bước chọn mốc hiện được đo với dữ kiện gán tay. Chưa có ngưỡng bất thường được kiểm chứng hoặc đánh giá tác động lên cảnh báo. Khi thiếu căn cứ, mức bất thường vẫn là `UNKNOWN`.

[Phiếu rà 22 SMS tiếng Việt](FIN_R01_NATURAL_SMS_REVIEW.md) đã được chuẩn bị từ bản phát hành CC BY 4.0 và chủ dự án đã duyệt cả 22 nhãn. Phần phát hành chờ ngữ liệu hội thoại thuộc kênh mục tiêu, tiêu chí bất thường đã kiểm chứng và đánh giá tác động. Bảng v1, các ca tổng hợp và nhãn E3 sẵn có để tiếp tục đánh giá.

## Thay đổi trong lần chốt

- Tập mới lưu 24 ca và dữ kiện quyết định trước khi chạy.
- Trình chạy đánh giá nhận đường dẫn tập ca, kiểm tra đoạn quyết định, chấm thêm cận trên và kỳ trả khi có nhãn, rồi lưu mã băm bộ trích trong kết quả.
- Rule card, protocol, backlog và tài liệu bàn giao cập nhật trạng thái thí điểm và điều kiện phát hành.
