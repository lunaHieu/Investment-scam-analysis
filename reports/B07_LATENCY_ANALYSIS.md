# B07 — Đo latency từng bước, giữ hạn 3 giây

**Đã xác định điểm nghẽn của ca timeout tái hiện ở đường generate đang chờ phản hồi upstream sau khi kết nối hoàn tất.** DB không chiếm phần lớn thời gian; validator và success publisher chưa được chạy trong ca này. Lượt kế tiếp nhận HTTP503 UNAVAILABLE, provider báo model đang có nhu cầu cao. Không suy từ503 rằng mọi timeout trước đây đều do model quá tải.

Source kiểm và chạy đo: `2bc797c`, baseline `0a41d7f`, nhánh `feature/b07-grounded-llm`. Chủ dự án duyệt tối đa4 lượt đo thật bổ sung trong ngân sách cũ. Dùng2/4 lượt rồi dừng vì hai kết quả lỗi liên tiếp theo protocol; không gọi lại mù. Giữ nguyên deadline3s, validator, payload/schema/model yêu cầu, token-count và các mặc định tắt.

## Số đo thực tế

[Từng ca CSV](B07_LATENCY_CASES.csv), [toàn bộ phase trace và kết quả](B07_LATENCY_RESULTS.json), [protocol khóa trước đo](B07_LATENCY_PROTOCOL.json).

| Bước / ms | LAT-01: timeout tái hiện | LAT-02: HTTP503 |
|---|---:|---:|
| DB-related wait cộng dồn |37,502 |32,843 |
| Token-count toàn bước |295,303 |232,251 |
| Ngân sách còn lại khi bắt đầu generate |2.666,924 |2.741,391 |
| Generate toàn bước |2.668,220 |802,653 |
| Trong generate: DNS/TCP/proxy connect |49,218 |31,475 |
| Trong generate: TLS tăng thêm |49,018 |48,342 |
| Sau kết nối đến lúc nhận header/lỗi hoặc hết hạn |ít nhất2.527,108 |680,241 |
| Validate/render và publish thành công |Chưa đến bước này |Chưa đến bước này |
| Tổng caller |3.001,369 |1.068,031 |
| Kết quả |Template, TIMEOUT |Template, HTTP503 UNAVAILABLE |

Các hàng HTTP nằm **bên trong generate**, không cộng chúng lần nữa vào tổng. TCP/proxy nằm trong connect+TLS; TLS tăng thêm là chênh lệch hai khoảng lồng nhau. DB-related wait gồm thời gian caller đợi worker, SQLAlchemy/transaction/roundtrip/SQL của các bước quyền, reserve/lease/send và fallback publish khi được chạy; không tự gọi toàn bộ số đó là thời gian PostgreSQL thực thi câu SQL.

LAT-01 dùng khoảng333ms trước generate, còn khoảng2.667ms cho generate. TCP+TLS hoàn tất khoảng474ms tính từ đầu lượt. Đến mốc trả fallback khoảng3.001ms, HTTP open vẫn chưa trả response headers cho caller; trace giữ trạng thái IN_FLIGHT_AT_RETURN. Không có body/usage/draft được chấp nhận, vì vậy không có chi phí validator hoặc publish thành công gây trễ trong ca này.

LAT-02 còn gần1.939ms khi generate đã trả về lỗi503; đây là lỗi provider, không phải hết deadline. Phase generate có outcome=OK chỉ có nghĩa hàm đã trả về GenerationResponse; `reason=PROVIDER_ERROR` và error_code mới mô tả kết quả nghiệp vụ. Body lỗi riêng đã che key xác nhận UNAVAILABLE và model đang có nhu cầu cao. Phép đo HTTP open khi lỗi có gồm đọc/lưu chẩn đoán lỗi riêng; không coi nó là TTFB thuần.

## Có thể kết luận và chưa thể kết luận

- Điểm nghẽn **đã tái hiện** nằm ở việc đợi phản hồi generate sau khi TCP/TLS đã hoàn tất, không nằm ở khối DB hoặc validator. Không có bằng chứng cần rewrite DB để giải quyết ca này.
- Quan sát503 xác nhận có tình trạng provider unavailable/high demand trong lần đo này. Khoảng sau kết nối vẫn gồm gửi request, đường mạng/upstream, queue/inference phía provider và đường phản hồi; client không đủ telemetry để tách riêng thời gian suy luận model hoặc quy chắc timeout cho queue.
- Hai ca cũ SCHEMA-07/08 chỉ có thời gian tổng và TIMEOUT. Không thể khôi phục phase đã không ghi. Phép đo mới dùng cùng hash payload/schema, tái hiện triệu chứng và chỉ ra điểm nghẽn của **ca mới**; không giả đã đo trực tiếp hai ca lịch sử.
- Tối ưu toàn bộ phần DB của LAT-01 chỉ tương ứng khoảng38ms đã đo; không có bằng chứng việc đó sẽ làm generate hoàn tất trước hạn. Reuse kết nối cũng chưa được benchmark, không hứa tiết kiệm TLS là giải quyết được hơn2,5s chờ sau kết nối.
- Caller timeout không chứng minh provider đã hủy xử lý. Không có usage/draft được chấp nhận thì giữ bất định, không ghi phí0 và không publish muộn. Thời gian caller khoảng3.001s có overhead lập lịch/cleanup cỡms; không tăng ngưỡng3s hoặc tính đó là valid generation.

## Trace đã thêm

`LlmExplanationService.last_timings` ghi phase, thời gian tương đối, thời lượng caller đợi, budget trước/sau và outcome. Có quyền ban đầu, dựng prompt/hash, reserve, count lease, token-count, quyền trước send, mark_sent, generate, quyền trước publish, validate/render, publish hoặc fallback_publish. Đường disabled không mang trace của lần trước; replay không tạo lại token-count/generate.

Runner opt-in bọc chính các phương thức urllib/http.client đang dùng để đo open đến header, TCP/DNS/proxy, connect+TLS và read body. Vẫn gọi nguyên phương thức gốc, giữ timeout, xác minh TLS và NoRedirect; không tạo request/retry mới. HTTP trace có lock và snapshot theo thời điểm caller trả; worker hoàn tất muộn không biến ngược IN_FLIGHT_AT_RETURN thành thành công. Capture trace diễn ra trước replay.

Trace chỉ chứa nhãn cố định, số đo và trạng thái; không chứa URL, key, header, owner/case/target ID hoặc nội dung người dùng. Raw response/lỗi và key tiếp tục nằm local trên E, được ignore. Không thêm field vào API sản phẩm, migration hoặc dependency.

## Kiểm trên bản commit và điều kiện giữ nguyên

Git archive `2bc797c` tại `reports/local/tasks/B07/committed-2bc797c/`:

| Kiểm | Kết quả |
|---|---|
| Toàn bộ không tích hợp |4.650 PASS,4 SKIP,172 deselected; hai FutureWarning ML có trước;34,29s |
| PostgreSQL B07 thật |9 PASS;2,47s; DB/container riêng đã dọn |
| Architecture |PASS |
| Sáu ca timing mới |Đo count/generate đúng, không có private values; late worker không sửa trace; replay/disabled không tái dùng phase cũ; HTTP header/body; late HTTP; connect/TLS lồng nhau |
| Hồi quy gold96 |96/96; prompt/library/gold không đổi |
| Payload và schema |Hash của hai lượt mới khớp bản flat trước đó, validator/config/provider payload code không đổi |

Bốn skip do M1 bundle/processed dataset vắng trong archive, không train ML. Không chạy lại toàn PG/FE vì không đổi DB schema hoặc giao diện. Các kiểm thử timing dùng fake/event/clock, không tiêu thêm API. Fixture TLS giả không liên hệ host thật.

Runner đo thật đã thực thi xong nhưng CLI trả exit1, không có output LLM hợp lệ mới. Pytest PASS của harness không được tính là generation hoặc latency PASS.

## Ngân sách, trạng thái và bước tiếp theo

Đã dùng2/4 lượt đo được duyệt. Cộng dồn18 generate reservations +18 count, cap20 còn2 lượt chưa dùng; giữ toàn bộ reservation cũ. Reserve lượt đo này0,0066USD; tổng0,0594USD trong trần10USD. Không có usage generate mới; chi phí hóa đơn vẫn chưa xác định. Dừng ở hai lỗi liên tiếp, không tự dùng nốt hai lượt chỉ để thử vận may.

Schema compatibility đã được xác nhận ở block trước vẫn giữ bằng chứng đó; lượt đo hiện tại không tạo output hợp lệ mới. Latency/quality còn NOT_QUALIFIED, chưa bật luật/classifier/dense index/LLM. Snapshot CORE ở hai lượt không đổi; replay không tạo thêm I/O provider hoặc trừ thêm budget.

Đầu việc tiếp theo nên là phương án vận hành khi provider chậm/quá tải: trạng thái unavailable rõ ràng, theo dõi completion/usage chưa chắc chắn và đánh giá lựa chọn provider/profile có SLA phù hợp trước activation. Giữ tổng3s, không bỏ validator/count hoặc retry cùng lượt. Những tối ưu kết nối cần được đo riêng trước khi nhận là giải pháp; không trì hoãn các block BE độc lập chỉ để tuning LLM.

## Change Ledger

| File | Symbol | Lý do |
|---|---|---|
|application/llm_explanation.py |timed/last_timings |Đo caller wait từng phase dưới cùng deadline |
|tests/b07_latency_support.py |HttpTimingProbe |Đo transport gốc, snapshot as-of caller return |
|tests/test_b07_latency.py; test_b07_http_latency.py |sáu đối chứng |Timing, late completion, privacy, nested connection |
|tests/test_b07_live.py |trace capture trước replay |Ghi bằng chứng theo từng ca, không đổi reason gốc |
|scripts/evaluate_b07.py; test_b07_scorer.py |cap20 |Ghi đúng quyền thêm4 và giữ bộ đếm cũ |
