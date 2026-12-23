# Coverage 22 chức năng giao diện

Mã từ prototype v4.1 không phải chứng nhận runtime. B09/B10 được phép gom chức năng thành view hợp lý, nhưng mỗi hàng phải có ca kiểm và API tương ứng; không bắt tạo 22 page/module mới.

| Mã | Chức năng | FE block | BE | Giới hạn của bằng chứng prototype |
| --- | --- | --- | --- | --- |
| U01 | User — Kiểm tra lời mời | B09 | B08 | M0 và evidence chạy trong tab; chưa có model phục vụ hoặc OCR service. |
| U02 | User — Bổ sung ngữ cảnh | B09 | B08 | P2 riêng, UNKNOWN trung tính; P1 của revision đã ghi giữ nguyên. |
| U03 | User — Phiếu đánh giá | B09 | B08 | File case có thể chứa đầu vào gốc; phản hồi không tự trở thành nhãn kiểm định. |
| U04 | User — Lịch sử kiểm tra | B09 | B08 | Bộ nhớ tab; lịch sử ca đơn tách khỏi batch. |
| U05 | User — Hướng dẫn | B09 | B08 | Nguồn hướng dẫn không xác minh giấy phép của pháp nhân cụ thể. |
| A01 | Admin — Tổng quan vận hành | B10 | B08 | Khởi động rỗng; không tự sinh dữ liệu hoặc số đo. |
| A02 | Admin — Giám sát phiên | B10 | B08 | Chỉ đo evaluator JS; không phải service SLO, drift hoặc accuracy. |
| A03 | Admin — Luồng điều phối | B10 | B08 | LOGICAL_FLOW_SNAPSHOT; duration từng span null, chưa có distributed tracing. |
| A04 | Admin — Trace & hồ sơ chạy | B10 | B08 | Trace đã giảm dữ liệu riêng; không phải nhật ký server bất biến. |
| A05 | Admin — AgentOps | B10 | B08 | Actual LLM sends = 0; scenario tách riêng, không là outage thật. |
| A06 | Admin — Rà soát lô CSV | B10 | B08 | Tối đa 100 dòng, 1 MB; mẫu tổng hợp không dùng làm benchmark. |
| A07 | Admin — Model registry | B10 | B08 | M1–M3 và calibration NOT_RUN; không có thao tác train/deploy thật. |
| A08 | Admin — Đánh giá & thí nghiệm | B10 | B08 | DRAFT_ONLY; metric null khi chưa có dữ liệu/nhãn và prediction. |
| A09 | Admin — Dữ liệu & lô xử lý | B10 | B08 | Chưa có data lake, ETL hoặc nhãn kiểm định được cấp mới. |
| A10 | Admin — Nguồn tham chiếu | B10 | B08 | Không crawling, kiểm tra Internet hay xác minh pháp nhân thật. |
| A11 | Admin — Tri thức & thẩm duyệt | B10 | B08 | Candidate chưa tham gia runtime retrieval hoặc sửa P1. |
| A12 | Admin — Phiên bản & phát hành | B10 | B08 | Rollback là preview, chưa kích hoạt bundle hoặc triển khai dịch vụ. |
| A13 | Admin — Phản hồi & rà soát | B10 | B08 | Kết luận không sửa P1 và không tự được dùng làm ground truth. |
| A14 | Admin — Chính sách mô phỏng | B10 | B08 | SIMULATION_ONLY; không thay backend policy hoặc lịch sử P1. |
| A15 | Admin — Tích hợp MFI & API | B10 | B08 | Contract cốt lõi v4.0 giữ tương thích; chưa có HTTP server. |
| A16 | Admin — Nhật ký thao tác | B10 | B08 | actor demo_operator, trong tab; chưa có signed/append-only server audit. |
| A17 | Admin — Cài đặt & riêng tư | B10 | B08 | Role switch không phải RBAC; reset không xóa file đã tải xuống máy. |
