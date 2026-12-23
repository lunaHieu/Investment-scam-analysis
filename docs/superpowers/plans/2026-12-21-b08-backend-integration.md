# B08 — Backend integration implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Thực hiện native trọn block; một review toàn nhánh ở cuối, không giao implementation sang nhiều agent.

**Status:** APPROVED · B08_SOFTWARE_VERIFIED. [Bằng chứng và các điều chỉnh](../../../reports/B08_IMPLEMENTATION.md). MFI_LIVE_NOT_RUN.

**Goal:** Hoàn thiện B08.01–06 thành một backend có hợp đồng rõ, composition theo release, capability thực, quản trị có quyền, batch bền vững, retention/trace và adapter MFI có kiểm chứng.

**Architecture:** Giữ modular monolith; bootstrap nối concrete adapters vào application ports. Một runtime registry theo release cung cấp capability, không đổi thuật toán CORE hoặc hợp nhất điểm RB thành xác suất P1. PostgreSQL lưu registry, quyền quản trị, batch và trace; worker batch riêng nhưng dùng cùng application use cases. Không thêm nền tảng queue hoặc framework Agent.

**Tech Stack:** Python/FastAPI/Pydantic, SQLAlchemy/psycopg/Alembic, PostgreSQL17/pgvector và stdlib đã có. Không cài/nâng dependency, không dùng provider hay encoder online.

**Spec:** [B08 gốc](2026-12-17-backend-core-delivery.md#b08), [sáu work packet](../../planning/work-packets/B08.md), [gói quyết định B00](../../planning/B00_DECISION_PACKAGE.md), [ADD-02 MFI](../../baseline/02_HOP_DONG_TICH_HOP.md), [B07 resilience đã kiểm](../../../reports/B07_PROVIDER_RESILIENCE.md), constitution và architecture guard hiện hành.

## Global Constraints

- Baseline đọc: `783245f`, source phần mềm B07 đã kiểm `bbb0c1f`. Trước triển khai kiểm HEAD/worktree/migration head; bảo toàn phần Anti. Đề xuất branch `feature/b08-backend-integration` từ baseline hợp lệ, không thêm worktree nếu không cần.
- Luật, classifier, dense index và LLM mặc định tắt; admin/batch mới dùng backend_admin_enabled=false và batch_enabled=false, chỉ opt-in trong test. Test opt-in chỉ ở app/DB riêng. Không cấp activation hoặc biến PROPOSED trong DP01–DP10 thành APPROVED từ việc duyệt phần mềm.
- Không gọi API/provider/encoder/bank/social/MFI bên ngoài; không đọc key/env bí mật. Test HTTP dùng TestClient/server cục bộ; dữ liệu giả định được đánh dấu. Không train/download model, không sửa B05 scorer/retrieval hoặc B07 validator/deadline.
- CORE giữ quyền quyết định; HIGH qua Agent, MEDIUM+ML OFF vẫn đến Agent; ML bật mà lỗi không bị coi OFF. Reference KN không là xác minh độc lập; P1/P2 cũ tách riêng RB score/risk của CORE.
- Giữ wire v1/consumer hiện có. Bổ sung endpoint/DTO mới thay vì nhét metadata tùy ý vào EngineResponse/AnalysisChannel đóng. Python là nguồn schema; export JSON/OpenAPI, không sửa tay.
- Migration mới và DB kiểm thử riêng cần nằm trong lần duyệt này. Dự kiến hai revision sau0015; kiểm lại slot trước khi đặt tên, không sửa migration cũ hoặc migrate DB người dùng. Kiểm upgrade/downgrade/restore và readiness cùng revision mới.
- Đây là nghiệm thu phần mềm B08. Quyền production, chất lượng B03/B04/B05/B06/B07 và MFI receiver thật vẫn có cổng riêng. Không dùng số test thay accuracy/SLA hoặc coi mock là nguồn thật.

## 1. Hiện trạng và đầu ra cần hoàn thiện

| Mục | Minh chứng hiện tại | Đầu ra B08 |
|---|---|---|
| Hợp đồng/composition | bootstrap có nhiều factory; ProductReleaseManifest/check_product_release đã có nhưng chưa là registry runtime thống nhất | Mapping API theo profile, registry do server quản lý, dependency/version pin được kiểm |
| Readiness | HealthService.execute đang cố định model/rules/knowledge=false, kể cả có các đường KN/CORE khác | Capability OFF/READY/UNAVAILABLE/EXPERIMENT_ONLY theo cấu hình và adapter thực |
| Quyền/hồ sơ | OWNER/OPS_ADMIN, token, history/assessment/CORE đã có | Tái sử dụng và kiểm xuyên các API; không tạo auth/hồ sơ thứ hai |
| Quản trị KN/release | Có knowledge releases/publish/rollback SQL và vector staging; chưa có HTTP/use case quản trị đầy đủ | Quarantine/review/publish/revoke/rollback theo actor, digest và revision thật |
| Batch | Chưa có service/router/job bền vững | CSV có giới hạn, kết quả theo dòng, retry/restart/cancel không tạo việc trùng |
| Retention/MFI | Có sweep và to_utf16_span; chưa có full adapter | Chính sách hết hạn xuyên dữ liệu mới, trace an toàn, adapter theo ADD-02 |

## 2. Quyết định đề nghị duyệt cùng block

### 2.1 Capability và composition

- `CapabilityService(registry).get_capabilities(release: ProductReleaseManifest) -> tuple[CapabilityState, ...]`; registry được inject tại bootstrap, không lấy readiness/approval do browser khai.
- OFF: tắt cấu hình, không gọi component. UNAVAILABLE: đã yêu cầu chạy nhưng thiếu/hỏng dependency. EXPERIMENT_ONLY: chỉ hợp lệ trong profile thử nghiệm rõ ràng. READY: sẵn sàng cho đúng profile/permission/version hiện tại; không đồng nghĩa chất lượng production đạt.
- Tách rule evaluator khỏi detector và tách lexical/dense/reranker/classifier/calibrator/Agent/LLM/verifier. Component disabled không được hiện số0 hoặc được gọi qua fallback ngầm.
- Public capabilities chỉ chứa trạng thái/ID/version/reason hữu hạn; health cũ giữ trường tương thích và lấy giá trị từ registry. Probe DB/metadata cục bộ có deadline500ms; không probe provider hay chạy inference khi health/startup.
- Factory chọn release nội bộ đã ghim digest. Mỗi snapshot/assessment giữ release và config thực dùng; restart không thay ngầm cấu hình hồ sơ cũ. Manifest thiếu/khác artifact hash chặn profile tương ứng.

### 2.2 Quản trị và release

- Dùng principal hiện có; OPS_ADMIN không tự có mọi quyền. Grant thao tác do DB/operator cấp, không nhận role/actor/approval status từ request body. Các scope tối thiểu: KN_PREPARE, KN_REVIEW, RELEASE_ADMIN, OPS_READ.
- Người chuẩn bị và người duyệt phải là hai principal khác nhau. Request mutation có expected_revision, expected_digest, reason; DB kiểm actor/scope và CAS trong transaction. Audit không chứa raw case/key.
- KN đi qua DRAFT → PENDING_REVIEW → APPROVED → PUBLISHED; có REJECTED/REVOKED và rollback tới bản từng duyệt còn đủ quyền/hiệu lực. Tái sử dụng bảng/hàm hiện có; thêm trạng thái/function bằng migration mới khi cần, không tạo registry KN song song.
- Publish product manifest/approval record không bật runtime component. Block không cung cấp endpoint để client tự kích hoạt luật/model/LLM. Profile SOFTWARE_INTERNAL/EXPERIMENT_ONLY và quality chưa đủ phải được giữ rõ.
- Thu hồi source/release trong lúc truy xuất/publish phải ngăn kết quả mới dùng căn cứ đó; lịch sử ghi trạng thái thu hồi. Không re-embed qua mạng; index bị ảnh hưởng thành unavailable/stale cho tới build hợp lệ ở block được duyệt khác.

### 2.3 Batch — giới hạn đề xuất cho SOFTWARE_INTERNAL

- Tối đa **100 dòng dữ liệu và1.000.000 bytes**; CSV UTF-8 có/không BOM; đúng header `row_id,text,url`, row_id duy nhất. Text/URL dùng giới hạn contract hiện có, không truncate. File/header/encoding sai bị từ chối cả lô; lỗi nội dung ghi riêng từng dòng.
- Mỗi owner tối đa2 job chưa terminal; toàn worker deployment thử nghiệm tối đa10 job chưa terminal. Vượt trả429 trước lưu payload. Một worker process, xử lý tuần tự từng dòng; chưa nhận nhiều worker/replica là đã nghiệm thu.
- DB queue, claim bằng transaction/lease và SKIP LOCKED. Poll1s, lease30s; row có khóa ổn định `(owner,job_id,row_id)`, không giữ transaction xuyên I/O. Mất worker chỉ phục hồi việc chưa commit, dùng idempotency gốc; không tạo assessment/origin mới để chạy lại.
- Job: QUEUED/RUNNING/SUCCEEDED/PARTIAL/FAILED/CANCELLED/EXPIRED. Cancel ngăn dòng mới; dòng đang commit được ghi nhận một lần. Cùng owner/key/body trả cùng job; cùng key khác body409. Trạng thái tổng hợp tính từ trạng thái dòng đã commit.
- Batch tái sử dụng intake/assessment và CORE use case theo release server; trả rõ khi thành phần OFF/thiếu, không tạo risk giả cho đủ kết quả. `include_explanation=false` cố định; không gọi LLM dù một runtime test có LLM khả dụng.
- Không lưu file CSV xuất; stream từ các dòng còn quyền/còn hạn, escape ô công thức kể cả sau whitespace/control. Kết quả vượt TTL không được tải lại từ export/cache.

### 2.4 Retention và vận hành tối thiểu

- Raw input, batch payload, snippets và export chứa raw giữ tối đa **10 phút** như policy nguồn hiện có; không sao chép raw sang bảng job/log để kéo dài TTL. Job chưa xử lý khi raw hết hạn chuyển EXPIRED.
- Đề xuất áp dụng nội bộ các thời hạn B00: operational trace đã lược dữ liệu7 ngày; job/case metadata không raw30 ngày; release/approval audit đã lược90 ngày. Duyệt block này chỉ duyệt các thời hạn đó trong profile SOFTWARE_INTERNAL; không tự ký policy production.
- Hết hạn/xóa chặn đọc ngay; sweep theo chu kỳ5s cho dữ liệu mới. Kế thừa TTL riêng của bảng cũ nếu chặt hơn; không tự kéo dài lịch sử đang có. Nhận diện và vô hiệu cache/vector gắn case nếu tồn tại, không giả có case-vector store khi chưa triển khai.
- Trace ID thống nhất từ ingress, cả lỗi validation; ghi phase/duration thực, release/snapshot/revision và mã dừng hữu hạn. Không ghi body, text, token, credential hoặc exception tự do. List/summary/export dùng cùng filter/query; mẫu rỗng trả null cho tỷ lệ không có mẫu số.
- Diễn tập pg_dump/restore trên DB riêng, áp expiry/tombstone trước mở đọc; không restore approval thành flag bật. Không triển khai kho backup production hoặc lịch retention backup mới ở B08.

## 3. Interface và file ownership

| Nhóm | Files chính, tính từ gốc repo | Interface cần kiểm |
|---|---|---|
| Capability/runtime | sửa bootstrap.py, application/services.py, infrastructure/postgres.py; tạo src/eng01/application/capabilities.py, runtime_registry.py, contracts/capabilities.py | CapabilityService.get_capabilities(release); RuntimeRegistry.resolve(profile: str,release_id: str)->RuntimeBinding |
| Release/KN admin | tạo contracts/release_admin.py, application/release_admin.py, release_admin_ports.py, infrastructure/release_admin_store.py, interfaces/http/releases.py, knowledge_admin.py | ReleaseAdminService.execute(action,credential,subject_id,payload); actor/scope do store xác định |
| Batch | tạo contracts/batch.py, application/batch.py, batch_ports.py, infrastructure/batch_store.py, batch_worker.py, interfaces/http/batch.py | BatchService.create(credential,csv_bytes,idempotency_key)->BatchReceipt; get/cancel/export; BatchWorker.tick()->bool |
| Retention/trace | sửa infrastructure/retention.py, interfaces/http/app.py; tạo application/operations.py, infrastructure/operation_store.py, interfaces/http/operations.py | owner/ops scoped query; trace spans và purge metadata, không raw logging |
| MFI | tạo integrations/mfi/adapter.py, contracts/mfi.py; sửa integrations/mfi/__init__.py | to_analysis_channel(result:EngineResponse,*,context:MfiMappingContext)->AnalysisChannel |
| DB/schema | hai migration mới dự kiến0016_release_admin/0017_batch_operations; facades, export_contracts.py, contracts/*.json | registry/grants/lifecycle; batch/row/trace; minimal grants; readiness nhận revision thực |

RuntimeBinding là record nội bộ bất biến chứa manifest đã xác thực, capability snapshot và các adapter/factory được registry chọn cho profile; không phải DTO do client gửi. Các file bootstrap.py/services.py ở hàng đầu nằm dưới `src/eng01/`; mọi implementation source trong bảng theo cấu trúc đó. Kiểm symbol trước khi tạo file để tránh module trùng. Không sửa code phía MFI/Anti, không thêm frontend Admin ở block này.

Endpoint mới dự kiến: `GET /api/v1/scam/capabilities`; admin release/KN trong `/internal/v1/admin/` với registry/reviews/publication/revocation/rollback; batch `POST/GET /api/v1/scam/batches`, `GET /{id}`, `POST /{id}/cancellation`, `GET /{id}/results.csv`; ops trace/list/summary/export trong `/internal/v1/ops/`. Tất cả mutation có auth, scope và conflict semantics đã nêu. Không đăng ký wire MFI cùng method/path với ENG01.

## 4. Task triển khai và kiểm thử

### B08.01 — Contract/capability/release mapping

- [x] Lập ma trận analyze/intake/assessment/CORE/legacy: request/response/profile, version, owner, error, missing component, provenance. Giữ đường cũ tương thích; chỉ các API mới dùng envelope/version mới nếu cần.
- [x] Khóa fixture **72 ca phần mềm =6 nhóm×12 ca** cùng expected/evidence/config/hash trước chạy candidate. Đây là nhãn tác giả cho logic; không gọi là gold human/model quality. Thêm assertions/parametrized boundary ngoài72 khi cần tái hiện lỗi.
- [x] RED `tests/test_b08_capabilities.py`: OFF không instantiate provider; configured missing→UNAVAILABLE; experimental≠productionREADY; lexical khác dense; gate thiếu approval chặn; manifest/hash mismatch; health không có network; response cũ không thêm trường lạ.
- [x] Implement registry/capability tại bootstrap và schema. GREEN pytest file trên, architecture, export27 baseline+các DTO mới; kiểm consumer compatibility. Commit contract/capability riêng.

### B08.02 — Runtime theo release và quyền xuyên API

- [x] RED `tests/test_b08_runtime.py`, `tests/test_b08_runtime_postgres.py`: foreign owner, token TTL/revoked, stale revision, cùng case_id khác owner, restart/replay, concurrent write, missing dependency, HIGH/MEDIUM+ML OFF, reference≠verified.
- [x] Ghép factory qua registry; giữ request/snapshot/release binding. Quyền được kiểm trước truy cập nội dung/vector/tool; không sửa P1 bằng dữ kiện mới, không đổi assessment khi chỉ xem/giải thích.
- [x] GREEN HTTP+PG trên DB riêng và hồi quy B02/B06/B07. Kiểm0 LLM send; classifier/dense/rules mặc địnhOFF. Commit runtime riêng.

### B08.03 — Governance nguồn/KN/release

- [x] RED `tests/test_b08_release_admin_postgres.py`: role giả/client actor bị bác; tự duyệt bị bác; payload đổi sau review; CAS conflict; source quyền hết hạn; revoke cạnh publish/retrieval; rollback không hồi sinh source revoked; public release không bật runtime.
- [x] Migration registry/grants mới, adapter/use case/router admin. Dùng scope/actor từ principal server và DB transaction, tái sử dụng knowledge functions hiện có với wrapper phân quyền; không chấp nhận reviewer string của client là bằng chứng duyệt.
- [x] GREEN lifecycle thật qua HTTP/PG; upgrade từ0015, downgrade riêng rồi nâng lại; readiness lỗi khi function/table bắt buộc thiếu. Commit migration/adapter và admin use case thành các khối dễ review.

### B08.04 — Batch/job bền vững

- [x] RED `tests/test_b08_batch.py`, `tests/test_b08_batch_postgres.py`:100/101dòng,1MB/+1byte,UTF8/BOM/header/trùngrow_id, dòng lỗi, công thức CSV, idempotency cùng/khác body, quota, cancel, crash/restart, TTL, foreign export,0LLM.
- [x] Implement CSV parser hữu hạn, job/row store+worker, stable row idempotency và các endpoint. DB claim/row commit có lease/CAS; lỗi riêng dòng không rollback kết quả dòng khác. Quota đếm trong transaction, không chỉ tại router.
- [x] GREEN worker restart/commit race bằng process hoặc barrier kiểm soát trên PG thật; so digest kết quả dòng với single-request cùng cấu hình. Không gọi scorer thật hoặc chuyển missing component thành score0. Commit batch theo contract/store/worker/API khi từng phần kiểm được.

### B08.05 — Retention/trace/ops và restore

- [x] RED `tests/test_b08_operations.py`, `tests/test_b08_retention_postgres.py`: raw hết hạn trong khi batch chạy, xóa cạnh export/read, token hết hạn, trace lỗi input không lộ text, cùng filters→cùng counts, mẫu rỗng, restore bản chứa dữ liệu đã hết hạn không đọc lại được.
- [x] Nối trace theo phase; mở ops query có quyền; sweep dữ liệu B08 mới theo TTL. Chỉ lưu metadata hữu hạn, export được tạo lại theo quyền hiện hành. Kiểm audit không lộ token/payload trong lỗi DB và concurrency.
- [x] GREEN purge/cancel/export/cache, nâng/hạ toàn migration B08 và restore DB riêng; lưu log thô đã lược bí mật. Đo1000request không model, concurrency2,100batch đo, warmup20request riêng. Đề xuất OPS-01 p95 và cận trên95% bootstrap theo batch≤500ms (1.000resample,seed20261221); khóa trước route/input mix, tách mẫu đúng hợp đồng/lỗi/từ chối, không chỉ đo health hoặc bỏ request chậm; ghi máy/config/cohort/seed, không tính hàng đợi batch/LLM vào chỉ số này. Không đạt thì báo cổng hiệu năng chưa đạt, không nới ngưỡng.
- [x] Commit retention/trace riêng; vận hành dashboard frontend và hạ tầng backup production thuộc B10/B12.

### B08.06 — Adapter MFI và nghiệm thu toàn block

- [x] RED `tests/test_b08_mfi.py`: đúng schema receiver được ghim; P1/P2 và calibrated_probability không đổi; ABSTAINED→score/score_type/priority/threshold=null,evidence/attributions=[]; emoji/dấu tổ hợp/UTF16/source-map; out-of-range offsets; foreign scope; missing probability;0LLM.
- [x] Implement pure mapper theo ADD-02 và wrapper client luôn include_explanation=false. Parse/validate schema receiver từ snapshot nhúng hiện có và lưu digest fixture; không tự đổi receiver schema cho hợp output. Không ép CORE RB score thành xác suất để xuất MFI. Nhánh chưa có calibrated result trả unavailable/error theo hợp đồng.
- [x] GREEN 72 ca và module regressions; chạy full non-integration, full PostgreSQL, architecture, contract export, FE typecheck/test/build/browser hiện có **trên git archive source commit**. Tắt biến live trong subprocess; kiểm campaign B07 giữ18/18/59400microUSD.
- [x] Một review fresh-context toàn nhánh; sửa Critical/Important bằng ca tái hiện, kiểm lại trên commit. Lưu reports/B08_IMPLEMENTATION.md, B08_VERIFICATION.json, B08_CASE_RESULTS.csv, API mapping, HANDOFF và backlog. Commit nhỏ, một báo cáo cuối, không push/merge tự động.

## Review Focus

1. Cấu hìnhOFF nhưng đường phụ vẫn gọi component hoặc health báoREADY: B08.01/02 kiểm outbound counters và spy adapters, không chỉ assert JSON.
2. Publish/revoke/role đổi giữa lúc đọc và commit: B08.03 kiểm transaction race trên PG, không chỉ mock grant.
3. Worker chết sau assessment commit trước đánh dấu row xong: B08.04 kiểm restart với origin/idempotency cũ, không nhân hồ sơ hoặc gọi LLM.
4. Raw đã hết hạn nhưng metadata/export/restore cho đọc lại: B08.05 kiểm quyền tại lúc trả dữ liệu và purge/restore, không chỉ thời điểm tạo job.
5. P1/score/profile không tương thích MFI: B08.06 từ chối projection không hợp lệ, không tự scale RB score hoặc lấp field thiếu.

## 5. Tiêu chí nghiệm thu toàn block

1. Bao phủ đủ B08.01–06 bằng source, schema, API/DB test và báo cáo;72/72 ca khóa khớp. Từng ca lệch có actual/expected/nguyên nhân; không đổi gold để nhận PASS.
2. **0 vi phạm** owner/role/target/revision/TTL/authority trong bộ bắt buộc. Race/cancel/restart không nhân assessment/job/generate; không leak raw/credential. Mọi lỗi thành phần giữ phân biệt OFF/UNAVAILABLE, không fake0/READY.
3. Governance quarantine→review→publish→revoke→rollback hoạt động trên PG thật; actor/digest/CAS kiểm tại DB, không tự duyệt/activation. KN reference/mock không thành xác minh độc lập.
4. Batch tuân100rows/1MB, lỗi từng dòng/idempotency/quota/CSV safety/TTL có ca biên.0 provider calls và0 LLM generate kể cả opt-in fixture có provider sẵn.
5. Retention, same-filter stats, trace thực và restore drill có minh chứng; không cấp chất lượng vận hành bằng sốtest. OPS-01 đề xuất chỉ đạt khi đủ phép đo/cận trên theo protocol đã khóa.
6. Schema adapter MFI và preservation tests đạt ở phía ENG01. **MFI_LIVE_NOT_RUN** vì chưa gọi receiver; INT-03 và phần CAS-08 cần bên nhận thật không được đánh dấu hoàn tất.
7. Full required checks trên code commit đạt, skip ghi rõ; skip trọng yếu của B08 làm mục tương ứng PARTIAL. B05 opt-in/model-data/live tests ngoài block không giả thànhPASS. B07 40+96regression,3s/validator và campaign không đổi.
8. Working tree có thể bàn giao sạch, commit theo từng phần; backlog ghi **B08_SOFTWARE_VERIFIED** đúng phạm vi khi đạt, tách chất lượng/production/MFI live. Không tự đóng AGK-05 hoặc những cổng chất lượng còn mở.

## 6. Phần để sau đã xác định

Frontend User/Admin hoàn thiện thuộc B09/B10; quality benchmark/rule activation/ML thật/dense/LLM live theo cổng riêng; distributed queue/multiworker/provider failover chưa có nhu cầu đã nghiệm thu; MFI receiver live thuộc INT-03; production backup/monitoring/retention drills toàn hệ thống thuộc B11/B12. B08 vẫn phải làm đủ contract/backend/test của sáu task, không thay phần còn thiếu bằng tài liệu hay mock rồi đóng toàn bộ.

**Phạm vi xin duyệt một lần:** toàn B08.01–06 theo hướng trên; internal APIs, hai migration mới dự kiến và ephemeral DB/backup-restore được phép dọn; giới hạn batch, quyền quản trị và retention nội bộ nêu ở mục2;72ca khóa+benchmark phần mềm+review/kiểm trên commit; triển khai native, commit nhỏ, báo cáo cuối một lần. Không bao gồm gọi API ngoài, bật mặc định hoặc production activation.
