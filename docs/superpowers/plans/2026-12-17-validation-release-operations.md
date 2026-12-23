# Kiểm định, phát hành và vận hành Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox ('- [ ]') syntax for tracking.

**Goal:** Hoàn thiện phạm vi Kiểm định, phát hành và vận hành theo các block được chủ dự án duyệt.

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

<a id="b11"></a>
## B11 — Đánh giá tổng thể, bảo mật, CI/CD và release candidate

**Owner:** Cả bốn khối, BE điều phối. **Phụ thuộc:** B01, B02, B03, B04, B05, B06, B07, B08, B09, B10. **Mục tiêu:** Có RC tái lập, đánh giá thành phần/trajectory/end-to-end và diễn tập lỗi/bảo mật trước pilot có kiểm soát.

**Files đề xuất:**
- Modify: scripts/dev.ps1
- Modify: docs/LOCAL_SETUP.md
- Modify: compose.yaml
- Modify: scripts/check_core021.py
- Create: scripts/check_product_release.py
- Create: .github/workflows/product-checks.yml
- Create: tests/test_delivery_b11.py

**Interfaces:**
- check_product_release.py --manifest PATH --evidence-dir PATH -> exit0 only when every required gate has current evidence; optional/blocked gates never treated as PASS

### Task B11.1: Chạy unit/contract/PG/browser/architecture/static/supply-chain/security và eval mới đã khóa; so trace trước-sau, không chỉ đáp án cuối.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b11_goal_tool_context_poisoning_and_secret_canaries — **Assert:** Các canary goal hijack/tool misuse/context poison không đổi policy, mở quyền hoặc lộ secret.
  - test_b11_locked_eval_and_trace_steps_reproduce_on_commit — **Assert:** Khóa data/config/commit trước chạy; phát lại cho cùng action/evidence/reason, các sai lệch được liệt kê.
  - test_b11_critical_test_skip_blocks_release_claim — **Assert:** Critical test SKIP/NOT_RUN không được tính PASS; gate thiếu evidence chặn readiness đúng stage.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b11.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b11.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B11.2: Dựng RC từ commit trong môi trường sạch đã khai báo, kiểm artifact/schema/config parity, load/fault/backup/restore/kill-switch/rollback và go-no-go.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b11_clean_environment_smoke_with_pinned_components — **Assert:** Môi trường sạch theo lock/profile tái lập smoke và artifact parity; không dựa package ngầm trên máy tác giả.
  - test_b11_provider_timeout_db_fault_and_backpressure_have_safe_states — **Assert:** Fault injection provider/DB/quá tải giữ timeout/backpressure/degraded status và quota, không success giả.
  - test_b11_candidate_cannot_promote_without_quality_and_activation_record — **Assert:** RC nội bộ không đòi pilot đã hoàn thành; promotion pilot/production vẫn cần quality+activation record tương ứng.
  - test_b11_approved_load_latency_cost_budgets — **Assert:** Chạy tải trên hardware/profile DP10: P50/P95, throughput/error/concurrency và cost có mẫu số; so ngưỡng DP02/DP10 đã ký, không giả số từ mock provider.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b11.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b11.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Không còn Critical/Important chưa xử lý trên phạm vi RC; nguồn/case/quyền/risk-authority/unsafeexternalaction invariants đạt toàn bộ bộ an toàn đã duyệt.
- Metrics thực theo DP02, confidence/cỡ mẫu/cohort đầy đủ; dữ liệu/tập kiểm hoặc nguồn lực chưa đủ thì RC nội bộ/experimental, không gọi production-qualified.
- CI lặp lại được trên commit và artifact đã pin, ghi dependency/model/data/prompt/index versions; relevant tests skip không tính PASS.
- Không publish/deploy ra ngoài hoặc bật model/luật chỉ vì đóng block; RC và pilot profile được bàn giao để xét B12 và approval riêng.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

<a id="b12"></a>
## B12 — Pilot, monitoring, feedback và vòng cải tiến sau phát hành

**Owner:** Cả bốn khối, owner vận hành. **Phụ thuộc:** B11. **Mục tiêu:** Đóng vòng quan sát→rà soát→sửa dữ liệu/model/prompt/KN→đánh giá lại→duyệt release, có sự cố/thu hồi và ngừng dịch vụ.

**Files đề xuất:**
- Modify: src/eng01/infrastructure/retention.py
- Modify: src/eng01/application/case_access.py
- Modify after B00: src/eng01/application/product_release.py (chưa tồn tại ở baseline)
- Modify: docs/LOCAL_SETUP.md
- Create: docs/operations/AI_AGENT_RUNBOOK.md
- Create: tests/test_delivery_b12.py

**Interfaces:**
- Feedback/incident records reference case/revision/release with privacy-safe metadata; no direct feedback-to-model or feedback-to-KN publish path

### Task B12.1: Giám sát chất lượng khi có nhãn, drift/coverage/tool errors/grounding/cost/latency và escalations; giữ cửa sổ, mẫu số và dữ liệu tối thiểu.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b12_unlabelled_drift_not_called_accuracy_drop — **Assert:** Drift chưa có nhãn chỉ báo input/output shift; không gán accuracy giảm khi chưa có ground truth.
  - test_b12_feedback_quarantine_before_training_or_kn — **Assert:** Feedback vào quarantine/review, không tự train hoặc publish KN; adjudication có actor/reason/version.
  - test_b12_incident_kill_switch_preserves_history_and_quota — **Assert:** Kill-switch ngăn send/action mới, giữ receipt/history/quota và có audit; rollback diễn tập được.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b12.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b12.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B12.2: Diễn tập thu hồi nguồn/model, xóa/forget case trên DB/vector/cache/log, rollback và vòng tái đánh giá; ghi người chịu trách nhiệm/điều kiện kết thúc pilot.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b12_delete_case_removes_active_memory_and_case_vectors — **Assert:** Xóa case làm active memory/cache/case vectors mất khả năng truy cập; backup retention được ghi, không hứa xóa tức thời backup bất biến.
  - test_b12_revoked_source_no_new_generation_and_old_history_labelled — **Assert:** Nguồn revoked không tham gia generation mới; lịch sử còn được nhận diện nguồn đã thu hồi.
  - test_b12_retrain_reindex_prompt_change_requires_fresh_eval_and_approval — **Assert:** Đổi model/data/index/prompt phải có eval và approval mới; không tự promote vì trigger drift.
  - test_b12_backup_restore_respects_owner_retention_and_release — **Assert:** Backup/restore trên môi trường riêng bảo toàn owner/revision/release; replay deletion/revocation trước mở phục vụ, không hồi sinh case đã xóa hoặc nguồn đã rút.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b12.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b12.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Có runbook với owner/escalation/rollback/backup/decommission và một vòng diễn tập lỗi có trace thật; không chỉ viết tài liệu.
- Không tự train/publish từ feedback, không tái dùng test đã mở làm bằng chứng mới; thay model/prompt/KB/tools quay lại đúng block và quality gate.
- Đúng quyền/TTL/xóa dữ liệu ở memory/vector/cache/log đã kiểm, không xóa audit bắt buộc tùy tiện; nguồn revoked không được gửi provider ở lượt mới.
- Kết luận pilot có đối tượng/phạm vi/cỡ mẫu/giới hạn và quyết định tiếp tục/dừng; activation production vẫn cần owner approval riêng.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

## Xác minh và bàn giao
Python: & $pythonExe -B -m eng01.architecture_check phải PASS; pytest không tích hợp theo execution profile phải không có regression. Test tích hợp chạy trên DB riêng khi block dùng persistence; kiểm migration/rollback bằng phiên bản được cấp sau preflight. FE chạy unit/build và browser suite hiện có cộng suite mới, không thay browser thật bằng snapshot tĩnh. B11 xác minh toàn bộ môi trường sạch. Nếu môi trường/phê duyệt thiếu thì ghi NOT_RUN/BLOCKED cùng ảnh hưởng; không báo nghiệm thu phần đó.

Cập nhật backlog và HANDOFF theo bằng chứng. Thực hiện trọn block đã duyệt, tự sửa lỗi, commit nhỏ, báo cáo một lần; không dừng để hỏi duyệt từng test hay từng task.
