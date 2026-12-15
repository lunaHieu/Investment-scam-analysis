# Kế hoạch Feature 004

1. Đọc nguồn Việt Nam/quốc tế, chuẩn kỹ thuật và nghiên cứu; ghi đúng mức truy cập, không suy precision/prevalence từ cảnh báo.
2. Chốt thiết kế observation/fact/relations, policy roles và change record; tạo registry, catalog, 27 rule cards, protocol đánh giá và tổng hợp nguồn.
3. TDD loader/validator: RED cho config không an toàn → triển khai ở rulebase → GREEN. Giữ public facade và stdlib, không đổi policy loader hiện có.
4. Chạy toàn bộ non-integration tests, architecture guard, schema compatibility, docs/JSON/source/card/CSV links và privacy scan. Cập nhật tasks/report đúng kết quả.

## Constitution Check

I — PASS: phạm vi nâng cấp rulebase theo yêu cầu; không sửa công việc Feature 003 ngoài tracking chung. II — PASS: metadata/validator trong rulebase, không I/O mạng ở runtime hoặc chạm schema/DB. III — PASS: không thêm dependency. IV — PASS về kế hoạch: TDD cho loader, kiểm tra tài liệu/config và suite/guard; kết quả ghi sau khi chạy.
