# B07 — Provider chậm/quá tải trong hạn 3 giây

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Status:** APPROVED_AND_IMPLEMENTED — chủ dự án duyệt toàn block, migration và DB test riêng. Đã kiểm phần mềm trên commitbbb0c1f; không gọi API. [Báo cáo nghiệm thu](../../../reports/B07_PROVIDER_RESILIENCE.md).

**Goal:** Khi provider chậm, lỗi hoặc hết khả năng phục vụ, trả template phù hợp trong ngân sách thời gian hiện có, giữ quyền truy cập, replay và kết quả CORE; không biến lỗi LLM thành nhận định rủi ro mới.

**Architecture:** Circuit breaker chia sẻ theo profile provider trong một process; tách worker/lease cho I/O provider khỏi worker điều phối/DB. Đọc attempt cũ trước admission, cấp lượt mới sau admission; một deadline xuyên suốt, template dự phòng và trace có nguyên nhân.

**Tech Stack:** Python/stdlib/concurrent.futures, Pydantic và SQLAlchemy/psycopg hiện có, PostgreSQL. Không thêm SDK, Redis, queue service hoặc dependency.

**Spec:** [Số đo và ràng buộc hiện hành](../../../reports/B07_LATENCY_ANALYSIS.md), [protocol đã đo](../../../reports/B07_LATENCY_PROTOCOL.json), cùng thiết kế đề xuất trong tài liệu này. Baseline đối chiếu `89f4457`; validator/prompt/wire format hiện có là bất biến của block.

## 1. Phạm vi và căn cứ

Ca tái hiện mất khoảng38ms ở các bước DB,295ms token-count và2.668ms đợi generate. Kết nối TCP/TLS generate hoàn tất trong khoảng98ms; hơn2.527ms sau kết nối vẫn chưa có header trả về. Lượt sau nhận503 UNAVAILABLE/high demand. Client chưa tách được network/upstream queue/inference; không quy chắc hai timeout lịch sử cho queue của model.

Block này kiểm soát khả năng phục vụ và kết quả khi lỗi; không cam kết Gemini luôn sinh xong trong3s hoặc nhận đủ quality gate sau khi có circuit breaker. Không tối ưu rulebase, ML, KN/B05, embedding hoặc FE.

Google khuyến nghị backoff cho429/503. Với ràng buộc một lượt gốc tối đa một generate và tổng3s của dự án, áp dụng cooldown cho các lượt mới; không retry ngay trong cùng lượt. Circuit breaker dùng CLOSED/OPEN/HALF_OPEN; Retry-After chỉ điều khiển thời điểm được xét lượt mới, không sleep giữ request.

Nguồn: [Gemini troubleshooting](https://aistudio.google.com/docs/troubleshooting#retry-strategy), [Microsoft circuit breaker](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker), [RFC9110 Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html#name-retry-after).

## 2. Các quyết định kỹ thuật cần duyệt

### 2.1 Deadline và tài nguyên

Các ngưỡng dưới đây là **đề xuất kỹ thuật**, chưa phải kết quả calibration hoặc ngưỡng do provider bảo đảm.

| Tham số | Đề xuất |
|---|---|
| Deadline toàn request diễn giải |3.000ms từ cửa vào postcommit, gồm load/quyền/lookup/count/generate/validation/publish; các lớp chỉ nhận thời gian còn lại |
| Dự phòng cuối lượt |200ms cho kiểm cuối, publish hoặc trả fallback; provider không được dùng hết cửa sổ này |
| Token-count |Tối đa min(600ms, thời gian còn lại trừ200ms); không thay bằng ước lượng ký tự/cache alias |
| Trước outbound và trước generate |Nếu không còn ít nhất600ms ngoài200ms dự phòng thì template, không bắt đầu HTTP mới |
| Worker provider |2 cho toàn runtime; slot thuộc cả lượt count→generate, không xếp hàng vô hạn |
| Worker điều phối/DB |2 riêng; không để hai generate treo chiếm hết đường load/replay/finalize |
| Số HTTP mỗi lượt gốc |Tối đa1count và1generate; không retry, không đổi provider hoặc tạo revision để xin lượt khác |

Các thao tác trước publish cũng bị chặn bởi phần deadline đã trừ dự phòng; bước cuối dùng phần thời gian còn lại thực tế, không được cấp thêm3s. Nếu không load/xác thực được hồ sơ kịp thời thì giữ lỗi503/404 phù hợp, không dựng template từ dữ liệu chưa xác thực. Hard real-time ở mức OS/network không được bảo đảm: log số đo thô, mọi ca >3.000ms vẫn bị đánh dấu quá hạn, không làm tròn thành đạt.

Timeout chỉ kết thúc việc caller đợi. Execution lease chỉ trả slot khi future I/O thực sự kết thúc hoặc được cancel trước khi chạy; callback muộn không publish, không tự đóng circuit, không gửi bù. Giữ usage/commit outcome chưa biết là UNKNOWN và giữ reserve; không hứa exactly-once billing hoặc I/O đã bị hủy.

### 2.2 Circuit breaker theo provider/model/profile

- Key là `(provider, model, server_profile_alias)` do composition chọn; không lấy từ văn bản/caller, không chứa key hay dữ kiện vụ việc. Gate được tạo một lần và chia sẻ giữa các service do factory tạo, không reset trên mỗi request.
- Khởi động ở HALF_OPEN: tối đa một lượt người dùng đủ điều kiện được thử; không tự gọi health probe. Chỉ khi có quan sát provider hợp lệ mới chuyển CLOSED.
- CLOSED: hai lỗi transient liên tiếp trong30s → OPEN30s. Các request không chạy provider hoặc replay không làm tăng/reset bộ đếm.
- Mọi429 → OPEN ngay ít nhất30s;503 có Retry-After hợp lệ cũng OPEN ngay. Có Retry-After thì chờ ít nhất max(30s, Retry-After);503 không có chỉ dẫn này vẫn theo threshold2 lỗi. Parser nhận delay-seconds hoặc HTTP-date; số âm/NaN/sai định dạng không được dùng. Hợp lệ nhưng vượt24h → tạm chặn cấu hình, cần operator xử lý, không clamp xuống rồi thử sớm hơn chỉ dẫn.
- Hết cooldown: một lượt foreground đủ điều kiện vào HALF_OPEN; các lượt khác dùng template. Probe lỗi transient → OPEN lại; probe có HTTP/protocol response hợp lệ → CLOSED. Refusal vẫn không tính direct generation success.
-400/401/403, TLS/certificate hoặc response không đúng protocol → CONFIG_BLOCKED, cần chỉnh cấu hình/reset nội bộ; không tự dò key/model khác. Lỗi scope, hết budget, input vượt cap và hết slot không phải lỗi sức khỏe provider.
- Kết quả health ghi tối đa một lần cho lượt đã bắt đầu I/O: token-count thành công chưa được reset lỗi nếu generate sau đó503. Late callback không sửa lại kết quả health đã chốt TIMEOUT. HTTP200 có protocol response hợp lệ nhưng bị từ chối vì scope đổi không được đổ thành provider outage; vẫn không publish.

Gate chỉ ngăn gọi mạng, không đưa ra kết luận cho hồ sơ. V1 dùng một backend process đúng launcher hiện tại. Circuit/slot không phải giới hạn phân tán giữa nhiều worker/replica; chưa nghiệm thu topology đó. Không thêm shared service chỉ để giải quyết phần chưa triển khai.

### 2.3 Replay trước admission, không tiêu budget khi chặn sớm

Luồng giữ nguyên một đầu ra CORE và một response diễn giải bổ sung:

```text
Eligibility/quyền + load snapshot trong cùng deadline
→ lookup attempt đã có (không tạo attempt hoặc reserve phí)
  → có terminal result còn đúng scope: replay
  → có pending/failed/uncertain: giữ kết quả/trạng thái, không gửi lại
  → chưa có: xét gate + lấy execution lease + kiểm budget thời gian
     → bị chặn: template NOT_ATTEMPTED,0HTTP/0reserve mới
     → được phép: reserve attempt/budget → count → quyền/remaining
        → mark SENT bền vững → generate một lần
        → quyền/scope + validator gốc → publish hoặc template
```

Lookup không được cấp dispatch_token. Scope sai phải DENIED/CONFLICT, không giả là MISSING rồi tạo lượt khác. Race sau lookup do reserve hiện có quyết định; loser chỉ replay/template và trả lease, không được gửi. Budget bị tắt không cản đọc kết quả cũ còn hợp lệ.

Nếu bị chặn trước khi có attempt/HTTP, lần yêu cầu sau chỉ có thể thử khi gate đã cho phép, owner/scope còn hợp lệ và lượt đó vẫn chưa từng được reserve/chạy. Đây không phải cấp lại lượt đã gửi. Một khi đã COUNT/SENT/FAILED thì restart, reconnect, đổi prompt/model hoặc cooldown không mở thêm generate cho origin cũ.

Cần một migration mới chỉ thêm hàm SECURITY DEFINER đọc attempt theo owner/scope, không bảng mới và không mở quyền SELECT trực tiếp. Không sửa0014 đã nghiệm thu. Hiện0015 còn trống; xác nhận lại revision ngay trước triển khai để tránh đè phần khác.

### 2.4 Fallback và trạng thái

| Điều kiện | Xử lý |
|---|---|
| Feature/include tắt, KN_HIT đúng điều kiện |Giữ nhánh SKIPPED/KN_CACHE_HIT hiện có,0HTTP |
| OPEN/HALF_OPEN bận, hết slot hoặc thiếu thời gian |Template từ snapshot đã được xác thực; trace lý do; không reserve/gọi mạng mới |
| Count/generate timeout,429,503 hoặc network lỗi |Template, ghi phase và uncertainty; giữ reserve đã tạo; cập nhật gate một lần |
| Sai key/TLS/schema/protocol |Template và CONFIG_BLOCKED; không retry/model fallback |
| Refusal/variant không hợp lệ/scope đổi |Không repair hoặc chèn claim còn thiếu; template/receipt conflict phù hợp |
| Kết quả muộn |Không publish/cập nhật risk hoặc tự đóng circuit; chỉ cleanup tài nguyên và giữ dấu vết chưa chắc chắn |

Không tự bật provider thay thế, streaming, cross-case cache, background generation hoặc tăng quota. Template giữ riêng tình trạng diễn giải và kết quả đánh giá; không nói “an toàn”, “lừa đảo”, “đã xác minh” vì model lỗi. Ví dụ copy khi provider lỗi: “Phần diễn giải bổ sung hiện chưa sẵn sàng. Bạn vẫn có thể xem kết quả và bằng chứng đã có.” Không lộ circuit, token-count hoặc mốc200ms trong giao diện người dùng.

Không đổi processing/risk maturity, điểm/mức, assessment ID, dữ kiện hoặc câu hỏi Agent. Không hỏi người dùng bổ sung dữ kiện chỉ vì provider lỗi. Căn cứ KN vẫn không phải bằng chứng xác minh vụ việc.

## 3. Global Constraints

- Giữ nguyên GroundedGenerationRequest/GroundedExplanationDraft, agent/grounding.py, prompt, claim/variant library và Gemini flat wire. Đối chiếu checksum trước/sau.
- GenerationResponse chỉ được bổ sung metadata vận hành an toàn (loại lỗi và retry_after_s), không nới validator nội dung hoặc đưa raw header/body vào trace.
- Luật/classifier/dense index/LLM mặc định vẫn tắt. Không bật release, ML thật hoặc index, không sửa B05.
- Không gọi API thật trong block phần mềm này, kể cả hai lượt đo còn lại. Không đọc key để test; fake provider + DB riêng. Không download model hoặc cài dependency.
- Không tăng trần10USD/1.000generate/1.000count hoặc reset campaign18 reservations đang có; cap Gemini20/OpenAI8 giữ nguyên. Migration/DB test riêng là hạng mục đề nghị duyệt cùng block.
- Chỉ bổ sung logging/tracing hữu hạn, không PII/secret/exception message tự do. Usage thiếu không ghi0; reconciliation hóa đơn/usage muộn bền vững thuộc vận hành sau, không giả đã hoàn thành ở đây.

## 4. File ownership và interface

Các đường dẫn application/, infrastructure/ và contracts/ dưới đây tính từ src/eng01/; migration mới nằm trong migrations/versions/. Test/report tính từ gốc repository.

| Thành phần | File |
|---|---|
| Policy/gate thuần |Tạo application/provider_resilience.py |
| Provider worker/lease hữu hạn |Tạo application/provider_execution.py; bounded hiện có giữ cho control/DB |
| Điều phối và deadline |Sửa application/llm_explanation.py, core_postcommit_explanation.py; seam fallback/ports hiện có |
| Metadata lỗi/Retry-After |Sửa application/llm_ports.py, contracts/llm_generation.py chỉ metadata, infrastructure/llm_provider.py |
| Lookup không ghi/reserve |Sửa infrastructure/llm_attempt_store.py và postgres.py (readiness); migration mới0015_llm_attempt_lookup.py/.sql |
| Composition |Sửa bootstrap.py/factory seam để gate/pools dùng chung, không state theo request |
| Test/report |Các test B07 cũ cần cập nhật fake port; tạo test_provider_resilience.py, test_provider_execution.py, test_b07_resilience_postgres.py, test_delivery_b07_resilience.py và fixture riêng |

Interface cần thống nhất trước integration:

- `ProviderKey = tuple[str,str,str]`; `ResiliencePolicy(version, finalization_reserve_s=0.2, count_timeout_s=0.6, min_provider_window_s=0.6, failure_threshold=2, failure_window_s=30, cooldown_s=30)` bất biến.
- `ProviderGate(policy, clock=monotonic)`; `acquire(key) -> GatePermit | GateRejection`; `complete(permit, observation, retry_after_s=None)` idempotent. Observation là HEALTHY/TRANSIENT/CONFIG_ERROR/NEUTRAL/NOT_STARTED, dùng clock được inject ở gate. GatePermit gắn epoch; reset/profile rotation tăng epoch, completion thuộc epoch cũ chỉ cleanup và không ghi đè state mới. Manual reset chỉ qua hàm nội bộ/operator, không endpoint người dùng.
- `ProviderExecutionPool.acquire() -> ExecutionLease | None`; `lease.run(call, timeout_s)` có wait hữu hạn; `lease.close()` idempotent, chỉ trả capacity sau khi không còn future vật lý.
- `PostgresGenerationStore.lookup_generation(request,prompt_hash,provider,model) -> GenerationAttempt | None`; không trả dispatch lease. Pending quá hạn được coi uncertain, không phát sinh write trong lookup.
- SQL mới: `eng01_llm_lookup(TEXT credential,TEXT request,JSONB scope,TEXT prompt_hash,TEXT provider,TEXT model) -> JSONB`; MISSING mới ánh xạ None, DENIED/CONFLICT không được ánh xạ MISSING. Grant EXECUTE cho app, không trả dispatch_token hoặc cập nhật row. Pending quá hạn chỉ được diễn giải thành uncertain/failed view, không cấp lại lượt.
- `ProviderCallFailure(code,retry_after_s=None)` trong ports dùng mã hữu hạn: HTTP status, NETWORK_TIMEOUT/NETWORK_UNAVAILABLE/TLS_ERROR/INVALID_RESPONSE/INPUT_LIMIT. Response metadata tương ứng được parse/validate, không truyền message tự do. TRANSPORT_FAILURE cũ/không phân loại không được giả là healthy; fail closed CONFIG_BLOCKED để rà integration.
- Giữ error_code hiện có, chỉ mở thêm tập mã vận hành hữu hạn trên; thêm `GenerationResponse.retry_after_s: float | None`, hữu hạn trong0..86400. Retry-After dài hơn24h chuyển config-blocked trước khi tạo DTO, không ép thành giá trị nhỏ hơn để thử sớm. Sinh lại JSON Schema metadata, không sửa tay.
- Giữ chữ ký nghiệp vụ `explain(..., timeout_s<=3)` và factory `(request_id,credential)`. Composition closure inject cùng gate/pools/profile alias; helper/mock phải thể hiện dependency rõ ràng. Thiếu dependency khi bật LLM phải fail closed, không chạy đường không bảo vệ.

## 5. Các task triển khai — làm trọn, không hỏi từng bước

Mọi task theo RED→GREEN; dùng interpreter đã có tại E:/nckh2026-2027/Investment-scam-analysis/.venv/Scripts/python.exe, PYTHONPATH=src;., log trên E. Khoảng5–6 commit logic, không gộp nguyên khối, không push/merge.

### Task 1 — Policy, phân loại lỗi và gate

**Files:** provider_resilience.py; llm_ports.py; metadata llm_generation.py; llm_provider.py; tests/test_provider_resilience.py, test_b07_provider.py.

**Interfaces:** sản xuất ResiliencePolicy/ProviderGate và metadata lỗi như mục4; không đổi provider payload.

- [x] Viết test threshold/time window,429/503 Retry-After số và HTTP-date, HALF_OPEN chỉ một probe, config block, refusal khác generation success; metadata không có key/header/message.
- [x] Chạy `python -m pytest -q tests/test_provider_resilience.py tests/test_b07_provider.py`; thấy RED vì policy/gate chưa có.
- [x] Implement pure state machine và typed error mapping; dùng monotonic cho cooldown, chuyển HTTP-date thành khoảng chờ một lần.
- [x] Chạy lại GREEN, architecture và export_contracts; JSON Schema metadata phải khớp source. Commit riêng policy/provider metadata. Không giữ secret trong gate key.

### Task 2 — Bulkhead và deadline thực sự dùng chung

**Files:** provider_execution.py; llm_explanation.py; core_postcommit_explanation.py; tests/test_provider_execution.py, test_b07_deadline.py, test_b07_latency.py; helper trong test_b07_service.py và các fixture PG hiện có khi đổi dependency constructor.

**Interfaces:** tiêu thụ policy/gate; tạo ExecutionLease và hai pool provider/control tách biệt.

- [x] RED: hai generate bị giữ bằng Event, request thứ ba không phát HTTP, load/replay vẫn chạy; close/callback race không trả slot hai lần; slot không được nhả chỉ vì caller timeout.
- [x] RED: count cap600ms, cửa sổ generate tối thiểu600ms, giữ200ms cuối; postcommit load đã dùng thời gian thì lớp dưới không reset3s.
- [x] Implement lease/pool và truyền remaining từ cửa vào; giữ toàn bộ scope/validator checks; callback chỉ cleanup, không publish hoặc đổi health đã chốt.
- [x] Cập nhật helper/mock ngay trong commit đổi constructor, không để các PG caller cũ âm thầm thiếu gate/executor. Fake runtime dùng clock/lease hữu hạn, không đọc provider.env.
- [x] GREEN các test trên và hồi quy latency/deadline; commit riêng. Timing trace phải chỉ rõ bước không chạy và bước đợi hết budget.

### Task 3 — Read-only replay lookup và race trên PostgreSQL

**Files:** migration0015 mới; llm_attempt_store.py; infrastructure/postgres.py; tests/test_b07_resilience_postgres.py; fake Ledger trong tests/test_b07_service.py.

**Interfaces:** sản xuất lookup_generation cho task4; reserve/mark_sent/complete cũ giữ quyền quyết định cấp lease.

- [x] RED trên DB riêng: lookup chưa có không tăng attempts/budget; result owner A không đọc cho B; scope/config mismatch không thành MISSING.
- [x] RED: replay success khi circuit OPEN hoặc budget inactive; pending/failed không gửi lại; hai request cùng origin chỉ có một lease gửi.
- [x] Thêm definer function với search_path cố định/quyền EXECUTE tối thiểu; không mở SELECT trực tiếp, không sửa migration cũ.
- [x] Cập nhật readiness cùng migration: profile không bật LLM chấp nhận schema mới mà không hỏng các bản còn hỗ trợ; profile LLM mới chỉ READY khi0015 và function đúng signature có mặt. Test nâng từ0014, thiếu function và downgrade; tránh lặp lỗi health chỉ nhận revision cũ ở B07 trước.
- [x] GREEN toàn test PG B07 và mới, nâng từ0014→0015 trên DB riêng; kiểm downgrade của function mới ở DB riêng; commit migration/adapter/test.

### Task 4 — Nối runtime chung, fallback và audit

**Files:** llm_explanation.py, core_postcommit_explanation.py, bootstrap.py, facades cần thiết; tests/test_b07_bootstrap.py, test_b07_explanation_endpoint.py và PG mới.

**Interfaces:** ghép lookup→gate/pool→reserve→count→send→validate/publish; dùng factory chung từ composition.

- [x] RED: hai service do factory tạo chia sẻ circuit; OPEN trả template0HTTP/0reserve mới nhưng replay vẫn trả đúng kết quả cũ.
- [x] RED: stale/revoked sau send không publish; late success không được cập nhật CORE; scope/input/budget failure không đổ thành provider outage.
- [x] Ghép pipeline và template trạng thái; nội dung người dùng không chứa raw technical reason. Trace nội bộ phân biệt BREAKER_OPEN/PROVIDER_BUSY/COUNT_TIMEOUT/GENERATE_TIMEOUT/INSUFFICIENT_BUDGET/CONFIG_BLOCKED.
- [x] GREEN endpoint/routing/owner/replay/regression; đối chiếu snapshot CORE bất biến; commit integration. Không thêm UI/khả năng activation.

### Task 5 — Khóa đối chứng và kiểm trên commit

**Files:** tests/fixtures/delivery_b07_resilience/*, test_delivery_b07_resilience.py; reports/B07_PROVIDER_RESILIENCE*; planning/HANDOFF.

- [x] Khóa40 ca fault/đối chứng cùng expected result trước khi chạy candidate tích hợp:8 nhóm×5 (deadline, breaker, error taxonomy, resource isolation, replay, publish/scope, endpoint/fallback, budget/audit/defaults). Gold do tác giả lập, không gọi là40 mẫu con người độc lập.
- [x] Chạy và liệt kê từng ca lệch; sửa trên dev riêng, không thay expected/gold chỉ để pass. Không mở chuỗi holdout để tuning provider.
- [x] Export git archive code commit trên E, chạy full non-integration + architecture + contract export; chạy full PG/integration trên DB riêng với môi trường/node_modules/B04 artifacts đã có. Không chạy B05 benchmark opt-in hoặc live provider.
- [x] Tắt biến live trong subprocess kiểm thử; so campaign trước/sau vẫn18generate/18count/reserve0,0594USD. Không đọc hoặc sửa key/config riêng.
- [x] Một review toàn nhánh theo executing-plans; sửa Important/Critical bằng test tái hiện. Cập nhật backlog/HANDOFF và report từng ca còn lệch; commit docs riêng. Không dừng hỏi các task con.

## 6. Cổng nghiệm thu

1. 40/40 fault cases khớp và96/96 logic B07 cũ khớp; assertions về hành vi/HTTP/budget, không chỉ trạng thái test runner.
2. Không tham số timeout/deadline nào được reset hoặc vượt tổng3s; provider cutoff trước phần200ms cuối. Fake-clock kiểm chính xác; wall-clock ghi số thô, mọi valid output >3.000ms không tính timely. Nếu OS/DB làm vượt ngưỡng thì báo ca lệch, không tự nới SLA.
3. Circuit OPEN, hết slot và thiếu budget trước attempt:0count/0generate/0reserve mới. Một origin luôn≤1count/≤1generate; retry/redirect/provider fallback bằng0.
4. Gate thử đúng một foreground request khi HALF_OPEN; hai generate bị giữ không làm tắc control/replay; tổng provider concurrency≤2 kể cả khi caller đã timeout.
5. Replay còn đúng owner/scope không bị circuit hoặc budget inactive làm mất; stale/revoked/foreign target không được trả kết quả cũ. Không sửa điểm/mức/assessment/câu hỏi do lỗi provider.
6. Validator/contracts nội dung/prompt/library/wire hashes không đổi. Invalid/refused response không được đếm LLM_GROUNDED; config/transport lỗi không sinh claim mới.
7. Usage/dispatch/commit chưa rõ giữ UNKNOWN, reserve không reset/refund; late completion không publish hoặc ghi health hai lần. Không khẳng định đã hủy request/hóa đơn chỉ từ timeout.
8. Full required software checks trên commit đạt; mọi SKIP ghi lý do. Production/live quality và300 nhóm human review không tự chuyển đạt. Campaign vẫn18 reservations vì không có API mới trong block.
9. Defaults luật/classifier/dense/LLM vẫn tắt; phạm vi resilience chỉ một backend process, không claim cross-replica. Không dependency mới hoặc đè Anti/B05.

## Review Focus

1. Circuit mở giữa lúc hai owner cùng lookup: replay không mất, không double-send; task3/4 có race test.
2. Caller timeout nhưng DNS/TLS/read chưa kết thúc: capacity không được cấp lại sớm, control vẫn sống; task2 có Event và late-callback test.
3. Token-count200 rồi generate503: chỉ một health failure, không reset circuit bằng preflight; task1/4 có test.
4. Retry-After quá dài/sai timezone/không hợp lệ hoặc operator đổi key: không ngủ trong request, không thử sớm, reset chỉ nội bộ; task1 có parser/reset test.
5. DB hoặc owner/scope lỗi, output validator bác, result về muộn: không gán lỗi vụ việc và không làm đẹp usage/latency; task3/4/5 kiểm ledger/snapshot/trace.

## Phần để sau, đánh dấu rõ

Không làm trong block: pooling/TLS reuse hoặc SDK migration; tối ưu prompt/model; provider switching trong request; response cache chéo hồ sơ; durable reconciliation usage muộn; breaker phân tán; thêm API/provider benchmark thật; cohort60/300 và UI/Admin. Những phần này không cần để nghiệm thu đường fallback phần mềm một process. Nếu một tiêu chí thực sự phụ thuộc chúng, báo giới hạn, không giả đã đạt hoặc kéo dài vòng tuning.

**Phạm vi đề nghị duyệt một lần:** toàn bộ5 task, các ngưỡng mục2, metadata lỗi vận hành, migration function mới và DB test riêng, kiểm40ca + hồi quy trên commit, commit nhỏ và một báo cáo cuối. Giữ thực thi native như các block trước. Chưa cấp quyền gọi API mới hoặc bật bất kỳ default/release nào.

## Ghi nhận thực thi

Đã làm trọn5task, giữ request/draft validator, prompt/library và wire. Thứ tự commit điều chỉnh: khóa40ca trước; task2 pool tách riêng; phần deadline ghép task4 sau lookup để không có đường trung gian reserve trước admission. Mỗi phần có kiểm thử, không thêm dependency. Review một lần phát hiện thiếu kiểm600ms sau DB transition; tái hiện2ca, sửa0454f19. Lỗi HTTP503 thiếu header tái hiện1ca và sửa a432247. Đối chứng40/40, hồi quy96/96;4.720unit và162PG PASS trênbbb0c1f. Chất lượng provider/live chưa đạt; không cấp quyền activation hoặc API.
