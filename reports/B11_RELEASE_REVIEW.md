# B11 · Review toàn nhánh

Review độc lập `df8d797..ea7e6f5`:0Critical,2Important,0Minor. Nghiệm thu source `163bffdea49194be1b6fd2d9faadef18c2a62424` sau sửa và chạy toàn pipeline. Không có reviewer thứ hai thay thế hồi quy.

| Phát hiện | Sửa và bằng chứng |
|---|---|
| Chỉ đếm test,2node restore trùng vẫn có thể qua |43e84fe khóa inventory, loại duplicate/missing/substituted; giữ tham số IPv6;163bffd giữ tên Node thật. test_duplicate_unrelated_restore_nodes_do_not_prove_two_drills và test_every_required_unit_identity_is_mandatory RED→GREEN |
| Bộ chấm gán XML cũ vào SHA manifest mới |43e84fe kiểm toàn bộ provenance và đọc đường XML từ receipt đã xác minh. test_report_rejects_mixed_source_evidence RED→GREEN, đối chứng test_report_uses_checked_receipt_path đạt |

9/9gate cuối đạt trên archive commit sửa. Không còn Critical/Important đã biết hay ca bắt buộc còn lệch. [Kết quả](B11_GATE_RESULTS.json).

## Quyết định và giới hạn giữ lại

- Ledger PowerShell/Python thay parser task-brief Bash cho plan tiếng Việt; bù bằng checklist và log, tránh mất brief qua phiên.
- Chuẩn hóa SHA protocol về LF; không đổi48ca, mix/ngưỡng. Có kiểm hồi quy chống lệch nền tảng.
- Gate cục bộ kiểm integrity, không chứng thực độc lập trước người giả toàn bộ log/hash. Trust bên ngoài cần quy trình riêng.
- ZIP chỉ có source, thiếu dependency và không cấp quyền deploy; không thể triển khai bằng ZIP một mình.
- CI remote CONFIGURED_NOT_RUN theo giới hạn mạng; chưa có bằng chứng chạy trên runner GitHub.
- ML/dense quality và MFI receiver ngoài profile này, phải kiểm/duyệt trước kích hoạt.
- Hồ sơ/backlog chốt sau acceptance; SHA tài liệu về sau khác source đã kiểm, không giả chạy lại phần mềm chỉ vì sửa báo cáo.

## Lỗi khác đã xử lý trong block

Schema từng phụ thuộc env runtime, nay profile cố định. So khớp chuẩn hóa LF/CRLF. Receipt từng trùng raw performance, nay tách tên và pin hash cả package. Harness dùng TTL gốc thật và late-answer revision hợp lệ; API quản trị dùng đúng GET; đổi surface phải tải trang mới. Log lỗi được giữ local, không sửa expected để lấy PASS.
