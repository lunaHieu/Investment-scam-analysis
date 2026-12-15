# Kế hoạch Feature 003

## Constitution Check trước triển khai

- I — PASS: chỉ orchestration luồng đơn và boundary; không mở endpoint hoặc thay policy.
- II — PASS: ports ở application, helper Cổng 1 ở domain; HTTP map lỗi, bootstrap chọn dependency. Không sửa dependency matrix.
- III — PASS: dùng thư viện chuẩn và dependency đã có; không cài gói.
- IV — PASS về kế hoạch: RED/GREEN cho policy/service/HTTP; toàn bộ non-integration tests, architecture guard, export và docs checks trước bàn giao. Kết quả thực tế ghi ở report.

## Các bước

1. Chốt spec/contract và viết kiểm thử RED cho extraction, Cổng 1, supported profile, score/version/evidence, lỗi HTTP.
2. Tách predicate Cổng 1 để service và `decide` dùng chung; thêm ports và service orchestration, public errors, bootstrap engine version và HTTP mapping. Không nạp adapter giả.
3. Chạy targeted tests, xử lý failure thuộc phạm vi; chạy non-integration suite và architecture guard. Export schema/OpenAPI, xác nhận wire không đổi.
4. Cập nhật contract decisions, NEXT_STEPS, backlog đúng trạng thái, report/Change Ledger và kiểm tra CSV/Markdown, links, diff, privacy.

## Verification

Python 3.12/venv sẵn có ở checkout gốc; `PYTHONPATH` trỏ `src` của worktree này. Không thay DB nên không chạy integration có tạo/drop DB. Không sửa frontend nên không cần build frontend. Harness dùng extractor/inference doubles rõ ràng; không dùng kết quả này làm metrics thực nghiệm.
