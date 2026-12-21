> Kết quả mới nhất5ff1b44: schema Gemini phẳng đã được API chấp nhận;4/6output cuối qua full validator,2timeout; đủ8lượt bổ sung đã duyệt. [Báo cáo schema](B07_GEMINI_SCHEMA_FIX.md). Bằng chứng baseline bên dưới được giữ để truy vết.

> Lịch sử trước sửa schema trên7fbaef9: **0/8 diễn giải hợp lệ, LIVE_SMOKE_FAILED**, schema bị Gemini từ chối HTTP400 vì quá nhiều trạng thái. Key/count hoạt động; đã dừng ở cap8, không bật mặc định. [Báo cáo](B07_LIVE_SMOKE.md). Full-suite27a562a bên dưới là bằng chứng lịch sử, không phải lần chạy lại toàn dự án trên7fbaef9.

# B07 — Diễn giải LLM có kiểm soát

**B07.01–03: SOFTWARE_VERIFIED. B07.04: PARTIAL. LIVE_SMOKE_VERIFIED / LATENCY_NOT_QUALIFIED / QUALITY_NOT_QUALIFIED / NOT_ACTIVATED.** Source `27a562a`, baseline `d527a06`, nhánh `feature/b07-grounded-llm`. Chủ dự án đã duyệt trọn phương án, ngân sách10USD/1000generate +1000count, DB test riêng và migration mới. Chưa push/merge.

## Đã triển khai

- Hợp đồng request/draft/receipt và JSON Schema sinh từ Python; thư viện hữu hạn38 chủ đề hiện có, prompt alias, chọn claim/variant cho bốn mục. Validator/renderer kiểm required claims, support, scope, revision và hiệu lực; không sinh nhận định pháp lý/verified/điểm mới. Giới hạn rõ: một chủ đề có hỗ trợ mỗi bundle, không tổng hợp mọi dấu hiệu; nội dung kiểu mẫu, utility chưa được chứng minh.
- Dịch vụ gọi một lần có deadline tổng3s, token-count trước generate, hai worker không queue vô hạn, refusal/error/timeout/budget/revocation dùng template. REST Paid Gemini và OpenAI có model cấu hình theo phương án; không retry/repair/provider fallback. Chưa chứng minh API thực chấp nhận payload/model vì chưa gọi thật.
- Migration0014, budget mặc định inactive, attempt ledger owner/request/origin không reset khi đổi model/prompt/snapshot. COUNT/SENT/SUCCEEDED có kiểm quyền/scope/deadline; khóa cùng transaction với trạng thái CORE/owner/source trước lưu. Không giữ transaction khi gọi mạng. Campaign ledger trên E giữ trần toàn block qua các DB dùng một lần; unknown dispatch giữ reserve, không tự gửi bù.
- API bổ sung sau commit CORE: POST `/internal/v1/core/cases/{request_id}/session/explanation`. Owner bearer + expected_version/target_id; receipt gắn snapshot, không sửa risk/assessment/timeline. Bootstrap opt-in đòi factory và callback quyền rõ ràng. Default OFF; cấu hình opt-in thiếu thành phần bị từ chối. Endpoint này chưa được nối UI mới trong B07.
- Tập96 logic khóa trước chạy, scorer riêng, protocol/cohort review gate và live smoke opt-in. Mô hình không nhận nguyên văn hoặc định danh thật. Hiện chỉ cấp synthetic; chưa cho phép dữ liệu người dùng thật.

## Kiểm trên bản đã commit

Log/archive trên E: `reports/local/tasks/B07/committed-27a562a/`. Kết quả chi tiết ở [verification](B07_VERIFICATION.json). Không cài thêm dependency, không sửa DB người dùng. PostgreSQL test/container riêng được runner dọn sau chạy.

| Kiểm | Bằng chứng |
|---|---|
| Gold96 lần đầu | 96/96 khớp, fake providers; không sửa gold để khớp |
| Gold96 trên source cuối | [Từng ca](B07_CASE_RESULTS.csv), [hash/phạm vi](B07_CONFIRMATION_RESULTS.json) |
| Không tích hợp | 4.620 PASS,4 SKIP,172 deselected; hai FutureWarning ML thư viện có trước |
| PostgreSQL thật |157 PASS,15 SKIP,4.624 deselected; PostgreSQL17.12/pgvector1.0.0/migration0014, gồm9 ca B07 |
| Architecture / contracts / FE | Architecture PASS, export khớp source; TypeScript PASS,15/15 client tests, production build PASS; ba browser mode cũ đạt trong integration |
| Review độc lập toàn nhánh | Ba Important, cả ba đã có test tái hiện đỏ rồi xanh |
| Provider thật |Schema fix5ff1b44:4/6response cuối qua validator có metadata thật;2timeout. Xem B07_GEMINI_SCHEMA_FIX.md; chất lượng/latency chưa đủ |
| Benchmark/utility300 | Chưa có cohort và review đủ điều kiện; không có chỉ số chất lượng model |

Bốn skip không tích hợp do thiếu M1 bundle/processed dataset trong archive.15 integration skip gồm14 benchmark B05 opt-in và1 paid B07 live; không coi skip là PASS hoặc tự chạy benchmark B05.

## Lỗi đã sửa và từng ca còn lệch

Không còn ca lệch trong96 ca phần mềm đã khóa. Điều này không chứng nhận chất lượng giải thích của provider thật hoặc chất lượng phát hiện lừa đảo.

| Nhóm phát hiện | Tái hiện và xử lý |
|---|---|
| Scope publish race | Ba PG ca owner bị thu hồi/source bị purge/CORE đổi revision: khóa scope phải giữ đến commit; đã sửa thứ tự advisory/row locks như CORE, không giữ khóa qua HTTP |
| Scorer tự xác nhận chất lượng |300 hàng tự đánh dấu review từng được coi là đủ; nay phải có dossier cohort/gold/config trước chạy và output review đúng hash/thời gian; cấu hình chọn sau final bị loại |
| Metadata provider | Header chứa bearer/email/control chars lọt vào request_id; chuyển thành null nếu không đúng label hữu hạn, giới hạn160 ký tự; token usage strict nonnegative |
| Callback quyền bị lỗi | Postcommit request từng ném RuntimeError; nay template, không outbound và CORE giữ nguyên |
| Deadline chỉ quanh generate | Đã bao gồm grant/factory/count/ledger và caller wait; kết quả muộn không publish; không hứa hủy được provider đã nhận |
| Hồi quy source-lock | Archive6f739af có1unit fail do thêm protocol vào ports.py đã khóa lịch sử; chuyển riêng llm_ports.py và giữ hash/provenance cũ, không sửa gold báo cáo B02 |
| Hồi quy health DB | Archive22957e7 có1fail/6setup errors do readiness chưa nhận0014; thêm revision và điều kiện bảng LLM,39PG kiểm trọng điểm xanh; kiểm lại source27a562a |

Không tạo thêm tập holdout để che lỗi; các ca review là hồi quy bổ sung. Review độc lập không đánh giá live availability, latency hoặc tính xác thực của cohort con người chưa có; ba phần đó vẫn chưa được chứng minh.

## Phần chưa hoàn tất và bước tiếp theo

1. Schema đã gỡ và8lượt bổ sung đã dùng hết:4/6lượt bảncuối hợp lệ,SCHEMA07/08timeout; chưa đủ latency gate. Giữ ngân sách cũ và mặc định tắt; OpenAI chưa chạy.
2. Chưa có60 nhóm dev và300 nhóm final độc lập đã review. Gói local hiện chỉ là inventory38 chủ đề cùng phiếu trống, không phải300 ca đủ chuẩn. Chuẩn bị cohort có căn cứ, review theo lô, khóa gold/config; sau đó hoàn thiện runner cohort, paired utility và phase latency theo [protocol](B07_EVALUATION_PROTOCOL.md). Không gọi runner smoke hiện tại là benchmark đủ ngưỡng.
3. B08 có thể làm phần capability/hợp đồng và trạng thái unavailable dựa trên phần mềm hiện có. Đưa phương án B08 để chủ dự án duyệt trước khi triển khai. Không quay lại vòng sửa nhỏ B05.

AGK-05 giữ IN_PROGRESS, B07.04 PARTIAL. Luật/classifier/dense index/LLM mặc định tắt; không thay extractor/ML thật/B05 runtime, corpus hoặc scorer.

## Change Ledger

| File/nhóm | Symbol | Mục đích |
|---|---|---|
| contracts/llm_generation.py; export_contracts.py | DTO/schema | Request/selection/receipt đóng và metadata an toàn |
| agent/llm_prompt.py; explanation_claims.py; grounding.py | builder/catalog/validator/renderer | Nội dung có giới hạn và grounding tất định |
| application/llm_explanation.py; llm_ports.py | LlmExplanationService | One-shot/deadline/fallback |
| application/core_postcommit_explanation.py; core_session_service.py; interfaces/http/core_session.py; bootstrap.py | explain/opt-in | Diễn giải sau lưu CORE, theo owner/revision |
| infrastructure/llm_provider.py; llm_attempt_store.py; llm_campaign.py; migration0014 | REST/ledger/campaign | Dispatch/budget/trace có giới hạn |
| infrastructure/postgres.py; config.py | readiness/defaults | Nhận schema mới, mặc định không bật LLM |
| scripts/evaluate_b07.py; tests/test_b07*; test_delivery_b07.py | evaluation/fault tests | Tái lập và không nhầm software/human/provider quality |

Hướng dùng/giới hạn: [prompt pack](../docs/agent/B07_PROMPT_PACK.md). Các model/giá/quyền dự kiến dẫn nguồn trong [phương án đã duyệt](../docs/superpowers/plans/2026-12-21-b07-llm.md); chưa phải xác nhận khả dụng bằng paid smoke.
