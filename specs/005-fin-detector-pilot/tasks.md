# Công việc Feature 005

- [X] Viết ca đối chứng tổng hợp. Lần chạy đầu dừng ở bước import vì module chưa có.
- [X] Triển khai detector thử nghiệm và kiểm tra khoảng vị trí trên nguồn gốc. 23 ca đạt.
- [X] Chạy suite không DB với 307 ca đạt và 20 ca tích hợp được loại khỏi lần chạy. Architecture guard đạt.

`src/eng01/domain/fin_candidates.py` cung cấp `detect_fin_candidates` và kết quả `FinCandidate`. `tests/test_fin_candidates.py` kiểm tra ứng viên, ngữ cảnh loại trừ và vị trí gốc. Trạng thái RUL-02 tiếp tục `IN_PROGRESS` cho tới khi có phạm vi mẫu rộng hơn và dữ liệu đánh giá.

- [X] Thêm hồi quy cho cặp 21 và 22. Trước khi sửa, hai ca khớp thất bại và hai ca loại trừ đạt. Sau khi sửa FIN_R05, suite không DB đạt 311 ca và architecture guard đạt.
- [X] Kiểm tra câu đính chính ví dụ hoặc diễn tập và chạy E2 v2.
- [X] Mở rộng mẫu diễn đạt và liên kết hai câu trong cùng nguồn. Chạy lại E2 v1/v2 và đánh giá E2 v3 với 16 ca mới, khóa trước khi sửa. Suite không DB đạt 334 ca và architecture guard đạt. [Báo cáo tổng hợp](../../reports/FIN_PILOT_COMPLETION.md)
- [X] Đối chiếu detector trực tiếp và bộ đọc tường thuật trên 12 đoạn E3 được chủ dự án duyệt. Kiểm tra riêng 12 ca tổng hợp mới và chạy suite không DB đạt 346 ca. [Báo cáo E3](../../reports/FIN_R02_R05_E3_COMPLETION.md)

- [X] Nâng chất lượng FIN_R02 ngoại tuyến. Xử lý hai ca bỏ sót và ca SMS, thêm đối chứng ngữ cảnh, xác nhận trên 20 ca khóa mới cùng hồi quy. [Báo cáo](../../reports/FIN_R02_OFFLINE_QUALIFICATION.md)
