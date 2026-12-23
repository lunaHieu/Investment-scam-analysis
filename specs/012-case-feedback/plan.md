# Kế hoạch triển khai

1. Migration 0010 lưu phản hồi và quyền người rà soát. Hàm PostgreSQL kiểm chủ, quyền, TTL, replay và revision trong cùng giao dịch, khóa theo request như BE-08.
2. DTO, application service, adapter và route dựa trên ranh giới CaseAccess hiện có. CLI cấp vai trò và gán reviewer cho hồ sơ.
3. Kiểm hai chủ, reviewer được gán/chưa gán, Admin, replay và tranh chấp. Kiểm P1/P2, lỗi giữa giao dịch, hết hạn và xóa. Chạy PostgreSQL pgvector, hồi quy API và ghi báo cáo.
