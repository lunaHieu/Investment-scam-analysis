# Kiểm tra chặng khởi tạo ENG01

Ngày 13/12/2026; codebase 0.1.0; policy eng01-policy-1.0.

- 50 kiểm thử tự động đạt: biên điểm liên tục; toán tử OR của Cổng 1; luật HIGH không sửa xác suất; URL/FIN miễn Cổng 1; score không hợp lệ; hợp đồng input/P1; trạng thái/guidance; P1 frozen; UTF-16 sau emoji; catalog và API.
- API Uvicorn thật được khởi động trên một port local tạm, health trả 200 và model_ready=false; OpenAPI trả 3.1.0. Server thử đã được dừng.
- Analyze với input hợp lệ trả 503 MODEL_UNAVAILABLE. JSON lỗi trả 400, schema sai trả 422. Phản hồi không echo raw input và có Cache-Control: no-store.
- pip check: không có yêu cầu phụ thuộc bị hỏng. requirements.lock.txt ghi môi trường đã resolve trên Windows/Python 3.12.
- Danh mục Rulebase có 9 luật phát hiện FIN/URL và 7 luật ngữ cảnh CTX. Tất cả detector/CTX execution đang DEFINITION_ONLY, enabled=false. Chỉ decision policy đã có implementation và test.

Đây không phải kiểm thử mô hình, chất lượng trích xuất, hệ thống lưu trữ, Agent, KN hoặc tích hợp MFI. Chưa có model/calibrator được train, chưa có PostgreSQL hoặc FE. Không dùng 50 kiểm thử này để đổi 58 ca nghiệm thu backend trong ADD-03 thành PASS.

Môi trường: xem environment.json. Phát hiện GPU qua Windows inventory chưa chứng minh CUDA/VRAM khả dụng cho huấn luyện. Dữ liệu: xem data/manifests và báo cáo nguồn khi acquisition hoàn tất; không suy số bản ghi thực từ mô tả publisher.

Acquisition thực tế: metadata V2 truy cập được; CSV vượt deadline 90 giây, không nhận tệp một phần. Chưa xác minh số dòng, ngôn ngữ, duplicate hoặc split trên CSV thực. Xem acquisition_status.json.
