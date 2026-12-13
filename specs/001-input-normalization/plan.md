# Feature 001 Implementation Plan

**Spec:** [spec.md](spec.md). Ngày 13/12/2026.

## Thiết kế

Thêm DTO Source/SourceInterval/NormalizedTextContext tại `src/eng01/contracts/source.py`, export qua facade. Dùng Pydantic và thư viện chuẩn đã có. Đặt normalizer/trích URL/ánh xạ thuần tại `src/eng01/domain/normalization.py`, export qua domain facade. Không đổi AnalyzeRequest/EngineResponse hoặc endpoints.

NFC xử lý từng đơn vị canonical: gom starter và combining marks; giữ chung các starter có thể compose với nhau (Hangul). Mỗi đơn vị NFC ánh xạ bảo thủ về khoảng gốc; sau đó trim/gộp whitespace cùng mapping. Trích URL trên Source gốc để không làm thay đổi giá trị hoặc offset. Không có network I/O.

## Tệp và trình tự

1. Viết `tests/test_normalization.py` cho DTO/normalizer/mapping/URL/profile; chạy RED vì feature chưa có.
2. Tạo source DTO, normalizer và facade. Chạy GREEN test mục tiêu; thêm trường hợp hồi quy trước mỗi fix nếu phát hiện lỗi. Sau review, bổ sung validation URL chung tối thiểu trong `contracts/schemas.py` vì urlsplit chấp nhận host/percent escape sai; giữ schema/wire và URL gốc.
3. Mở rộng `src/eng01/export_contracts.py` sinh `Source.schema.json`, `NormalizedTextContext.schema.json`; không đổi các schema wire cũ ngoài diff thực sự cần thiết.
4. Ghi quyết định Source/mapping trong `docs/CONTRACT_DECISIONS.md`, kết quả trong `reports/INPUT_NORMALIZATION.md`; cập nhật CORE-01 với evidence và sinh BACKLOG.md từ CSV. Không đóng CORE-02/FND-02 vì detector/contract toàn hệ thống chưa xong.
5. Chạy tests non-integration, architecture guard, export consistency và tài liệu/CSV; rà diff, không commit/push.

## Constitution Check

| Nguyên tắc | Gate thiết kế | Căn cứ |
| --- | --- | --- |
| I | PASS | Một feature Source/normalizer; không sửa thành phần ngoài phạm vi |
| II | PASS | contracts/domain giữ thuần, public facade theo ARC-01 |
| III | PASS | Không dependency mới, dùng môi trường đã có từ checkout gốc |
| IV | PASS | TDD; chạy target tests trước, regression/guard/schema/docs ở cuối; chưa ghi kết quả chạy |

## Quyết định thực thi

Worktree riêng `eng01-input-normalization`, xuất phát cùng HEAD ca2f268 với checkout gốc. Dùng Python của .venv gốc và PYTHONPATH trỏ src worktree; không cài thêm môi trường/dependency. Baseline: 73 passed, 20 deselected. Bộ fixture kiểm thử là chuỗi tổng hợp, không chứa raw dataset. Không tạo lời hứa chấm điểm từ việc phát hiện URL.

## Constitution Check sau triển khai

I PASS: chỉ Source/normalizer, syntax validation cần thiết và docs/tracker liên quan. II PASS: architecture guard đạt, không đổi ranh giới/DB/FE/runtime MLOps. III PASS: không cài/thay dependency. IV PASS: target tests RED→GREEN, review độc lập và regression fixes, full non-integration/guard/schema/docs đạt theo [báo cáo](../../reports/INPUT_NORMALIZATION.md); integration tests DB không thuộc phạm vi và không chạy.
