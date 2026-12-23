# B06 Agent — nghiệm thu phần mềm nội bộ

**SOFTWARE_VERIFIED / QUALITY_NOT_QUALIFIED / NOT_ACTIVATED.** Source đã kiểm: `bc2692c`; baseline `8585261`; nhánh `feature/b06-agent-runtime`. User duyệt trọn B06.01–04, API nội bộ và DB test riêng. Không push/merge.

## Đã triển khai

- Dữ kiện bất biến theo owner/case/target, nguồn, hiệu lực, trạng thái trả lời và phụ thuộc. ASSERT/CORRECT/RETRACT/UNKNOWN/SKIPPED; sửa/rút vô hiệu hóa phụ thuộc, không xóa dữ kiện khoản khác. Có mapping 38 định nghĩa và 10 tổ hợp; phạm vi là structured context, các slot chuyên biệt chưa trích được được ghi rõ.
- Bộ chọn câu hỏi tất định trên CORE hiện có. Tách thông tin người dùng có thể trả lời với lỗi hệ thống, căn cứ tham chiếu và xác minh độc lập. Không hỏi lại semantic field đã hỏi, không reset quota toàn phiên; xử lý cả lượt cuối, sửa/rút và dữ kiện hết hiệu lực.
- Tool registry chỉ đọc, kiểm scope trước I/O và trước nhận kết quả, receipt gắn revision/snapshot. Whitelist READ_CASE_EVIDENCE / LOOKUP_KN_REFERENCE / VERIFY_CASE_FACT; không cấu hình adapter thì NOT_CONFIGURED. KN qua adapter B05 nguyên trạng, không sửa B05.
- Runtime/factory opt-in; GET/POST `/internal/v1/core/cases/{request_id}/session/facts`. DTO chặn caller tự ghi owner/score/verified. FACTS được chiếu thành source USER_REPORTED có ID do server tạo, qua domain/CORE đánh giá lại; sửa/rút chỉ loại source chiếu tương ứng. Không đổi P1 đã lưu.
- Memory/receipt lưu qua snapshot JSON/CAS hiện có. Envelope DB giữ schema1, AgentState có version riêng và config factory pin. Phiên legacy giữ factory cũ, không nâng cấp khi READ/replay. Có kiểm owner, TTL, concurrent requests, restart và gửi lặp.

## Kiểm chứng trên source đã commit

Export Git archive `bc2692c` trên E; dùng Python và node_modules đã có. Log ở `reports/local/tasks/B06/committed-bc2692c/`. Không cài gói, không sửa DB đang dùng.

| Kiểm | Kết quả |
|---|---|
| Toàn suite không tích hợp | 4.476 PASS, 4 SKIP, 162 deselected; 2 FutureWarning thư viện ML đã có |
| PostgreSQL/pgvector thật | 148 PASS, 14 SKIP, 4.480 deselected |
| Môi trường DB | PostgreSQL 17.12 / pgvector 1.0.0 / migration 0013_core_sessions, DB/container ngẫu nhiên riêng đã dọn |
| B06 PostgreSQL trực tiếp | 5/5 PASS: HTTP/restart/replay/owner, concurrent cùng key, concurrent khác key, expiry, legacy |
| Architecture | PASS |
| Frontend hồi quy | TypeScript PASS; 15/15 client tests; production build PASS |
| Browser hồi quy với BE/DB thật | Ba mode scripted/context/reference đạt trong suite integration; không tuyên bố đã có UI sửa/rút fact B06 mới |
| Review độc lập source | Ba Important được tái hiện bằng test đỏ và sửa; reviewer chạy lại 3/3 regression PASS, xác nhận ba phát hiện đã xử lý |

Bốn skip không DB do processed dataset/M1 bundle vắng ở archive; không train hoặc dùng model thật để che skip. Mười bốn skip integration thuộc các benchmark B05 opt-in cần model/output path riêng; không mở lại benchmark đó trong B06. Các skip không được tính PASS hoặc chất lượng ML/B05.

Lần PG archive đầu thiếu junction node_modules và đường dẫn vector artifact nên 3 browser fail / 16 skip. Sau nối môi trường đã có và cấp đường dẫn artifact B04 cục bộ, chạy lại toàn suite cho kết quả trên. Không sửa production code để xử lý lỗi setup. BGE/Gemini vector roundtrip dùng artifact có sẵn, không gọi API/encode mới, không bật index mặc định.

## Tập khóa, kết quả và từng ca còn lệch

[Chi tiết từng ca](B06_CASE_RESULTS.csv), [tổng hợp và hash](B06_CONFIRMATION_RESULTS.json), gold/lock trong tests/fixtures/delivery_b06.

- V1 khóa 64 ca trước chạy, lần đầu khớp 63/64. B06-routing-06 bị dừng CONFLICT dù còn lượt hỏi; nguyên nhân là field đã supplied bị bỏ khỏi câu hỏi kể cả khi hai lời khai mâu thuẫn. Đã sửa trên dev: mâu thuẫn được hỏi một lần, asked_fields vẫn ngăn hỏi lặp. Sau đó V1 là hồi quy.
- V1 hiện khớp **57/64 với oracle nguyên bản**, **64/64 theo đính chính kỹ thuật riêng**. Không sửa gold gốc hoặc gọi phần đính chính là chủ dự án/label reviewer đã duyệt.
- V2 khóa 64 ca trước chạy, ma trận tám context profile × tám diễn tiến sửa dữ kiện. Lần đầu **64/64**, sau review được kiểm lại như hồi quy trên commit cuối. Không gọi đây là 64 hội thoại tự nhiên độc lập, không suy precision/recall của sản phẩm.
- **Không còn ca runtime lệch so với oracle hiện hành trong các tập đã chạy.** Bảy chênh với oracle V1 gốc vẫn được giữ minh thị:

| Ca V1 | Kỳ vọng gốc | Thực tế cuối | Nguyên nhân |
|---|---|---|---|
| B06-snapshot-01 | outer schema2 | outer schema1 | DB 0013 yêu cầu envelope1; version nằm trong AgentState/config |
| B06-snapshot-02 | outer schema2 | outer schema1 | Như trên; state có một fact |
| B06-snapshot-03 | outer schema2 | outer schema1 | Như trên; correction giữ lịch sử hai fact |
| B06-snapshot-04 | outer schema2 | outer schema1 | Như trên; retraction giữ bản ghi rút |
| B06-snapshot-05 | outer schema2 | outer schema1 | Như trên; UNKNOWN không thành NO |
| B06-snapshot-06 | outer schema2 | outer schema1 | Như trên; SKIPPED không thành NO |
| B06-snapshot-07 | outer schema2 | outer schema1 | Như trên; fact hết hiệu lực không dùng để suy quyết định |

Đây là sửa kỳ vọng kỹ thuật theo constraint có trước và phạm vi không migration, không nới business gate để làm đẹp số đo. [Adjudication](../tests/fixtures/delivery_b06/adjudication.json) ghi rõ người triển khai tự đính chính. Không tạo thêm chuỗi holdout sau review; kết quả logic không thay đánh giá độc lập.

## Review đã xử lý tận gốc

| Phát hiện | Tái hiện | Sửa |
|---|---|---|
| FACTS chưa vào đầu vào CORE | ASSERT/CORRECT substantive text không đổi CaseInput | Thêm source USER_REPORTED và target hint do server quản lý; correction/retraction chỉ loại projection_source_id; lọc projection hết hiệu lực trước domain evaluation |
| Timeout chỉ xét sau khi handler kết thúc | Handler đợi 2s trong khi deadline25ms | Caller wait có timeout, tối đa 4 worker không queue không giới hạn; bỏ kết quả muộn, không giả đã hủy I/O vật lý |
| True và Có/Đúng bị coi mâu thuẫn | Ba khẳng định cùng nghĩa tạo conflict fee | Chuẩn hóa đúng tập literal đồng nghĩa hiện hành trước so sánh, không suy mọi văn bản tự do là bool |

Receipt lưu adapter_calls_started và completion. TIMEOUT khi handler đã chạy giữ completion UNKNOWN; I/O chỉ đọc có thể tiếp tục đến timeout của adapter. Crash/race có thể lặp I/O: không tuyên bố exactly-once vật lý hoặc đếm đầy đủ truy vấn con sau crash.

## Giới hạn và việc tồn

- B06 là Context Agent tất định với bảy field hiện hành; không phải bộ hiểu tự do mọi ngữ pháp/slot của 38 luật. Mapping 48 dòng nêu slot nào cần văn bản gốc, tham chiếu hệ thống, mock history hoặc xác minh độc lập. Không tăng keyword/extractor để giấu thiếu hụt.
- Không có connector xác minh ngân hàng/pháp nhân thật mới. VERIFY_CASE_FACT không cấu hình thì không sinh bằng chứng; T mock và KN tham chiếu không thành VERIFIED. CaseInput sửa qua API cũ vẫn phải giữ đúng scope; caller không được chọn nguồn tin cậy tùy ý.
- LLM/provider/prompt grounding thuộc B07; UI thao tác FACTS mới thuộc B09; API public/capability release thuộc B08. CORE vẫn sở hữu tuyến/điểm/kết luận và giữ MEDIUM khi ML OFF theo policy cũ.
- Chưa có >=200 nhóm hội thoại độc lập đủ quyền và nhãn để chứng nhận AG-01. [Protocol và review rubric](B06_AG01_PROTOCOL.md) đã chuẩn bị; giữ QUALITY_NOT_QUALIFIED, không coi fixture tổng hợp là dữ liệu thật.
- B05 tiếp tục QUALITY_NOT_QUALIFIED. Không sửa source/corpus/nhãn/scorer B05, không chạy lại tập lớn.
- Luật, classifier, dense index và B06 mới mặc định **tắt**. Chỉ factory test opt-in; bootstrap/flags không bị sửa.

## Bàn giao

Block phần mềm tiếp theo theo kế hoạch tổng thể là B07: chốt provider/model, quyền dữ liệu và ngân sách; prompt/version, structured output, grounding theo phát biểu, timeout và fallback. Chưa triển khai B07 trong lượt này.

## Change Ledger

| Tệp / nhóm | Symbol | Lý do |
|---|---|---|
| contracts/agent_runtime.py; contracts/*.schema.json mới | AgentFact/State/Update, CoreFactUpdate, Tool DTO | Nguồn chuẩn schema/giới hạn, không cho nâng trust |
| agent/fact_state.py; context_policy.py | reduce_agent_state; select_context_need | Dữ kiện/phụ thuộc/askability thuần |
| application/agent_runtime.py; agent_tools.py | b06_session/service, RuntimeContextAgent, AgentToolRegistry | Runtime opt-in, source projection, read-only tools và deadline |
| application/core_routing.py; core_snapshot.py; core_session_service.py | Agent state/hooks, FACTS/facts, freeze/restore | Tái dùng quota/CAS/DB và không nâng legacy |
| interfaces/http/core_session.py; export_contracts.py; facades | facts routes / schema export | API nội bộ, giữ contract cũ |
| tests/test_b06*; test_delivery_b06.py; fixtures/delivery_b06 | Dev, lock, regression, PG và đính chính | Minh chứng có nguồn và giới hạn rõ |
| docs/agent; planning; reports/B06*; HANDOFF local | Mapping, trạng thái, protocol và báo cáo | Bàn giao phần mềm/chất lượng/kích hoạt riêng |
