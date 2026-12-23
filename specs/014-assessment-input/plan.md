# Kế hoạch

1. Migration 0012 và persistence có quyền theo chủ, TTL, source hash, lineage và idempotency.
2. Application dùng normalizer và AnalysisService hiện hành. Lưu rõ trạng thái tiếp nhận khi detector/model còn thiếu. Giữ policy Cổng 1.
3. Giao diện nhập/sửa, trạng thái bản nháp, nguồn gốc và highlight theo code point. Liên kết lịch sử và feedback với đúng assessment.
4. Kiểm validate, nhánh Cổng 1, URL nhúng, Unicode, role, replay/race/rollback, TTL và browser.
