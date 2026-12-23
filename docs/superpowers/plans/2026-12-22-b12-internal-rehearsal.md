# B12 — Internal Rehearsal Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking. Thực hiện trọn block, commit nhỏ; báo cáo một lần khi kết thúc, không xin duyệt từng bước.

**Trạng thái:** APPROVED_IN_CHAT — đã được chủ dự án duyệt và triển khai. Ngày22/12/2026. Baseline nhánh CORE `9d25e4c`; B11 đã kiểm source `163bffd`.

**Goal:** Diễn tập một vòng vận hành nội bộ từ quan sát, phát hiện sự cố, tạm dừng, xử lý thu hồi/xóa, phục hồi đến review cải tiến và đóng phiên, có bằng chứng từ API/FE/worker/DB thật trên dữ liệu tổng hợp.

**Architecture:** Giữ modular monolith và PostgreSQL hiện có. Tái sử dụng operations, release governance, feedback, retention và UI A01/A04/A16/A17; bổ sung điều khiển tiếp nhận việc theo epoch cùng nhật ký vận hành tối thiểu. Quyền xử lý hồ sơ và quyết định CORE giữ nguyên; điều khiển vận hành không được sửa điểm hoặc kích hoạt AI.

**Tech Stack:** Python3.13.2, FastAPI/Pydantic/SQLAlchemy/psycopg/Alembic đang pin, PostgreSQL17/pgvector có sẵn, React/TypeScript/Node22.20.0, pytest và browser harness hiện có. Không dependency, image hoặc dịch vụ mới.

**Spec:** [B12 work packet](../../planning/work-packets/B12.md), [kết quả B11](../../../reports/B11_IMPLEMENTATION.md), [quyền và lifecycle](../../DATABASE.md), [ranh giới kiến trúc](../../ARCHITECTURE.md), [constitution](../../../.specify/memory/constitution.md).

## Global Constraints

- Luật, classifier, dense index và LLM tiếp tục tắt; không gọi API ngoài, tải dữ liệu/model/dependency hoặc liên hệ người khác. Không chờ ML.
- Chỉ localhost, cổng rảnh, DB/container riêng có nhãn sở hữu. Không dùng hoặc thay DB người dùng; không ghi `.env` thật, không sửa source/artifact Anti.
- Đề nghị duyệt API nội bộ opt-in, một migration mới dự kiến `0019_internal_pilot` và DB kiểm thử riêng. Kiểm head trước khi cấp số; không sửa lịch sử0018trở xuống, không đổi migration của Anti.
- `internal_pilot_enabled=False` mặc định. Chỉ runner phiên nội bộ truyền cấu hình riêng; client không bật được flag này. Không thêm control vào cấu hình production mặc định.
- Dữ liệu nhập, nguồn KN, phản hồi và tình huống lỗi đều SYNTHETIC_OWN_TEST. Giao diện thật giữ đúng trạng thái thiếu thành phần, không tạo score giả. Double dùng riêng trong test không phục vụ UI như kết quả thật.
- Giữ P1, giới hạn hỏi, quyền owner/reviewer, TTL và tổng hạn LLM3giây. Không tự train/reindex/sửa prompt/publish từ feedback.
- Không mở lại tuning B05; không mở rộng dashboard, tích hợp ML hoặc kiểm screen reader trong block này.
- Kết quả tối đa `INTERNAL_REHEARSAL_VERIFIED`, `production_eligible=false`. Không dùng chữ đã pilot với người dùng thật hoặc chứng nhận chất lượng model.
- Không push, merge, deploy, đăng ký runner, bật GitHub CI hay gửi thông báo ngoài. Commit nhỏ; giữ bằng chứng từng lượt lỗi.

## Review Focus

1. Hai tiến trình cùng nhận lệnh PAUSE và commit kết quả: không có kết quả mới vượt epoch; không hủy lịch sử đã hợp lệ. Test ở B12.01.
2. Retry sau pause/restart hoặc thu hồi quyền: kiểm quyền/TTL trước replay; không trừ thêm lượt, tăng quota hoặc tự resume. Test ở B12.01/B12.02.
3. Backup được tạo trước khi xóa/thu hồi: restore cũ không được phục vụ trước khi áp nhật ký hiện hành; thiếu nhật ký thì no-go. Test ở B12.02.
4. AI tắt, cửa sổ rỗng hoặc dữ liệu không nhãn: không biến thành accuracy100%, drift chất lượng hoặc chi phí đã đo. Test ở B12.01/B12.03.
5. Feedback có nội dung yêu cầu train/publish hoặc sửa sai release: chỉ thành hồ sơ cách ly có scope; không đổi artifact, policy, KN hoặc điểm. Test ở B12.03.

## 1. Phạm vi nghiệm thu và hướng lựa chọn

| Có thể chốt trong B12 này | Giữ lại cho sau |
|---|---|
| Quan sát vận hành, quyền, lỗi và phản hồi thật của phần mềm | Precision/recall/FPR/ECE, drift chất lượng, inference latency thật |
| Điều khiển tạm dừng/tiếp tục nhận việc, idempotency và xử lý kết quả muộn | Kích hoạt classifier, dense index, LLM hoặc luật |
| Xóa/thu hồi ở DB, memory, cache, UI và dữ liệu thử; diễn tập restore | Chứng nhận xóa vật lý mọi bản sao/thiết bị hoặc thảm họa mất toàn bộ hạ tầng |
| Một phiên diễn tập20phút, API/FE/worker/DB thật với dữ liệu tổng hợp | Đánh giá UX bằng người tham gia, pilot công khai, receiver MFI thật |
| Vòng feedback→cách ly→review→đề xuất thay đổi→gate/no-go | Auto-learning, auto-retrain, tự sửa KN/prompt và tự publish |

B11 đã có trace/operations, quyền/TTL, release/feedback, archive và restore. Phần thiếu của B12 là liên kết chúng thành quy trình vận hành có trạng thái bền vững, điều kiện dừng và một phiên diễn tập đầy đủ. Không xây lại nền tảng monitoring hoặc release.

## 2. Thiết kế điều khiển và dữ liệu tối thiểu

### 2.1. Tạm dừng nhận việc

- Trạng thái `RUNNING/PAUSED`, kèm `pilot_id`, `epoch`, `valid_until`, mã lý do và phiên bản. Phiên diễn tập có lease tối đa30phút; hết lease giữ PAUSED, không tự chạy lại sau restart.
- PAUSE chặn intake mới, đánh giá/bổ sung facts làm phát sinh kết quả CORE mới và claim mới của worker. Không chặn đọc có quyền, kiểm sức khỏe, xóa, thu hồi, hủy job hoặc ghi nhận sự cố.
- Retry cùng key của thao tác đã commit vẫn được đọc receipt cũ sau kiểm quyền/TTL; không chạy tính toán lần nữa. Key mới cần admission mới. Feedback/control command có idempotency riêng.
- Mỗi công việc giữ epoch lúc được nhận. Trước commit/publish phải so epoch trong cùng giao dịch với việc ghi kết quả; PAUSE và commit dùng cùng khóa điều phối ngắn trong DB. Không giữ khóa qua thời gian chờ Agent/provider.
- Công việc chưa commit khi epoch đã đổi không được xuất kết quả mới. Không tuyên bố đã dừng được thread hoặc xóa tác động ngoài chỉ vì HTTP bị ngắt; ở đây không có tác động provider thật.
- RESUME cần quyền đang hiệu lực, expected epoch, reason và readiness đạt. Chỉ mở lại admission trong lease; không thay feature flags, release pin, điểm hoặc quota.
- PAUSE chỉ được báo thành công sau DB commit; DB lỗi phải trả UNAVAILABLE, không coi là đã dừng. Restart thành phần của phiên làm phiên cần kiểm lại và RESUME rõ ràng; runbook có bước dừng listener/worker của riêng pilot nếu không thể xác nhận control qua DB.
- Dùng quyền `RELEASE_ADMIN` cho thay đổi vận hành, `OPS_READ` cho quan sát; vẫn giữ owner/reviewer riêng. Không thêm hệ role mới hoặc nút bật model.

### 2.2. Nhật ký và API

Đề xuất hai bảng metadata: `pilot_state` và `pilot_events`. Event append-only chứa mã hành động, actor, pilot/epoch/revision, ID hồ sơ/nguồn/release liên quan, timestamp và kết quả. Không lưu raw text, token, prompt, URL cá nhân hoặc bản sao case trong telemetry. Tái sử dụng feedback/release tables hiện có; không thêm kho ticket hoặc registry khác.

| API nội bộ dự kiến | Hành vi |
|---|---|
| `GET /internal/v1/pilot/status` | Trạng thái, epoch, hạn phiên và capability thực |
| `POST /internal/v1/pilot/control` | PAUSE/RESUME với expected epoch, reason code và Idempotency-Key |
| `GET /internal/v1/pilot/summary` | Cửa sổ đã đóng, filter/cohort/release/snapshot và mẫu số |
| `POST /internal/v1/pilot/incidents` | Tạo sự cố metadata, không gửi notification |
| `POST /internal/v1/pilot/incidents/{id}/transitions` | OPEN→CONTAINED→RESOLVED với revision và bằng chứng; chưa có kiểm lại thì không đóng |

Contract do Python sở hữu, schema/OpenAPI sinh bằng công cụ hiện có. Khi opt-in tắt, API không khả dụng theo quy ước nội bộ hiện hành. UI dùng A01/A04/A16/A17, thêm trạng thái/lý do và hộp xác nhận PAUSE/RESUME theo18HAX; không thêm màn hình A18.

### 2.3. Quan sát và ngưỡng diễn tập đề nghị duyệt

- Cửa sổ5phút đã đóng, dùng timestamp máy chủ và chung filter/snapshot cho tổng, danh sách và export. Có số mẫu, trạng thái thiếu dữ liệu và phiên bản cấu hình.
- Giữ nguyên HTTP5xx thô. Báo riêng unavailable do cấu hình và lỗi bất ngờ theo mapping đã khóa; không đổi tên5xx để làm đẹp tỷ lệ lỗi.
- Cảnh báo khi có ít nhất20request/cửa sổ và unexpected error rate>5%, hoặc P95 API không model>500ms. Cửa sổ ít mẫu ghi LOW_SAMPLE; rỗng trả null. Đây là ngưỡng điều hành nội bộ đề nghị duyệt, không phải SLA sản phẩm.
- Vi phạm owner/case/epoch, dữ liệu xóa xuất hiện lại hoặc đường ra ngoài không được phép: dừng phiên ngay, không chờ đủ mẫu. Cảnh báo tổng hợp không tự resume.
- Không nhãn thì accuracy/FPR/recall/drift chất lượng là NOT_MEASURED; thiếu provider run thì cost/token/grounding thực là NOT_RUN hoặc null. Chỉ phân bố input metadata/quy mô sử dụng được gọi là thay đổi vận hành.

## 3. B12.01 — Theo dõi, sự cố và điều khiển nhận việc

**Files:** tạo `src/eng01/contracts/pilot_operations.py`, `src/eng01/application/pilot_operations.py`, `src/eng01/infrastructure/pilot_operations_store.py`, `src/eng01/interfaces/http/pilot_operations.py`, migration mới và tests tương ứng. Sửa facade/bootstrap/config và điểm admission/commit cần thiết của CORE/intake/batch; UI `frontend/src/AdminWorkbench.tsx` và client hiện có. Không refactor ngoài các điểm này.

**Interfaces:**
- `PilotOperationsService.status(credential)`; `control(credential, key, command: PilotControl)`; `summary(credential, filters: PilotWindow)`; incident create/transition theo contract ở mục2.
- Store thực hiện quyền, CAS và event trong DB; guard lấy admission epoch và kiểm lại nguyên tử khi commit. Không dựa vào cache trong một process để quyết định.
- Pilot summary tách dữ liệu thực/fixture/unavailable; không sửa định nghĩa raw operations metric hiện có.

- [x] Khóa protocol,60ca mới và cohort/expected status trước khi chạy. Chia6nhóm×10: quan sát; pause/epoch; owner/TTL/xóa; revoke/restore; feedback/review; diễn tập/gate. Mỗi ca có bước, expected, evidence và điểm dừng riêng; không tính thành cỡ mẫu chất lượng AI.
- [x] Viết và thấy fail các test `test_b12_unlabelled_drift_not_called_accuracy_drop`, `test_b12_empty_window_keeps_null_denominator`, `test_b12_pause_wins_against_late_commit`, `test_b12_two_processes_share_pause_epoch`, `test_b12_replay_rechecks_authority_while_paused`, `test_b12_control_retry_cannot_reset_quota`.
- [x] Triển khai migration additive, contracts/service/store/API, guard và phần UI tối thiểu. Chứng minh history không đổi và không có đường bật AI khi RESUME.
- [x] Kiểm lại alert threshold bằng các mốc19/20mẫu,5%/hơn5%,500ms/hơn500ms; thời gian từ server, không phụ thuộc đồng hồ trình duyệt.
- [x] Chạy unit, architecture, PostgreSQL hai kết nối/hai app, schema, frontend check/test/build và browser User/Admin cần thiết. Commit riêng control/monitoring và UI khi đã đạt.

**Expected:** PAUSE đã được DB xác nhận thì không commit kết quả mới với epoch cũ; request được phát sau receipt PAUSE bị chặn. Trong môi trường thử, receipt PAUSE≤3giây. Read/delete/revoke đúng quyền còn hoạt động. Không mất P1/lịch sử/quota và không có báo cáo chất lượng giả.

## 4. B12.02 — Xóa, thu hồi và restore không phục hồi quyền cũ

**Files:** tests `tests/test_b12_erasure_postgres.py`, `tests/b12_restore_drill.py`, `tests/test_b12_restore_postgres.py`; CLI `scripts/reconcile_pilot_restore.py`. Sửa tối thiểu `case_access`, retention và store liên quan khi có ca tái hiện. Dùng migration mới ở B12.01, không sửa file migration cũ.

**Interfaces:**
- Delete/revoke thành công ghi event metadata trong cùng giao dịch với thay đổi nghiệp vụ. Không xuất dữ kiện xóa ra log. Không áp cascade xóa mất audit bắt buộc.
- `reconcile_pilot_restore(..., journal, expected_watermark)` chỉ trả READY khi migration/profile/pins, chủ sở hữu, hạn và registry xóa/thu hồi mới nhất đã được đối chiếu. READY không đồng nghĩa tự RESUME.

- [x] Viết và thấy fail ca backup trước delete/revoke, cache đã mở, job đang chạy, câu trả lời muộn và quyền bị rút sau snapshot.
- [x] Lập ma trận các bản sao thực có trong hệ thống: case/source/fact/memory, assessment/core snapshot, kết quả batch, index/vector thuộc case nếu có, cache/FE, telemetry và file thử. Tách global legal KN khỏi dữ liệu của case; không xóa KN dùng chung vì xóa một hồ sơ.
- [x] Kiểm ngăn đọc ngay sau delete/revoke; sau tối đa2lượt sweep có giới hạn thì raw/derived đang hoạt động được purge theo policy. Không kéo dài TTL hoặc xóa metadata audit còn phải giữ.
- [x] Dùng dữ liệu/vector tổng hợp trong DB test để kiểm cascade mà không bật dense index hoặc chạy encoder. Chỗ không có bản sao phải ghi NOT_APPLICABLE kèm bằng chứng, không dựng thêm kho để được tick.
- [x] Xuất registry xóa/thu hồi metadata hiện hành ra vùng quản trị riêng trên E, nằm ngoài dump cũ. Snapshot gắn pilot/epoch/watermark/hash; chụp khi đã pause, kiểm watermark chưa đổi trước cutover. Không lấy registry trong chính backup cũ làm căn cứ mới nhất.
- [x] Thực hiện2vòng restore độc lập sang DB mới: áp registry mới, purge/deny bản bị xóa/thu hồi, kiểm history/owner/TTL/replay rồi mới đánh dấu có thể xem xét resume. Thiếu registry, sai hash/watermark, sai release hoặc không xác nhận được tính hiện hành thì NO_GO.
- [x] Cutover diễn ra trong maintenance barrier: dừng listener/worker phía cũ, chờ giao dịch đang chạy kết thúc có hạn, xác nhận lại watermark và giữ DB đích PAUSED. Chỉ sau đối chiếu mới cho listener đích phục vụ. Không coi hash là bằng chứng độc lập rằng registry đã mới nhất.
- [x] Kiểm lỗi giữa delete và event để bảo đảm cùng rollback hoặc cùng commit. Nếu crash chưa có registry mới đủ căn cứ thì giữ dừng; không cam kết xóa mọi byte trong backup bất biến.
- [x] Commit theo từng nhóm sửa đã có test; giữ dump/test artifacts riêng và cleanup chỉ tài nguyên đã xác nhận thuộc runner.

**Expected:**0lỗi tái truy cập hoặc sống lại dữ liệu/quyền sau restore;2/2vòng đạt và≤30phút/vòng. Chỉ công nhận boundary DB/cache/file thử đã quan sát, không chứng nhận physical erasure hoặc khôi phục khi đồng thời mất cả registry hiện hành.

## 5. B12.03 — Một phiên diễn tập và vòng cải tiến có duyệt

**Files:** `scripts/check_b12.py`, `tests/test_delivery_b12.py`, `tests/test_b12_pilot_browser.py`, `tests/test_b12_feedback_loop.py`, fixture/lock/inventory riêng `tests/fixtures/delivery_b12/`; `docs/operations/AI_AGENT_RUNBOOK.md`; báo cáo B12. Sửa có giới hạn gate checker để chọn policy phiên bản, giữ mặc định B11 và kiểm tương thích cũ.

**Interfaces:** policy B12 riêng cho manifest/required test identities, không ghi đè tập48ca, inventory hoặc log nghiệm thu B11. Dùng lại archive/preflight/statistics/PG/browser helpers. Phiếu cải tiến là metadata của incident có `next_block` và evidence ref; không thêm hệ ticket riêng.

Full regression của source mới chạy với policy/inventory B12 bao gồm test mới. Bằng chứng B11 cũ tiếp tục kiểm bằng checker trong archive B11; không sửa inventory cũ hoặc ẩn test mới để ép profile B11 nhận source khác.

- [x] Giữ bộ60ca đã khóa từ B12.01; bổ sung regression dev riêng khi tìm lỗi, không đổi expected để lấy PASS. Mọi required test có identity duy nhất; required skip, evidence sai SHA/hash, dùng nhầm policy hoặc thiếu giai đoạn diễn tập đều chặn.
- [x] Viết test `test_b12_feedback_quarantine_before_training_or_kn`, `test_b12_retrain_reindex_prompt_change_requires_fresh_eval_and_approval`, `test_b12_resume_does_not_activate_disabled_components`, `test_b12_pilot_cannot_claim_human_or_model_quality` và kiểm receipt/gate không nhận report cũ.
- [x] Chạy một phiên20phút thật trên API/FE/worker/DB riêng, với schedule đã khóa:5phút bình thường,5phút lỗi/containment,10phút phục hồi và kiểm lại. Probe tối đa1request/10giây, thêm thao tác nghiệp vụ cố định; không kéo dài run để thay mẫu xấu bằng mẫu đẹp.
- [x] Luồng chính: nhập case→CORE thiếu thành phần→bổ sung/UNKNOWN→history→feedback→reviewer cách ly; ops nhận incident→PAUSE→thu hồi nguồn/xóa case thử→reconcile/restore→kiểm lại→RESUME có điều kiện→đóng phiên PAUSED. P1 không bị feedback sửa.
- [x] Ghi rõ phần thực sự do automation/browser thực hiện, không giả có người tham gia. Thành phần DB bị ngắt có thể không ghi trace DB; phải ghi TRACE_UNAVAILABLE trong bằng chứng bên runner và đối chiếu sau phục hồi, không bịa trace.
- [x] Diễn tập rollback một candidate metadata đã đổi trong DB riêng và phiên bản schema thử; binding/quality/approval không phù hợp thì giữ no-go. Không hạ version DB hay release thật.
- [x] Chạy lại benchmark API không model1.000request theo protocol B11, cùng concurrency2/warmup20/bootstrap1.000; có pilot guard bật trong profile riêng. P95 và cận trên95%≤500ms, lỗi bất ngờ và cận trên95%≤1%; không trộn request cố tình gây lỗi vào benchmark không lỗi. Giữ mọi quan sát của mỗi run.
- [x] Runbook có vai trò điều hành/reviewer/owner, bảng mã lỗi, pause/resume, quyền/retention, backup/restore, rollback, kết thúc phiên, xoay quyền và điều kiện decommission. Khóa đường thay đổi: data/nhãn→B01; luật→B02; ML/fusion→B03; encoder/index→B04; retrieval→B05; Agent→B06; LLM/prompt→B07; contract/runtime→B08. Đổi artifact phải eval và duyệt lại, không tự chạy các block đó.
- [x] Review độc lập một lần toàn nhánh; sửa lỗi bằng ca tái hiện; chạy toàn bộ trên archive commit cuối; commit nhỏ, đồng bộ backlog/HANDOFF và báo cáo một lần.

## 6. Tiêu chí nghiệm thu đề nghị duyệt cùng block

| Cổng | Đạt khi |
|---|---|
| Chức năng |60/60ca B12 đạt; hồi quy liên quan đạt; không skip ca bắt buộc hoặc đổi nhãn sau chạy |
| Điều khiển |Đúng quyền/CAS/epoch trên2app; pause receipt≤3giây trong thử;0late commit vượt guard; restart không tự resume |
| Dữ liệu |0sai owner/target/revision;0raw trong telemetry;0dữ liệu/quyền bị xóa sống lại; audit giữ đúng policy |
| Restore |2/2vòng,≤30phút/vòng, kiểm registry hiện hành ngoài dump; thiếu căn cứ phải no-go |
| Quan sát |Tổng/list/export cùng snapshot/filter; rỗng=null, thiếu nhãn/AI tắt=NOT_MEASURED/NOT_RUN; giữ raw5xx và missing trace rõ ràng |
| Diễn tập |Đủ20phút/3giai đoạn, trace và sự kiện thật; có feedback→review→incident→pause→xử lý→kiểm lại; kết thúc PAUSED |
| Hiệu năng |1.000request không model; P95+cận trên95%≤500ms; error+cận trên95%≤1%, nêu giả định thống kê; không gọi là SLA thực địa |
| Quyền thay đổi |0auto-train/reindex/publish/activate; resume không bật AI, không reset quota; không thay acceptance policy ML |
| Bàn giao |Code kiểm từ commit; manifest/hashes/test identities/run records đủ; không còn Critical/Important trong scope; ghi mọi ca lệch/nguyên nhân |

Không đạt cổng nào thì báo PARTIAL/NO_GO cùng minh chứng, không mở thêm chức năng để che lỗi. Thành phần AI tắt đúng cấu hình không bị coi là lỗi triển khai của B12, nhưng luôn chặn việc công nhận model hoặc production.

## 7. Đầu ra, quyền cần duyệt và phần cải thiện sau

Đầu ra gồm `reports/B12_IMPLEMENTATION.md`, `B12_GATE_RESULTS.json`, `B12_CASE_RESULTS.csv`, `B12_REHEARSAL.json`, `B12_RESTORE_RESULTS.json`, `B12_RELEASE_REVIEW.md`, runbook, evidence local, migration/API/schema/tests và phần UI nhỏ cần thiết. Cập nhật đúng phạm vi BE-10/BE-06/VAL-07; không đóng quality gates hoặc B12 pilot người dùng thật bằng diễn tập này.

Đề nghị duyệt một lần: B12.01–03; API nội bộ opt-in; một migration additive; DB/container/ports thử riêng;60ca khóa trước chạy; phiên20phút;2restore; các ngưỡng ở mục6; quyền sửa tối thiểu các điểm admission/commit/retention cần chứng minh invariant. Không dependency mới, API ngoài hoặc ML thật.

Sau block này mới xem xét người dùng thật, dữ liệu thật có quyền, tích hợp artifact ML, model/drift/grounding/cost thật, dashboard nâng cao, remote CI, MFI receiver và production activation. Các phần đó không được âm thầm cộng vào block đã duyệt.

## Kết quả thực hiện

INTERNAL_REHEARSAL_VERIFIED trên `74e2bf4128d18b36b303d1561b4a5b8b5a4bc229` ngày 23/12/2026. [Báo cáo](../../../reports/B12_IMPLEMENTATION.md) ghi cổng, ca còn lệch và giới hạn. Các tên test trong checklist được đối chiếu bằng hành vi và danh tính thực tại `tests/fixtures/delivery_b12/required_tests.json`. Luật, classifier, dense index và LLM giữ tắt.
