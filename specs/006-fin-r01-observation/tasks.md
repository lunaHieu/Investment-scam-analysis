# Công việc FIN_R01 thí điểm

- [X] Viết 14 ca đối chứng. Lần chạy trước khi triển khai dừng vì module chưa có.
- [X] Triển khai `detect_fin_return` và chạy nhóm FIN với 76 ca đạt.
- [X] Chạy suite không DB với 360 ca đạt và 20 ca tích hợp được loại khỏi lần chạy. Architecture guard đạt.
- [X] Mở rộng cách diễn đạt, chạy vòng đối chiếu E2 v1/v2 và chuẩn bị 6 mẫu E3 để rà. Suite không DB đạt 364 ca. Xem [báo cáo hoàn tất](../../reports/FIN_R01_PILOT_COMPLETION.md).

`src/eng01/domain/fin_return.py` trả tỷ lệ, kỳ tính, kỳ trả và khoảng gốc. `tests/test_fin_return.py` kiểm tra số thập phân, ghép tỷ lệ khác khoản, kỳ thiếu và ngoại lệ ngữ cảnh. Ngữ liệu tự nhiên và bảng đối chiếu lợi nhuận theo sản phẩm còn trong phạm vi đánh giá sau.
