# Kết quả hoàn thiện lớp dữ liệu ENG01

Ngày 13/12/2026. Head: 0007_security_boundaries. Migration 0001 giữ nguyên; 0002–0007 là các bước forward mới. Có bản dump local trước thay đổi ở reports/local/pre_0002_db_backup.dump.

## Đã áp dụng và kiểm tra

- 15 bảng nghiệp vụ: giữ 11 bảng nền, thêm analysis_sources, knowledge_releases, knowledge_active_release và knowledge_release_events. Có 38 index trong schema public, gồm index PK/unique và index truy vấn/expiry/full-text.
- Backend dùng eng01_app, không SUPERUSER/CREATEROLE/CREATEDB/BYPASSRLS; không DDL, TEMP, TRUNCATE P1, sửa/xóa snapshot hoặc publish tri thức. Credential runtime/migration/maintenance/review/admin được tách file và Git-ignore.
- Prediction bất biến; P1 liên kết đúng prediction/request và đối chiếu score/model/calibration/Rulebase/preprocessing/extractor. Snapshot giữ metadata source/locator/phiên bản; không lưu matched_text trong P1. P2 đối chiếu P1/CTX, sàn điểm, ABSTAINED và advice identifiers.
- Request TTL chốt theo đồng hồ server, không gia hạn. Source có hash/provenance, content tạm; RLS che nguồn/feature hết hạn. Worker maintenance chạy 5 giây, purge source content và xóa feature payload theo batch có giới hạn. Không sửa P1 để purge.
- Repository phiên dùng row lock, revision, hash idempotency/payload, offered-question snapshot và version KB. Retry không nhân đôi lượt; đáp án đồng thời chỉ một cập nhật revision thành công; ba lượt đóng phiên. Đây là persistence, chưa phải Agent chọn câu hỏi/tính delta P2.
- Knowledge có nguồn/locator/quyền dùng/checksum/embedding profile và draft/published release. Runtime không thấy draft nội dung, không tự phê duyệt candidate. Review độc lập + manifest bắt buộc; published content bất biến. Publish/rollback cập nhật con trỏ và append event với khóa giao dịch chung.
- Trigger/function có search_path tin cậy; runtime không có quyền tạo temporary schema objects để shadow quan hệ. Database PostgreSQL 13 cũ không thay đổi.

## Kiểm chứng thực tế

93 kiểm thử runtime đạt, gồm guard kiến trúc, các kiểm thử sẵn có và 14 bài về lớp DB mới. Bộ DB mới tạo database test UUID riêng, chạy từ migration đầu tới head, thử quyền runtime/reviewer, lineage/source mismatch, snapshot immutability, retry/parallel start/parallel answers, giới hạn phiên, TTL/RLS/purge, review/manifest/rollback và publish đồng thời. Test DB được xóa sau chạy; dữ liệu test trên dev được rollback.

Frontend TypeScript/build và pip check đạt. BE/FE/database/retention được khởi động lại thành công. Health qua proxy FE báo database_ready=true, role eng01_app an toàn. Cả 15 bảng nghiệp vụ hiện không có bản ghi; chưa seed hoặc publish dữ liệu tri thức thật. 14 tài liệu gốc giữ nguyên checksum.

93 kiểm thử runtime không đồng nghĩa toàn bộ 58 ca nghiệm thu ADD-03 đã chạy hoặc mô hình đạt chất lượng. Tests về schema cũng không xác minh tính đúng của dataset, nguồn tri thức ngoài hệ thống hay quyền dữ liệu do người chuẩn bị khai báo.

## Giới hạn còn lại

- Chưa có pipeline phân tích/model thật, Agent policy/service hoàn chỉnh, retrieval/LLM service hoặc giao diện quản trị xác thực người review.
- Lineage là snapshot/hash/manifest ID. Việc kiểm tra artifact tồn tại, chữ ký/phê duyệt và chất lượng model nằm ở pipeline phát hành tương ứng.
- Worker bảo vệ payload nguồn/feature tạm; lưu/xóa metadata, mã fact, backup, cache/media và yêu cầu quyền riêng tư dài hạn cần chính sách/implementation riêng khi các luồng đó được xây.
- Metadata-only yêu cầu projection đúng từ DTO và redaction thật cho candidate. Constraint/sanitization_version không tự chứng minh đã loại mọi PII.
- Backup mới là restore point local; chưa có lịch backup hoặc diễn tập phục hồi định kỳ. Không có kết quả benchmark tải hoặc vector retrieval trên dữ liệu thật.

Hướng dẫn: docs/DATABASE.md. Trạng thái vận hành: reports/LOCAL_SETUP_STATUS.json.
