# BE / CORE và hợp đồng sản phẩm Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox ('- [ ]') syntax for tracking.

**Goal:** Hoàn thiện phạm vi BE / CORE và hợp đồng sản phẩm theo các block được chủ dự án duyệt.

**Architecture:** Tái sử dụng modular monolith và public facades. Contracts/ports giữ ranh giới; CORE quyết định, Agent/KN/LLM bổ sung theo quyền, infrastructure thực hiện I/O.

**Tech Stack:** Python, PostgreSQL/pgvector và React/TypeScript hiện có; model/provider/dependency mới phải có gói DP04/DP05 được duyệt trước sử dụng.

**Spec:** [025 product delivery](../../../specs/025-product-delivery/spec.md); [kế hoạch tổng](../../planning/AI_AGENT_DELIVERY_PLAN.md); [interface catalog](../../planning/AI_AGENT_INTERFACE_CATALOG.md).

## Global Constraints
- Kế hoạch tổng thể/B00 đã được đồng ý; B02 được giao riêng và đã kiểm phần mềm nội bộ (reports/B02_IMPLEMENTATION.md). Activation/quality record vẫn riêng, không tự triển khai B08. Giữ production rules và real ML tắt; không tự bật sau khi test pass.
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

<a id="b00"></a>
## B00 — Chốt sản phẩm, kiến trúc, hợp đồng và cổng nghiệm thu

**Owner:** BE + cả bốn khối. **Phụ thuộc:** không. **Mục tiêu:** Khóa use case, ranh giới quyết định, capability và điều kiện phát hành; giải quyết các điểm mâu thuẫn trước khi triển khai.

**Files đề xuất:**
- Modify: docs/CONTRACT_DECISIONS.md
- Modify: docs/adr/README.md
- Modify: src/eng01/bootstrap.py
- Modify: src/eng01/infrastructure/config.py
- Create: src/eng01/contracts/product_release.py
- Create: src/eng01/application/product_release.py
- Create: tests/test_delivery_b00.py

**Interfaces:**
- check_product_release(manifest: ProductReleaseManifest, capabilities: tuple[CapabilityState, ...]) -> ReleaseReadiness

### Task B00.1: Contract release/capability và metric gate không chứa secret; các giá trị chưa duyệt trả BLOCKED, không tự đoán READY.

- [x] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b00_missing_approval_is_blocked — **Assert:** Thiếu approval_record → BLOCKED và activation_allowed=false; không có secret trong manifest.
  - test_b00_disabled_is_not_failed — **Assert:** OFF là trạng thái cấu hình, khác UNAVAILABLE do lỗi; nhánh MEDIUM vẫn đến Agent khi ML OFF.
  - test_b00_incompatible_input_limits_do_not_truncate — **Assert:** Đầu vào vượt contract trả validation error rõ, không cắt văn bản; profile mâu thuẫn bị từ chối.
- [x] Chạy & $pythonExe -B -m pytest tests/test_delivery_b00.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [x] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [x] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b00.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [x] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B00.2: Chốt Decision Register, sơ đồ dữ liệu/quyền/công cụ và baseline branch; ghi owner/đầu vào/đầu ra mỗi block.

- [x] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b00_release_cannot_enable_unapproved_components — **Assert:** Test PASS không tự đổi flag; activation thiếu record vẫn false.
  - test_b00_manifest_pins_every_used_component — **Assert:** Mọi thành phần thực dùng có version/hash và scope; thiếu một thành phần bắt buộc chặn release.
- [x] Chạy & $pythonExe -B -m pytest tests/test_delivery_b00.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [x] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [x] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b00.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [x] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Có quyết định ký nhận cho DP01–DP10 hoặc trạng thái BLOCKED có chủ xử lý; không có quyết định mở bị giấu trong cấu hình.
- Giữ luồng v0.3 bản 2, quyền CORE, P1/P2 và trạng thái tạm/cuối; mọi thay đổi đề xuất phải có ADR riêng.
- Mỗi artifact/release/capability/profile có ID và hash/version, không chứa credential; phân biệt SOFTWARE_ACCEPTED, QUALITY_QUALIFIED, ACTIVATED.
- Đã chốt ngân sách FPR/recall/coverage/latency/cost và đơn vị đo trước evaluation cuối; thiếu ngân sách không được tuyên bố đủ điều kiện phát hành.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.


**B00 bàn giao:** gate/test chạy trên commit; DP01–DP10 là đề xuất chờ duyệt tại [gói B00](../../planning/B00_DECISION_PACKAGE.md). Không đánh dấu đã được owner ký. Ruling: không sửa bootstrap/config vì activation/runtime thuộc B08; không tạo giới hạn cấu hình trùng CaseInput. Ruling: test đảo chiều bound RED→GREEN bổ sung ngoài 5 ca tối thiểu.

<a id="b02"></a>
## B02 — Rulebase v0.3 và CORE runtime đầy đủ theo phạm vi duyệt

**Owner:** BE/CORE + Agent. **Phụ thuộc:** B00. **Mục tiêu:** Đưa evaluator luật/quan hệ/tổ hợp và dữ liệu T giả định vào một đường runtime có version, giữ cổng quyết định đã chốt.

**Files đề xuất:**
- Modify: src/eng01/domain/core_rules.py
- Modify: src/eng01/domain/core_extensions.py
- Modify: src/eng01/domain/transaction_rules.py
- Modify: src/eng01/application/core_scenario_session.py
- Modify: src/eng01/application/core_snapshot.py
- Modify: src/eng01/infrastructure/fin_url_extractor.py
- Create: src/eng01/application/scenario_factory.py
- Create: tests/test_delivery_b02.py

**Interfaces:**
- make_scenario_session(case_id: str, owner_id: str, *, release: ProductReleaseManifest, transaction_json: str | None = None, transaction_links: tuple[tuple[str,str], ...] = ()) -> CoreSession

### Task B02.1: Lập và thực thi registry38 định nghĩa/10 tổ hợp, mỗi mục có contract, predicate/loại trừ/UNKNOWN, evidence và dependencies.

- [x] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b02_all_rule_and_scenario_ids_have_explicit_coverage — **Assert:** Coverage map chứa đủ 38 định nghĩa và C01–C10, có dương/loại trừ/thiếu dữ kiện và capability từng ID.
  - test_payment_requires_same_asserted_recipient_scope — **Assert:** Đổi quote/negation/speaker/target chỉ làm đổi đúng luật và evidence offset trỏ substring gốc.
  - test_t04_locators_only_include_eligible_reference_rows — **Assert:** Giao dịch sau as_of hoặc sai tài khoản/khoản không được dùng làm evidence.
- [x] Chạy & $pythonExe -B -m pytest tests/test_delivery_b02.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [x] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [x] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b02.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [x] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B02.2: Nối ScenarioSession vào profile demo được duyệt, seed T từ bản ghi thô và kiểm score/gates/restart/legacy.

- [x] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b02_runtime_and_offline_scenario_results_match — **Assert:** Cùng snapshot/config/as_of: runtime API/PG và offline cho cùng gate/routing/evidence.
  - test_b02_mock_never_becomes_independent_verification — **Assert:** Tất cả T mock giữ SIMULATED/DEMO_ONLY; không tạo xác minh độc lập hoặc mở gate xác minh.
  - test_b02_high_always_reaches_agent_and_medium_ml_off_route — **Assert:** HIGH luôn qua Agent; MEDIUM+ML OFF đến Agent với RB provisional; lỗi ML bật không bị coi OFF.
- [x] Chạy & $pythonExe -B -m pytest tests/test_delivery_b02.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [x] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [x] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b02.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [x] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Tất cả38 định nghĩa/10 tổ hợp được gắn trạng thái triển khai rõ; mục chưa hỗ trợ trả UNKNOWN/NOT_CONFIGURED, không giả MATCHED.
- Khớp các ca trọng yếu đã khóa về vai/khoản/ngoại lệ/prefix/provenance, không đếm trùng đường chứng minh; sai quyền/sai nguồn/sai thời gian bằng0 trong bộ an toàn.
- T mock tính từ dữ liệu thô, có owner/khoản/as_of và nhãn SIMULATED/DEMO_ONLY; không xây ngân hàng hay xác nhận tiền thật.
- Runtime qua API/PG cho kết quả tái lập theo cùng cấu hình; giữ LOW/MEDIUM/HIGH routing đã duyệt và không tự bật9 detector production.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

**Kết quả thực thi:** source aef8331, 3770 unit PASS/4 SKIP; 131 PG PASS; architecture/15 TS PASS. Ma trận và giới hạn ngữ pháp/Agent có trong báo cáo B02. Các ô trên ghi bước triển khai/verify đã làm, không ký SOFTWARE_ACCEPTED thay owner hoặc QUALITY_QUALIFIED. Tập supplement chỉ kiểm invariant, không phải dữ liệu thực.

<a id="b08"></a>
## B08 — BE tích hợp API, DB, quyền, job và capability

**Owner:** BE. **Phụ thuộc:** B02, B03, B06, B07. **Mục tiêu:** Một composition root theo release, API nhất quán và các dịch vụ dữ liệu/vận hành có auth, không bỏ qua capability thiếu.

**Files đề xuất:**
- Modify: src/eng01/bootstrap.py
- Modify: src/eng01/interfaces/http/app.py
- Modify: src/eng01/interfaces/http/core_session.py
- Modify: src/eng01/application/services.py
- Modify: src/eng01/infrastructure/core_session_store.py
- Modify: src/eng01/infrastructure/retention.py
- Create: src/eng01/interfaces/http/releases.py
- Create: src/eng01/interfaces/http/knowledge_admin.py
- Create: src/eng01/interfaces/http/batch.py
- Create: src/eng01/application/batch.py
- Create: src/eng01/application/capabilities.py
- Create: src/eng01/integrations/mfi/adapter.py
- Create: tests/test_delivery_b08.py

**Interfaces:**
- get_capabilities(release: ProductReleaseManifest) -> tuple[CapabilityState, ...]
- create_batch(owner_id: str, csv_bytes: bytes, idempotency_key: str) -> str

### Task B08.1: Nối artifact/factory/KN/Agent/LLM theo release và cờ, thống nhất analyze/intake/core/legacy; readiness kiểm đúng các capability.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b08_no_auto_enable_and_missing_component_not_fake_zero — **Assert:** Startup/health báo capability thật; các flag vẫn OFF khi thiếu approval; không biến unavailable thành 0.
  - test_b08_same_case_has_stable_contract_and_versions_after_restart — **Assert:** Qua restart giữ receipt/schema/version và revision; request idempotent trả cùng result đúng phạm vi.
  - test_b08_owner_scope_precedes_db_vector_and_tool_access — **Assert:** 403/404 trước truy vấn nội dung owner khác; không rò vector/evidence/token qua cache/log.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b08.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b08.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B08.2: Dịch vụ nguồn/KN/release/admin/batch và adapterMFI; migrations mới được duyệt, rollback/retention/quyền có ca PG thật.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b08_revoke_while_inflight_prevents_new_citation_or_generation — **Assert:** Revoke khi đang truy xuất/generate làm kết quả mới bị loại; lịch sử giữ nhãn thu hồi.
  - test_b08_batch_limits_per_row_errors_idempotency_and_csv_safety — **Assert:** Theo limits DP06 đã ký: quá ngưỡng bị từ chối, lỗi theo dòng; retry không nhân job; CSV formula bị escape.
  - test_b08_mfi_preserves_scores_offsets_and_zero_local_llm — **Assert:** MFI adapter bảo toàn P1/P2/evidence offset/state/version; local provider send_count=0.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b08.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b08.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- API schema sinh từ Python; capability phân biệt OFF/READY/UNAVAILABLE/EXPERIMENT_ONLY và lexical/dense/rerank/model; không hardcode readiness theo ý muốn.
- Qua PG thật: owner/role/TTL/CAS/replay/concurrency, rollback migration và sao lưu/khôi phục trong DB riêng được cho phép; không dùng SQLite thay.
- Batch và MFI có contract/test thật; live bên nhận MFI chỉ nghiệm thu khi bên nhận sẵn sàng, không gọi fixture là tích hợp thật.
- Không lẫn P1/P2/RB/reference/independent evidence, không nối code mlops vào runtime; model/luật vẫn off trừ activation riêng được duyệt.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

## Xác minh và bàn giao
Python: & $pythonExe -B -m eng01.architecture_check phải PASS; pytest không tích hợp theo execution profile phải không có regression. Test tích hợp chạy trên DB riêng khi block dùng persistence; kiểm migration/rollback bằng phiên bản được cấp sau preflight. FE chạy unit/build và browser suite hiện có cộng suite mới, không thay browser thật bằng snapshot tĩnh. B11 xác minh toàn bộ môi trường sạch. Nếu môi trường/phê duyệt thiếu thì ghi NOT_RUN/BLOCKED cùng ảnh hưởng; không báo nghiệm thu phần đó.

Cập nhật backlog và HANDOFF theo bằng chứng. Thực hiện trọn block đã duyệt, tự sửa lỗi, commit nhỏ, báo cáo một lần; không dừng để hỏi duyệt từng test hay từng task.
