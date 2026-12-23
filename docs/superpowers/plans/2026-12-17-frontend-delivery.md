# FE User / Admin Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox ('- [ ]') syntax for tracking.

**Goal:** Hoàn thiện phạm vi FE User / Admin theo các block được chủ dự án duyệt.

**Architecture:** Tái sử dụng modular monolith và public facades. Contracts/ports giữ ranh giới; CORE quyết định, Agent/KN/LLM bổ sung theo quyền, infrastructure thực hiện I/O.

**Tech Stack:** Python, PostgreSQL/pgvector và React/TypeScript hiện có; model/provider/dependency mới phải có gói DP04/DP05 được duyệt trước sử dụng.

**Spec:** [025 product delivery](../../../specs/025-product-delivery/spec.md); [kế hoạch tổng](../../planning/AI_AGENT_DELIVERY_PLAN.md); [interface catalog](../../planning/AI_AGENT_INTERFACE_CATALOG.md).

## Global Constraints
- Kế hoạch tổng thể đã duyệt; chỉ B00 được giao thực thi ở đợt này. Nội dung gói quyết định B00 còn chờ chủ dự án duyệt. Giữ production rules và real ML tắt; không tự bật sau khi test pass.
- Không ghi đè phần Anti; preflight HEAD/dirty paths và migration revision. Chỉ sửa file thuộc block; commit nhỏ theo đầu ra.
- CORE giữ quyết định; SELF_DECLARED, SIMULATED và INDEPENDENT_VERIFIED không thay thế nhau; reference KN không xác minh vụ việc.
- Giữ tối đa 3 câu hỏi toàn phiên, tối đa 1 LLM attempt/lượt gốc và timeout 3 giây; nhánh KN hit/abstain/include_explanation=false/MFI có 0 sends.
- SOFTWARE_ACCEPTED, QUALITY_QUALIFIED, ACTIVATED là ba điều kiện riêng. Policy chất lượng chưa ký hoặc thiếu quyền dữ liệu/môi trường thì báo BLOCKED.
- Không cài/tải hoặc gọi provider trước khi được duyệt chính xác model/package/phiên bản/quyền/chi phí; không tự mở rộng ngân sách bằng retry hay reflection.
- B00 ghi execution profile: $pythonExe là interpreter đã khóa, PYTHONPATH=src, test DB riêng và secret references; không hardcode credential.

## Review Focus
1. Đổi owner/khoản/revision sau khi đã có kết quả: output cũ không được tái dùng; kiểm ở B02/B06/B08/B09.
2. Nguồn bị thu hồi hoặc thiếu quyền: không tái dùng trong index/generation mới; kiểm ở B01/B04/B07/B08/B12.
3. ML/provider/DB lỗi hoặc disabled: trạng thái trung thực và fallback đúng, không fake score; kiểm ở B03/B07/B08/B11.
4. Nhiều câu/khoản và khoảng thời gian khác nhau: evidence không chuyển sai khoản/kỳ; kiểm ở B02/B05/B06.
5. Retry, restart và request đồng thời: không gửi/gán quota/publish hai lần; kiểm ở B06/B07/B08/B10/B12.

Các lớp input trên được sở hữu bởi test đã nêu trong block tương ứng của bộ năm subplan; không yêu cầu mỗi subplan tự xây lại chức năng của khối khác. Mọi task thừa hưởng cổng nghiệm thu của block, không được chỉ sửa để pass một fixture.

<a id="b09"></a>
## B09 — FE User: luồng đầu cuối, giải thích và khả năng tiếp cận

**Owner:** FE + BE. **Phụ thuộc:** B06, B08. **Mục tiêu:** Các chức năng U01–U05 dùng API thật trên hồ sơ đúng chủ, rõ bất định và không giả hoạt động AI.

**Files đề xuất:**
- Modify: frontend/package.json (thêm suite mới vào script test hiện có, không đổi dependency)
- Modify: frontend/src/main.tsx
- Modify: frontend/src/AssessmentEditor.tsx
- Modify: frontend/src/CaseHistory.tsx
- Modify: frontend/src/CoreTimeline.tsx
- Modify: frontend/src/AgentWorkbench.tsx
- Modify: frontend/src/core-api.ts
- Modify: frontend/src/style.css
- Create: frontend/tests/delivery-user-browser.mjs
- Create: frontend/src/product-api.test.ts

**Interfaces:**
- FE chỉ tiêu thụ API/contracts của B08; không tính lại risk, P1/P2, token budget hoặc trạng thái xác minh

### Task B09.1: Khép nhập nguồn/nhiều tin/người nói, phân tích, hỏi/sửa/dừng, phiếu, lịch sử và hướng dẫn; render evidence/modelXAI/KN/LLM theo đúng loại.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_user_analysis_context_report_history_guide — **Assert:** U01–U05 có luồng API thật input→context→report→history/guide; render đúng IDs/revision.
  - test_user_revision_conflict_unknown_and_degraded_paths — **Assert:** 409/expiry/UNKNOWN/OFF/UNAVAILABLE không hiển thị success hoặc kết luận đã xác minh.
  - test_user_reference_not_case_evidence_and_no_false_confidence — **Assert:** Reference hiển thị riêng evidence; không gán confidence hoặc VERIFIED do FE tự suy.
- [ ] Chạy npm.cmd --prefix frontend test; npm.cmd --prefix frontend run check; npm.cmd --prefix frontend run build; node frontend/tests/delivery-user-browser.mjs. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại npm.cmd --prefix frontend test; npm.cmd --prefix frontend run check; npm.cmd --prefix frontend run build; node frontend/tests/delivery-user-browser.mjs: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B09.2: Kiểm mobile/keyboard/focus/error announcements, auth/expiry/late response, escaping và consent khi export.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_user_logout_expiry_erases_private_drafts_and_late_results — **Assert:** Logout/expiry xóa draft riêng tư và loại response cũ, không hiện lại dữ liệu chủ trước.
  - test_user_unsafe_html_url_and_foreign_case_rejected — **Assert:** HTML/script không thực thi, URL nguy hiểm không mở trực tiếp; foreign case không hiển thị.
  - test_user_keyboard_mobile_and_accessible_error_recovery — **Assert:** Keyboard/focus/label/error recovery và viewport mobile dùng được; kiểm bằng browser và rà tay theo checklist.
- [ ] Chạy npm.cmd --prefix frontend test; npm.cmd --prefix frontend run check; npm.cmd --prefix frontend run build; node frontend/tests/delivery-user-browser.mjs. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại npm.cmd --prefix frontend test; npm.cmd --prefix frontend run check; npm.cmd --prefix frontend run build; node frontend/tests/delivery-user-browser.mjs: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Map đủ U01–U05 sang luồng thật; route có thể hợp nhất nếu không mất chức năng và được ghi mapping.
- Test browser qua FE→API→PG với các provider thực được duyệt; test double dùng cho nhánh lỗi phải gắn nhãn riêng.
- Không gọi LOW là chắc an toàn, không gán confidence/latency/token giả; chưa đo/không hỗ trợ có giải thích và hành động tiếp phù hợp.
- Không còn lỗi chặn thao tác, rò hồ sơ, mất draft/lượt do retry hoặc lỗi accessibility trọng yếu trong bộ đã chốt.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

<a id="b10"></a>
## B10 — FE Admin: dữ liệu, model, tri thức, batch và vận hành

**Owner:** FE + BE + MLOps. **Phụ thuộc:** B01, B03, B04, B07, B08. **Mục tiêu:** Đưa các chức năng A01–A17 từ prototype thành workflow có quyền và dữ liệu thật, không xây dashboard giả.

**Files đề xuất:**
- Modify: frontend/src/main.tsx
- Modify: frontend/src/case-api.ts
- Create: frontend/src/AdminWorkbench.tsx
- Create: frontend/src/KnowledgeAdmin.tsx
- Create: frontend/src/ModelInspector.tsx
- Create: frontend/src/BatchAudit.tsx
- Create: frontend/src/TelemetryView.tsx
- Create: frontend/tests/delivery-admin-browser.mjs
- Create: tests/test_delivery_b10.py

**Interfaces:**
- Admin chỉ gọi API có RBAC B08; mỗi thao tác duyệt/thu hồi/publish/rollback lưu actor, revision, reason và activation permission

### Task B10.1: Nối data/source/KB review/model/evaluation/release/settings/policies/feedback, giữ audit và không tự biến feedback thành nhãn gold.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_admin_approval_edit_reinvalidates_old_checks — **Assert:** Sửa candidate sau approve làm invalid approval/checksum cũ; không publish bằng kết quả đánh giá cũ.
  - test_admin_publish_revoke_rollback_with_role_and_revision — **Assert:** Đúng RBAC và expected_revision mới publish/revoke/rollback; preview không tự activation.
  - test_admin_model_inspector_shows_actual_run_or_not_run — **Assert:** Model view thể hiện actual artifact/version/run; NOT_RUN hoặc thiếu số liệu giữ null, không dùng synthetic demo như metric thật.
- [ ] Chạy npm.cmd --prefix frontend test; npm.cmd --prefix frontend run check; npm.cmd --prefix frontend run build; node frontend/tests/delivery-admin-browser.mjs; & $pythonExe -B -m pytest tests/test_delivery_b10.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại npm.cmd --prefix frontend test; npm.cmd --prefix frontend run check; npm.cmd --prefix frontend run build; node frontend/tests/delivery-admin-browser.mjs; & $pythonExe -B -m pytest tests/test_delivery_b10.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B10.2: Monitoring/trace/AgentOps/batch/export dùng chung bộ lọc/mẫu số và quyền; input thô không lọt telemetry hoặc CSV.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_admin_filters_totals_trace_and_export_same_ids — **Assert:** Lọc/export giữ cùng case/release IDs và mẫu số; trace không chứa raw secret.
  - test_admin_no_samples_means_null_latency_not_zero — **Assert:** Không quan sát nào → latency/accuracy null và sample_count=0, không 0ms/100%.
  - test_admin_csv_formula_privacy_and_cross_role_denial — **Assert:** CSV formula được vô hiệu, export loại private fields đúng role; cross-role mutation bị từ chối.
- [ ] Chạy npm.cmd --prefix frontend test; npm.cmd --prefix frontend run check; npm.cmd --prefix frontend run build; node frontend/tests/delivery-admin-browser.mjs; & $pythonExe -B -m pytest tests/test_delivery_b10.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại npm.cmd --prefix frontend test; npm.cmd --prefix frontend run check; npm.cmd --prefix frontend run build; node frontend/tests/delivery-admin-browser.mjs; & $pythonExe -B -m pytest tests/test_delivery_b10.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Map đủ17mã Admin trong ma trận UI; không đếm22màn prototype là22tính năng backend đã có.
- Các thao tác có API thật, role thực và audit; nút chưa khả dụng phải disabled có lý do, không diễn hoạt như đã triển khai.
- Phân biệt traffic runtime/mô phỏng, actual/modelled calls, metric thiếu/null; Inspector không dùng kết quả synthetic giả thành modelmetrics.
- Browser kiểm đầy đủ đường Userfeedback→Adminreview→Useroutcome và source/candidate→duyệt→publish→revoke; không tự bật thành phần ngoài quyền.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

## Xác minh và bàn giao
Python: & $pythonExe -B -m eng01.architecture_check phải PASS; pytest không tích hợp theo execution profile phải không có regression. Test tích hợp chạy trên DB riêng khi block dùng persistence; kiểm migration/rollback bằng phiên bản được cấp sau preflight. FE chạy unit/build và browser suite hiện có cộng suite mới, không thay browser thật bằng snapshot tĩnh. B11 xác minh toàn bộ môi trường sạch. Nếu môi trường/phê duyệt thiếu thì ghi NOT_RUN/BLOCKED cùng ảnh hưởng; không báo nghiệm thu phần đó.

Cập nhật backlog và HANDOFF theo bằng chứng. Thực hiện trọn block đã duyệt, tự sửa lỗi, commit nhỏ, báo cáo một lần; không dừng để hỏi duyệt từng test hay từng task.

B09 cập nhật package.json để product-api.test.ts thực sự được chạy (script hiện liệt kê file tường minh). Browser suites dùng harness/session/port hiện có, tự cleanup helper do mình tạo; không cài thêm browser framework. Các test User/Admin nêu trong task là tên case của suite .mjs/TS, không phải pytest selector.
