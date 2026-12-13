# Kết quả setup local ENG01

Ngày 13/12/2026. Đây là setup môi trường phát triển, chưa phải nghiệm thu hệ thống phân tích hoặc kết quả mô hình.

## Đang hoạt động

- Backend FastAPI: 127.0.0.1:8001; Swagger /docs; schema OpenAPI 3.1.0.
- Frontend React/TypeScript/Vite: 127.0.0.1:5173; proxy gọi health backend thật.
- PostgreSQL 17.12, pgvector 1.0.0, schema revision 0001_eng01_foundation; đủ 11 bảng. Port Docker chỉ bind 127.0.0.1:55432.
- Môi trường CPU ML: scikit-learn, NumPy, SciPy, joblib được cài và khóa phiên bản. Pipeline TF-IDF/Logistic Regression chạy thử in-memory trên dữ liệu tổng hợp; không lưu model hoặc công bố metric.

## Kiểm tra đã đạt

1. 58 kiểm thử runtime, gồm 6 bài trên PostgreSQL thật. Các bài DB kiểm tra extension/vector, P1 bất biến, tham chiếu/sàn P2, ABSTAINED không có P2, giới hạn lượt và ownership phiên, full-text generated column. Dữ liệu tổng hợp được rollback.
2. pip check không có dependency xung đột; frontend TypeScript và production build đạt.
3. Trình duyệt Edge headless kiểm tra frontend desktop/mobile, refresh và trạng thái: API/DB sẵn sàng, model chưa sẵn sàng. Không có JavaScript exception hoặc tràn ngang trên viewport 390 px. Ảnh kiểm tra nằm reports/local và không commit.
4. Script setup chạy lại thành công và giữ .env; down -SkipDatabase dừng đúng BE/FE; up chạy lại và được gọi lần hai mà không tạo process trùng hoặc xóa volume. Migration lặp lại là no-op.
5. PostgreSQL 13 có sẵn vẫn Running. Cả 14 tài liệu gốc giữ nguyên checksum.
6. .env, .venv, node_modules, dist, logs/PID và raw data được Git-ignore. Password không in ra console. Image PostgreSQL được pin digest; Docker client riêng cho dự án không sửa credentials Docker toàn máy.

58 kiểm thử runtime này khác 58 ca nghiệm thu ADD-03. Không tự đổi trạng thái các ca nghiệp vụ còn thiếu thành PASS.

## Chưa triển khai

Model/calibrator thật, normalizer và FIN/URL detector, Agent/Knowledge server, TTL worker, repository nghiệp vụ, frontend phân tích hoàn chỉnh và adapter MFI. Dataset CSV còn bị chặn ở bước acquisition timeout; metadata nguồn đã được ghi nhận, chưa xác minh raw file/nhãn/ngôn ngữ/split. Chưa cài Torch/CUDA hoặc tải encoder.

## Dùng tiếp

Xem docs/LOCAL_SETUP.md. Hiện không cần xác nhận thêm cho phần setup đã hoàn thành. Khi mở phiên làm việc sau, bật Docker Desktop và chạy scripts/dev.ps1 up; down giữ nguyên database volume.
