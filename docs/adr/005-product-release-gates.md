# ADR-005 — Release review nội bộ, không tự activation
17/12/2026. **Decided cho implementation B00; DP01–DP10 và ngưỡng vẫn PROPOSED.**

## Quyết định
- Dùng DTO immutable/extra-forbid cho manifest, component pin, capability, metric policy/evidence, approval record và readiness.
- Manifest pin commit, policy/input profile và component version/hash/profile. Review digest canonical bao gồm nội dung hồ sơ/evidence, loại approval envelopes để tránh vòng hash.
- Mọi DP01–DP10 cần record APPROVED đúng digest/scope/owner trước readiness. Record là input nội bộ có nguồn đáng tin, không phải chữ ký mật mã hoặc permission từ request người dùng.
- OFF khác UNAVAILABLE; sai pin, thiếu required component, thiếu policy/evidence/min_n/confidence bound đều giữ BLOCKED. Cận trên chỉ dùng <=, cận dưới chỉ >=.
- Tách software_accepted, quality_qualified, activation_allowed. SOFT nội bộ có thể được nhận phần mềm khi chưa có quality, nhưng không đủ để activation; pilot/production bắt buộc quality requirements.
- Hàm thuần không I/O và không thay bootstrap/config. Wiring authority registry và runtime là B08; gate không được quảng bá như security enforcement đã hoàn chỉnh.
- Giá trị MetricEvidence/CI từ evaluator có report hash và được duyệt gắn manifest; B00 không thay evaluator dữ liệu độc lập của B01/B11. Trường ZERO_UPPER_95 tính trực tiếp cận trên exact một phía cho zero-error; các CI khác do evaluator tương ứng tính/kiểm.

## Hệ quả
Thay code/data/model/evidence/scope làm approval cũ không còn khớp; đây là review release, không yêu cầu user duyệt từng commit phát triển. Fixture approval chỉ dùng trong test, không ký candidate thật. Gate mặc định candidate B00 thiếu10 approvals là BLOCKED, đúng kỳ vọng.

B00 không thêm dependency, database migration, API hoặc quyền provider. [Gói quyết định](../planning/B00_DECISION_PACKAGE.md) có đề xuất để review, không phải quyền install/call/activation đã có.

Sau review B00: required metric bắt buộc trỏ component thực được chấp nhận; evidence bind digest của policy có slice/sampling unit/operating point, có start/completion timestamps và thứ tự duyệt; số hữu hạn dùng strict=True để loại bool. Ngưỡng coverage COV-01/02 vẫn là đề xuất cần owner duyệt.
