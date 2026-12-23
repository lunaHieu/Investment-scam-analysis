# B10 · API và quyền

| Endpoint | Vai trò |
|---|---|
| GET /internal/v1/admin/workspace | Đọc theo section, subject, kind, state, search, thời gian, cohort và snapshot. |
| POST /internal/v1/admin/catalog | RELEASE_ADMIN đăng ký JSON metadata, server kiểm artifact trong thư mục được phép. |
| POST /internal/v1/admin/policy-comparisons | RELEASE_ADMIN so policy tổng hợp, có idempotency và audit. |
| POST /internal/v1/admin/feedback/{id}/quarantine | Reviewer còn được giao, hồ sơ còn hạn, revision khớp. |
| GET/POST /internal/v1/admin/releases/... | Tái dùng B08. Header Idempotency-Key mới dùng ledger0018. |
| /api/v1/scam/batches/... | Quyền chủ lô B08. results.csv thêm status filter tùy chọn. |
| /api/v1/scam/feedback/{id}/resolve | Hợp đồng cũ, đúng reviewer và revision. |

Section session trả principal/grants/TTL. Ops, sessions, agentops, catalog và audit cần OPS_READ. Sources/releases/release-detail cần một grant KN hoặc RELEASE_ADMIN. CASE_REVIEWER chỉ dùng session, feedback và feedback-detail theo phân công. Quyền không được chọn từ frontend.

Section release-detail và feedback-detail không ghi snapshot chứa nội dung. Snapshot dùng cho danh sách/export sống10phút, kiểm quyền hiện hành. Feedback/session kiểm thêm điều kiện theo từng hồ sơ khi đọc lại. Cùng snapshot giữ cùng tập và mẫu số khi có bản ghi mới. Worker hiện có dọn snapshot và receipt hết hạn.

Model/data/integration metadata phân loại SYNTHETIC hoặc ACTUAL. Bản ACTUAL yêu cầu tham chiếu artifact. Thư mục tin cậy mặc định reports/local/admin-artifacts trên E, chỉ nhận basename và hash. Không nhận path do browser chọn. Không deserialize tệp.

Schema tại [OpenAPI nội bộ](../contracts/openapi.backend-internal.json), [AdminQuery](../contracts/AdminQuery.schema.json), [AdminPage](../contracts/AdminPage.schema.json), [CatalogRecord](../contracts/CatalogRecord.schema.json), [PolicyComparison](../contracts/PolicyComparison.schema.json).

Migration0018 tạo bảng mới và wrapper. Nâng/hạ chỉ thử trên DB riêng. Không chỉnh migration đã bàn giao0017 trở xuống. API công khai EngineResponse và P1 giữ nguyên.

## Tên kiểm trong work packet và bài kiểm thực tế

| Tên yêu cầu | Minh chứng thực thi |
|---|---|
| test_admin_approval_edit_reinvalidates_old_checks | Bộ B08-028, A11/A12 và test_admin_requires_live_grants_and_independent_review |
| test_admin_publish_revoke_rollback_with_role_and_revision | A11/A12, test_kn_lifecycle_revoke_and_rollback_never_restore_revoked_source và browser hai người |
| test_admin_model_inspector_shows_actual_run_or_not_run | A07/A08, test_b10_artifact_trust.py, admin-api.test.ts |
| test_admin_filters_totals_trace_and_export_same_ids | test_time_cohort_error_counts_and_all_export_pages_share_snapshot và admin-export.test.ts |
| test_admin_no_samples_means_null_latency_not_zero | Các ca đuôi04 và B10_ADMIN empty metrics |
| test_admin_csv_formula_privacy_and_cross_role_denial | admin-api.test.ts, test_batch_filtered_export_rechecks_owner và hồi quy export_csv B08 |

Các tên yêu cầu là nhãn trong kế hoạch. Dùng tên bài kiểm thật và ID ở B10_CASE_RESULTS.csv để tìm kết quả trong JUnit, không ghi nhãn kế hoạch như một pytest selector đã chạy.
