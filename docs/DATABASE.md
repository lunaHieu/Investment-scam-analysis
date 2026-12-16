# Thiết kế và vận hành database ENG01

Cập nhật 16/12/2026. Migration hiện hành của backend là 0012_case_assessments. Cụm kiểm thử đang chạy PostgreSQL 17.5 và pgvector 0.8.0 tại 127.0.0.1:56475, database eng01_verify_test_be08. Các đoạn dưới đây ghi cấu hình phát triển ban đầu, chưa được tự động nâng cấp. Xem [assessment](../reports/ASSESSMENT_INPUT_COMPLETION.md).

Bản ghi ngày 13/12/2026 có migration 0007_security_boundaries. PostgreSQL 17.12, pgvector 1.0.0, database eng01_dev trên 127.0.0.1:55432. Đây là database riêng của dự án, không thay đổi PostgreSQL 13 trên máy.

## 1. Ranh giới quyền

| Vai trò | Credential local | Quyền sử dụng |
| --- | --- | --- |
| eng01_app | .env | Backend; đọc metadata được cho phép, ghi yêu cầu/prediction/P1/phiên/fact/candidate pending. Không DDL, không superuser/BYPASSRLS, không duyệt/publish, không sửa/xóa P1. |
| eng01_migrator | .env.migration | Sở hữu schema/bảng/function; chạy Alembic và chuẩn bị draft tri thức. Không SUPERUSER/CREATEROLE/CREATEDB. |
| eng01_maintenance | .env.maintenance | Chỉ gọi hàm thu hồi dữ liệu hết hạn có giới hạn batch. Không được đọc nội dung nguồn hoặc xóa tùy ý. |
| eng01_reviewer | .env.review | Xem draft tri thức/candidate đã khử dữ liệu; review và gọi publish/rollback có kiểm tra. Không được đọc nguồn phân tích người dùng. |
| eng01 | .env.db-admin | Bootstrap administrator của container, chỉ dùng provision/backup/test DB riêng; backend không load file này. |

Mọi file credential đều Git-ignore. Tách file/DB role không phải sandbox giữa các process chạy cùng tài khoản Windows: chủ workspace vẫn có thể đọc các file này. Khi triển khai nhiều người/production phải cấp secret theo process và có authentication/authorization thực cho giao diện quản trị. Không truyền credential admin/migration/review sang frontend.

## 2. Các bảng

Giữ 11 bảng nền và bổ sung đúng 4 thực thể cần cho vòng đời nguồn và release tri thức, thành 15 bảng nghiệp vụ. alembic_version là bảng kỹ thuật riêng.

| Nhóm | Bảng | Mục đích |
| --- | --- | --- |
| Phân tích | analysis_requests | ID, hash nội dung, url_fingerprints, caller và TTL bất biến theo thời gian server. |
| Phân tích | analysis_sources | Source gốc tạm thời, checksum, provenance, expiry và thời điểm purge. |
| Phân tích | extracted_features | Payload đặc trưng tạm, hết hạn cùng request. |
| Phân tích | model_predictions | Snapshot điểm/phiên bản/lineage, không cho UPDATE. |
| Phân tích | p1_assessments | P1 bất biến, prediction_id, snapshot phiên bản và locator metadata. |
| Xác minh | verification_sessions | Request/P1, phiên bản CTX/KB, question_snapshot đã chốt, revision và counter. |
| Xác minh | verification_turns | Câu trả lời mã hóa, fact UNVERIFIED, idempotency/payload hash và revision của lượt. |
| Xác minh | p2_shadow_assessments | P2 riêng, tham chiếu P1/CTX đúng phiên, mã luật và advice_codes. |
| Tri thức | knowledge_base | Nguồn/locator/quyền dùng, checksum nội dung, embedding profile, full-text. |
| Tri thức | question_bank | Câu hỏi theo release, fact_id, CTX code và options. |
| Tri thức | knowledge_releases | Draft/published, người chuẩn bị/duyệt, manifest và embedding profile. |
| Tri thức | knowledge_active_release | Con trỏ release đang sử dụng; không sửa lịch sử release trước. |
| Tri thức | knowledge_release_events | Sự kiện PUBLISH/ROLLBACK append-only, trước/sau, checksum và DB actor. |
| Tri thức | kb_candidates | Candidate đã có sanitization_version; runtime chỉ được tạo pending. |
| Vận hành | audit_and_integration_logs | Mã sự kiện, endpoint, generation mode và độ trễ; không dùng làm kho raw input. |

## 3. Request → prediction → P1

```text
analysis_requests ──► analysis_sources (content có TTL)
        │
        ├──► model_predictions ──► p1_assessments
        │          │                    │
        │     lineage/hash         metadata source/locator/version
        │                               │
        └────────────────────► verification_sessions ──► turns
                                         │
                                         └──► P2 Shadow
```

P1 có FK prediction_id cùng request_id. Trigger đối chiếu điểm, model/calibration, Rulebase, preprocessing và extractor với prediction đã chọn. P1 không có điểm ở Cổng 1 có thể không có prediction; vẫn phải có nguồn và snapshot phiên bản hợp lệ. KB nếu được tham chiếu phải là release published.

lineage chứa checksum model/calibrator và ID manifest dữ liệu/chia tập. DB kiểm tra cấu trúc/quan hệ, không thể tự xác nhận artifact trên filesystem thực sự tồn tại hoặc chất lượng mô hình. Runtime/MLOps phải kiểm tra hash và release trước khi suy luận.

P1 chỉ lưu metadata evidence: span_id/source_id/rule_id/offset/severity. matched_text và câu giải thích tự do không được ghi vào snapshot P1. Muốn dựng lại đoạn trích phải dùng Source còn hiệu lực; hết TTL thì chỉ còn metadata/hash, không thể khôi phục nguyên văn từ hash. Attribution phải trỏ evidence có thật. Các đoạn limitation/advice được render từ template có phiên bản.

## 4. Phiên và giao dịch

verification_store.py là repository giao dịch, không phải Agent đã hoàn thiện. Application sau này chọn câu hỏi; repository chốt question_snapshot và phiên bản KB, không cho trả lời câu khác hoặc đổi bank giữa phiên.

- Start dùng unique(request_id,idempotency_key), khóa bản ghi và hash payload. Key được hash trước khi lưu; cùng key khác payload gây IdempotencyConflict.
- Answer khóa session FOR UPDATE, kiểm tra revision và retry trước khi ghi lượt mới.
- Trigger tự cập nhật turn_count/revision, tối đa 3 fact khác nhau; lượt thứ ba đóng phiên. App không được tự sửa counter.
- Retry đáp án cũ không cộng lại lượt; receipt giữ revision của lần ghi gốc. API tương lai phải đọc snapshot hiện hành trước khi cập nhật UI, không dùng receipt cũ ghi đè phiên mới hơn.
- P2 phải khớp P1 gốc, CTX version và sàn điểm; ABSTAINED không tạo P2. advice_vi cũ bị yêu cầu NULL; dùng advice_codes để tránh lưu narrative vào metadata.

Chưa triển khai lựa chọn câu hỏi theo CTX, tính tổng delta P2 hoặc route Agent hoàn chỉnh. Các phần đó dùng repository này qua ports/application khi phát triển tiếp.

## 5. TTL và dữ liệu được giữ

Server chốt created_at và expiry trong tối đa 10 phút. Không cho cập nhật để gia hạn request. URL gốc ở analysis_sources, còn analysis_requests chỉ giữ fingerprint.

RLS chặn tài khoản runtime đọc content/feature đã hết hạn ngay cả trước lượt worker tiếp theo. Worker retention chạy mỗi 5 giây, dùng role maintenance để gọi eng01_purge_expired, batch 100, giới hạn tối đa 1000. Worker đặt source.content=NULL/purged_at và xóa feature payload hết hạn; giữ hash, locator và snapshot P1/P2.

Đây là retention của payload nguồn/đặc trưng tạm. Mã fact, thông tin reviewer và metadata vẫn có thể là dữ liệu cần quản lý quyền/thời hạn. Chính sách xóa metadata dài hạn, backup retention, media cache và quyền người dùng cuối phải được chốt khi triển khai các luồng đó; không coi worker hiện tại là đã giải quyết mọi yêu cầu lưu/xóa dữ liệu.

```powershell
# Chạy một lượt bảo trì:
.\.venv\Scripts\python.exe -m eng01.infrastructure.retention --once

# up tự chạy worker cùng BE/FE; down dừng đúng các process dự án:
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 up
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 status
```

## 6. Release tri thức

Người chuẩn bị tạo DRAFT bằng workflow có quyền phù hợp. Bản ghi KB cần source_url, source_locator, rights_record, retrieved_at và checksum đúng nội dung. Embedding nếu có phải khớp model/dimension/version của release. Những trường này ghi nhận provenance kỹ thuật, không tự chứng minh nguồn đáng tin hoặc quyền sử dụng hợp lệ.

Reviewer xem nội dung/quyền/leakage, tính manifest qua eng01_release_digest, rồi dùng eng01_publish_knowledge(version,reviewer_id,expected_sha). DB chặn tự duyệt cùng prepared_by, manifest sai hoặc draft bị thay đổi; published content/metadata bị khóa. Danh tính nghiệp vụ reviewer cần được hệ thống quản trị xác thực sau này; DB hiện ghi cả reviewer_id và session_user để truy vết.

Rollback dùng eng01_rollback_knowledge(version,reviewer_id,expected_sha), chỉ trỏ về bản đã publish đúng checksum, đồng thời thêm event. Publish/rollback dùng khóa giao dịch chung để previous_version trong audit phản ánh đúng chuyển tiếp khi chạy đồng thời.

Runtime không thấy draft KB/question qua RLS. Runtime có thể đọc lịch sử published để trả lời phiên đã pin release cũ. Retrieval mới phải JOIN knowledge_active_release để lấy đúng phiên bản đang hoạt động; không chỉ WHERE is_active. Chưa seed nguồn hoặc phát hành tri thức thật trong lần thay đổi này.

## 7. Migration, kiểm thử và phục hồi

0001 được giữ nguyên. Các migration nối tiếp 0002–0007 có preflight, không tự bịa lineage/backfill cho dữ liệu đã tồn tại. Các bước có thể làm mất lịch sử không cho downgrade âm thầm. Có bản dump trước thay đổi tại reports/local/pre_0002_db_backup.dump; không commit hoặc ghi đè DB hiện hành để thử restore.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 migrate
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 check -DatabaseTests
```

Integration tests dựng một database eng01_test_<UUID> riêng từ đầu, chạy đủ chuỗi migration, kiểm tra quyền/constraint/concurrency/TTL/release rồi xóa đúng database tự tạo. Test dùng admin credential chỉ cho việc tạo/xóa DB test local đã giới hạn host/port/tên; không dùng user runtime để làm DDL. Các test cũ trên eng01_dev dùng transaction rollback.

Backup hiện mới là restore point local trước migration, chưa có lịch backup hoặc diễn tập phục hồi định kỳ. Xem reports/DATABASE_HARDENING.md cho kết quả thực thi và giới hạn.
