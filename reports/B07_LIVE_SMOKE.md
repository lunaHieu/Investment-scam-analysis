> Báo cáo này giữ kết quả8lượt đầu trước khi sửa. Block schema sau đó đã có4/6responsecuối hợp lệ,2timeout; xem [báo cáo mới](B07_GEMINI_SCHEMA_FIX.md). Không xóa lỗi cũ hoặc reset ngân sách.

# B07 — Kết quả smoke Gemini thật

**LIVE_SMOKE_FAILED / QUALITY_NOT_QUALIFIED / NOT_ACTIVATED.** Đã thực hiện trên cấu hình chủ dự án xác nhận; key và hai cờ Paid/live được đọc riêng từ `.env` được chỉ định, đưa vào cấu hình B07 ignored trên E. Không đưa key vào Git/log và không bật billing. Source cuối đã chạy smoke và hồi quy trọng điểm: `7fbaef9`, nhánh `feature/b07-grounded-llm`.

## Kết quả thực tế

| Mục | Kết quả |
|---|---|
| Provider/model yêu cầu | Gemini Paid theo xác nhận cấu hình; `gemini-3.5-flash-lite` |
| Token-count thật |8/8 thành công; mỗi phản hồi báo353 token |
| Lượt giữ chỗ dispatch generate |8/8; đã chạm cap smoke/provider, không chạy thêm |
| Diễn giải hợp lệ |0/8;8/8 dùng template, CORE không đổi |
| Phản hồi lỗi có bằng chứng HTTP |6 lượt có HTTP400; hai lượt đầu chỉ lưu lỗi generic, không đủ trace xác định mã HTTP |
| Nguyên nhân có body xác nhận |Hai lượt cuối: INVALID_ARGUMENT, JSON Schema tạo quá nhiều trạng thái ràng buộc để phục vụ |
| ModelVersion/request ID/usage generate |Không có; để null, không dựng metadata |
| Thời gian toàn bước |1,124–1,873s; trung vị1,165s; đây là thời gian trả fallback, không phải thời gian sinh thành công |
| Dự toán đã reserve |0,0264USD =8×0,0033; vẫn giữ reserve, không hoàn lại do thiếu usage |
| Chi phí hóa đơn thực |Chưa xác định; không suy lỗiHTTP là0USD |
| OpenAI |Chưa có key, không chạy và không dùng làm provider thay thế |

Tám lượt dùng cùng một profile giả lập, không phải tám vụ việc độc lập. Đây là kiểm kết nối/hợp đồng, không suy accuracy, precision/recall hoặc chất lượng giải thích. Test harness pytest báo PASS chỉ chứng minh runner thực thi; CLI smoke trả exit1 và `live_smoke_verified=false` đúng với0 output hợp lệ.

## Diễn tiến và từng ca lệch

[Từng ca](B07_LIVE_SMOKE_CASES.csv), [tổng hợp máy đọc](B07_LIVE_SMOKE.json). Bốn run riêng, mỗi run dừng sau hai thất bại liên tiếp; không gửi lại cùng owner/case/origin, không reset campaign budget. Cap8 được giữ qua các DB dùng một lần.

| Ca | Kỳ vọng | Thực tế / căn cứ |
|---|---|---|
|001–002 |Diễn giải hợp lệ có metadata provider |Template, PROVIDER_ERROR, chưa thu body/mãHTTP; nguyên nhân cụ thể chưa chứng minh cho hai ca này |
|003–004 |Như trên |Template, HTTP400, chưa có body lỗi |
|005–006 |Như trên |Template, HTTP400 sau khi sửa enum REST; do đó không được quy nguyên nhân chính cho casing enum |
|007–008 |Như trên |Template, HTTP400 INVALID_ARGUMENT; body riêng đã che key xác nhận schema quá nhiều trạng thái |

Thông báo provider nêu các khả năng gây phình trạng thái như tên/enum dài, giới hạn array lồng nhau và matcher giá trị. Schema hiện có bounds chuỗi và array lồng nhau; chưa đo từng thành phần để quy hết lỗi cho một keyword cụ thể. Không phải thiếu key, quá cap6000input hoặc vượt deadline3s trong các lượt đã chạy. Chưa chứng minh provider chấp nhận generation payload/model bằng một output thành công.

## Đã sửa trong phiên smoke

- `1243252`: chẩn đoán HTTP hữu hạn, không đưa error body hoặc header tự do vào trace; usage thiếu vẫn null. Có test đỏ/xanh chứng minh không lộ key/email.
- `b81ac22`: giữ số lượt smoke còn lại qua các run, không tính usage envelope ERROR là bằng chứng đã có response thực. Hai nhãn RESPONSE_OBSERVED ở artifact run đầu được giữ nguyên lịch sử; báo cáo này không dùng nhãn đó để chứng minh có response.
- `f061184`: đổi enum REST thành MINIMAL và thêm hồi quy. Đây là sửa theo [đặc tả REST](https://aistudio.google.com/api-reference/generate-content#thinking-config), không phải bằng chứng đã giải quyết schema400.
- `7fbaef9`: chỉ trong runner live, lưu error body đã che key riêng trên E, phục hồi error stream cho transport xử lý như cũ. Không thêm request/retry để thu body ngoài các lượt smoke đã đếm.

Khóa gold96, prompt và thư viện claim không đổi. Không sửa chính sách quyết định, B05, classifier, dense index hoặc luật; không gửi dữ kiện người dùng thật.

## Kiểm trên bản commit

Git archive `7fbaef9` trên E, log `reports/local/tasks/B07/committed-7fbaef9/`:146 ca B07 không tích hợp PASS,10 deselected;9 ca PostgreSQL B07 PASS; architecture PASS. Các kiểm hồi quy này dùng provider giả và không gọi API thật. DB/container riêng được dọn. Toàn suite dự án gần nhất vẫn là source27a562a trong báo cáo tiền nhiệm; không trình bày lại số4.620/157 thành lượt full-suite mới.

Raw provider/error bodies, private config và campaign nằm dưới `reports/local/`, không commit. Báo cáo công khai chỉ giữ nguyên nhân đã chắt lọc, số lượng, phiên bản và kết quả từng ca.

## Hướng xử lý tiếp theo để duyệt

Một block sửa tương thích schema Gemini, không đổi chất lượng validator:

1. Tạo biểu diễn wire schema gọn cho provider, giảm bounds/matcher gây phình grammar. JSON vẫn phải có bốn mục và ID; schema Python đầy đủ và kiểm required claims/support/scope/variant trên server giữ nguyên. Không chấp nhận output sai chỉ để đạt smoke.
2. Test đối chứng payload gọn cùng các output thiếu/thừa section, claim sai hoặc support sai; những output đó vẫn fallback. Kiểm token-count/payload digest, budget, deadline, replay và PostgreSQL trên commit.
3. Smoke bổ sung cần duyệt rõ số lượt vì8 lượt/provider của protocol hiện hành đã dùng hết. Đề xuất tối đa8 lượt Gemini mới trong trần10USD/1000generate toàn B07 đã duyệt, giữ mọi reserve cũ. Dừng nếu hai lỗi liên tiếp; không tự chuyển sang dev benchmark để né cap.
4. Chỉ ghi LIVE_SMOKE_VERIFIED khi có output qua validator và metadata thực. Cohort60dev/300final cùng utility vẫn là cổng riêng; LLM/rules/classifier/dense mặc định tắt.

## Change Ledger

| File | Symbol | Lý do |
|---|---|---|
|infrastructure/llm_provider.py; contracts/llm_generation.py; schema JSON |post_json/GenerationResponse/payload |Mã lỗi an toàn và enum REST đúng hợp đồng |
|scripts/evaluate_b07.py; tests/test_b07_live.py |smoke_allowance/live diagnostics |Không reset quota, thu bằng chứng riêng đúng giới hạn |
|tests/test_b07_provider.py; test_b07_scorer.py |hồi quy |Tái hiện trước sửa, không rò key và không cấp lại lượt |
|reports/B07_LIVE_SMOKE*; B07_VERIFICATION.json; planning |evidence/status |Ghi FAILED đúng thực tế, giữ cổng release tắt |
