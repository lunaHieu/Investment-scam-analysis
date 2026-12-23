# B00 — triển khai và hồ sơ quyết định
17/12/2026 · Đã hoàn tất phần triển khai và chuẩn bị gói B00, gồm một lượt review độc lập và sửa đối chứng. **DP01–DP10 và ngưỡng chưa được owner duyệt.**

[Gói review một lần](../docs/planning/B00_DECISION_PACKAGE.md) · [34 ngưỡng](../docs/planning/B00_METRIC_GATES.md) · [Kết quả máy đọc](B00_IMPLEMENTATION.json).

## Đã triển khai
- Manifest/capability/policy/evidence/approval/readiness DTO immutable, reject extra fields, pin commit/profile/hash và input profile.
- Gate thuần kiểm approval đúng digest/scope, evidence đúng policy digest và thứ tự duyệt/evaluation, component thực được chấp nhận, số strict finite, component OFF/UNAVAILABLE/EXPERIMENT_ONLY, thiếu metric/cỡ mẫu/bound và ngưỡng. Không chuyển test approval sang candidate thực, không kích hoạt runtime.
- Gói DP01–DP10 có mục tiêu, dữ liệu/quyền/nhãn, model revisions/hashes/package pins/resource, LLM/privacy/cost, input/batch limits, ownership và release/ops policy. Tất cả là đề xuất rõ trạng thái.

## Kiểm đã chạy
- RED:21 ca gate chưa tồn tại fail; sau triển khai21 pass. Bổ sung đảo chiều confidence bound3 fail → sửa →26 pass toàn file.
- Trên source đã commit ca904b9: **1807 passed,4 skipped,100 integration deselected**,2 cảnh báo sklearn có từ trước;41 ca B00 nằm trong tổng1807. Architecture PASS.
- 34 template ngưỡng hợp lệ về kiểu; CSV/JSON trùng nội dung;193 link nội bộ trước tạo báo cáo không thiếu đích; ba tracker CSV/MD đồng bộ; diff check PASS.
- Candidate thực có10 MISSING_APPROVAL, quality=false, activation=false: **BLOCKED đúng kỳ vọng**. Đây không phải ca lệch kiểm thử.
- Không kiểm DB/FE trong block thuần này; không sửa migration/FE hoặc runtime composition. Không train/gọi ML dự án, encoder, reranker hoặc provider. Các unit test hiện hữu có fit dữ liệu toy, không phải chạy pipeline ML dự án.

## Giới hạn
Chưa có tập xác nhận mới, full dependency resolver/encoder benchmark, provider account test hoặc quality evidence cho các block sau. Số trong gói là mục tiêu cần duyệt, không phải metric đã đạt. DTO approval/evidence chỉ nhận từ caller nội bộ tin cậy; không xác thực chữ ký hay request người dùng. B08 phải resolve registry authority trước dùng làm runtime policy.

Giữ chín production FIN/URL tắt, bootstrap không nối inference thật, reference session ML OFF, CORE API mặc địnhfalse. B00 không sửa bootstrap/config để bật chức năng. HEAD/status của checkout Anti giữ nguyên sau kiểm.

## Change Ledger
| File | Symbol / nội dung | Mục đích |
| --- | --- | --- |
| src/eng01/contracts/product_release.py | DTOs + review_digest | Hợp đồng review có pin và không sửa mutable payload |
| src/eng01/application/product_release.py | check_product_release | Chặn thiếu approval/evidence, tách software/quality/activation |
| src/eng01/contracts/__init__.py; application/__init__.py | public exports | Giữ import qua facade |
| tests/test_delivery_b00.py |41 ca | Phủ scope/pins/approvals/CI/min_n/input/default-off |
| docs/planning/B00_*; docs/adr/005-product-release-gates.md | Gói quyết định/ngưỡng/quyền | Owner review một lần, không ký thay |
| Backlog/spec/plan/entrypoints | Trạng thái/links | B00 preparation xong, nội dung chờ duyệt, không tự DONE các block khác |


## Review độc lập và sửa trong một lượt
Một reviewer độc lập kiểm range6b144fd..1612b6d và probe adverse/positive, tìm0 Critical/4 Important. Đã tái hiện10 ca thất bại trước sửa và sửa tại ca904b9:
1. Metric bắt buộc chỉ nhận component thực đã qua capability gate; optional missing/OFF/UNAVAILABLE không tạo quality.
2. Evidence gắn digest policy có metric/slice/ngôn ngữ/đơn vị mẫu/operating point; policy duyệt trước evaluation, report hoàn tất trước mọi release approval.
3. Bool không còn chuyển thành số threshold/estimate/CI.
4. Thêm coverage gates COV-01/COV-02 với mẫu số chốt trước; không bỏ UNKNOWN/lỗi để tăng điểm.

Không chạy review độc lập lần hai; executor kiểm sửa bằng41 ca và full suite1807 trên commit. Hai ghi chú tài liệu được xử lý khi đồng bộ hồ sơ cuối: status plan và recipe hash. Không còn Critical/Important chưa xử lý trong phạm vi B00. Model/dependency/provider/data/DB/SLO thực tế vẫn chưa được đánh giá, không gọi là quality-qualified.

Ba phần reviewer chưa đánh giá được chốt phạm vi rõ: registry/auth thuộc B08; các runtime focus liên khối thuộc B01–B12; compatibility/quality ngoài máy chưa có bằng chứng giữ NOT_RUN. Không giấu thành PASS.

## Tái lập và bàn giao
Gate tests: python -B -m pytest tests/test_delivery_b00.py -q.
Regression không DB: python -B -m pytest -q -m "not integration" -rs.
Architecture: python -B -m eng01.architecture_check.
Dùng interpreter đã khóa và PYTHONPATH=src; không tự cài package để chạy.

Component hash candidate lấy binary git show của hai file contracts/product_release.py rồi application/product_release.py tại commit ca904b9, nối bytes theo thứ tự rồi SHA256; không hash text PowerShell đã đổi CRLF. Recipe đầy đủ trong B00_RELEASE_REVIEW.json.
Gói quyết định có lock hashes tại B00_DECISION_PACKAGE_LOCK.json; lock này không phải chữ ký owner. Tất cả10 decision records vẫn PROPOSED,34 metric templates chưa materialize lên dataset/model/hardware thật.
