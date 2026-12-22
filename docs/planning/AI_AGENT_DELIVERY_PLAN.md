> B12.01–03 đã kiểm chạy thử nội bộ trên `74e2bf4`. 60/60 ca bắt buộc đạt, phiên 20 phút kết thúc PAUSED. Luật, classifier, dense index và LLM giữ tắt. Chất lượng AI, người dùng thật và production còn cổng riêng. [Báo cáo B12](../../reports/B12_IMPLEMENTATION.md). Các mốc bên dưới giữ làm lịch sử đối chiếu.

> B11.01–04 đã kiểm phần mềm nội bộ trên `163bffd`.48/48ca,9/9gate đạt. Remote CI cấu hình chưa chạy; model quality/MFI live/pilot còn cổng riêng. [B11](../../reports/B11_IMPLEMENTATION.md).

> B10 A01–A17 đã kiểm phần mềm nội bộ tại b4faf14 và giao diện39b1fb9. [Báo cáo](../../reports/B10_IMPLEMENTATION.md). Chất lượng model và vận hành production giữ cổng riêng.

> B09 U01–U05 đã triển khai. Chốt phần mềm nội bộ, 59/59 ca bắt buộc đạt trên c1e72e5. U05-12 chuyển cải thiện sau theo duyệt của chủ dự án. [Báo cáo B09](../../reports/B09_IMPLEMENTATION.md).

> B08.01–06 đã kiểm phần mềm trên `ea02df4`. [Báo cáo B08](../../reports/B08_IMPLEMENTATION.md). Chưa kiểm bên nhận MFI thật.

> B07: provider resilience SOFTWARE_VERIFIED trênbbb0c1f; live latency và chất lượng vẫn chưa đạt, các mặc định tắt. [Báo cáo](../../reports/B07_PROVIDER_RESILIENCE.md).

> Cập nhật sau B00: B06.01–04 đã kiểm phần mềm tại bc2692c; chất lượng hội thoại vẫn chưa đạt cổng AG-01, mặc định tắt. [Báo cáo B06](../../reports/B06_IMPLEMENTATION.md). Mô tả baseline bên dưới được giữ để truy vết.

# Hiện trạng sau B00 đồng bộ

Kế hoạch hoàn thiện toàn dự án đã được chủ dự án duyệt qua hội thoại. B00 cập nhật source, báo cáo bàn giao và backlog, không cấp quyền bật thành phần. Xem [hiện trạng và điểm còn thiếu](../../reports/B00_CURRENT_STATE.md), [13 block](../../reports/B00_BLOCKS_CURRENT.csv) và [thứ tự đã duyệt](PROJECT_COMPLETION_BLOCKS_PROPOSAL.md).

B05 đã triển khai structured requirements, 48 ca đang chờ review. B06/B08/B09 có thể tiếp tục phần mềm qua contract, trạng thái thiếu căn cứ và fallback đã kiểm. Quyền phát hành vẫn phụ thuộc quality gates. Hướng dẫn dưới đây có một số mốc lịch sử, snapshot hiện trạng B00 ở trên được ưu tiên khi giao việc.

# Kế hoạch hoàn thiện sản phẩm ENG01 — bốn khối
19/12/2026 · **KẾ HOẠCH ĐÃ DUYỆT; B02 CHỜ DUYỆT, B04 ĐÃ DUYỆT PHẦN MỀM** · baseline tài liệu411d2e6; source kiểm lại6499f2a. Q1–Q3 đã sửa; kiểm lại3.824nonDBPASS/140PGPASS, xem reports/B04_FIX_ACCEPTANCE.md. Quality/activation còn riêng.

Kế hoạch tổng thể/B00 đã được đồng ý trong hội thoại; B02 và B04 được giao riêng, đã kiểm phần mềm theo phạm vi được duyệt. Đây là kế hoạch về phạm vi và thứ tự triển khai, thay cho việc tiếp tục cắt phạm vi theo ngày MVP. Tài liệu không xác nhận các chức năng dưới đây đã hoàn tất và không tự cấp quyền chạy model, mở dịch vụ hoặc phát hành.

## Hiện trạng làm mốc
- CORE 020 có đánh giá ngoại tuyến; CORE 021–024 có persistence, giao diện timeline, Agent ngữ cảnh tất định và KN tham chiếu trong phạm vi đã kiểm. ScenarioSession đã nối factory/runtime nội bộ ở B02; chín detector FIN/URL vẫn tắt.
- KN hiện có 10 nguồn / 26 chunks và bộ 32 câu cũ. Fusion hiện hành là lexical/clause fusion; **B04 đã có document/query embedding thật và vector candidate/PG được kiểm; dense/hybrid trong Agent còn B05, chưa đổi mặc định**.
- Agent chưa có LLM runtime. Model Anti bàn giao là candidate; chưa đủ để tuyên bố chất lượng tiếng Việt hoặc toàn bộ hệ thống đã sẵn sàng.
- Prototype 5 chức năng User / 17 chức năng Admin không đồng nghĩa backend đã hoàn thiện. Bảng coverage giữ riêng bằng chứng prototype, source và kế hoạch.

Chi tiết từng thiếu hụt: [audit hiện trạng](../../reports/MVP_V1_WORK_INVENTORY_2026_12_17.csv). Luồng tổng thể v0.3 bản 2 đã duyệt vẫn là ràng buộc; CORE sở hữu quyết định, Agent kiểm ngữ cảnh, KN tham chiếu không xác minh vụ việc.

## Trách nhiệm bốn khối
| Khối | Trách nhiệm chính | Block |
| --- | --- | --- |
| MLOps | Quyền dữ liệu, nhãn/splits, huấn luyện/đánh giá/calibration/fusion, bundle/registry, reproducibility và monitoring model; phối hợp lifecycle embedding | B01, B03; phối hợp B04/B11/B12 |
| Agent / KN / LLM | Tri thức, embedding/index, retrieval, context/fact/memory/tools, prompt/provider/structured output/grounding và ngân sách gọi | B04–B07 |
| BE / CORE | Hợp đồng, rulebase/kịch bản/T mock, policy/routing, API/DB/quyền, jobs và tích hợp các thành phần | B00, B02, B08 |
| FE | Toàn bộ chức năng User/Admin, trạng thái thật, bằng chứng theo khoản, quyền và khả năng tiếp cận | B09–B10 |
| Chung | Đánh giá hệ thống, bảo mật, phát hành, pilot và vận hành sau phát hành | B11–B12 |

## Các block đã duyệt về kế hoạch, giao thực thi theo từng block
Mỗi block là một đơn vị giao việc lớn; các task/test/commit bên trong được thực hiện liền mạch theo phạm vi đã duyệt, không hỏi từng bước nhỏ.

| Block | Đầu ra | Phụ thuộc | Cổng nghiệm thu chính — đọc đủ trong subplan |
| --- | --- | --- | --- |
| [B00](../superpowers/plans/2026-12-17-backend-core-delivery.md#b00) | Chốt sản phẩm, kiến trúc, hợp đồng và cổng nghiệm thu | Không | Có quyết định ký nhận cho DP01–DP10 hoặc trạng thái BLOCKED có chủ xử lý; không có quyết định mở bị giấu trong cấu hình. |
| [B01](../superpowers/plans/2026-12-17-mlops-delivery.md#b01) | MLOps dữ liệu, nhãn, chia tập và bộ đánh giá | B00 | Chạy lại cùng release cho cùng số raw/clean/quarantine, group/split hashes; giao nhóm giữa partitions bằng0. |
| [B02](../superpowers/plans/2026-12-17-backend-core-delivery.md#b02) | Rulebase v0.3 và CORE runtime đầy đủ theo phạm vi duyệt | B00 | Tất cả38 định nghĩa/10 tổ hợp được gắn trạng thái triển khai rõ; mục chưa hỗ trợ trả UNKNOWN/NOT_CONFIGURED, không giả MATCHED. |
| [B03](../superpowers/plans/2026-12-17-mlops-delivery.md#b03) | MLOps model, calibration/fusion, serving và XAI | B01 | Model/calibrator/preprocess/data/split/dependency versions và hashes kiểm được; lệch sklearn không bị bỏ qua để cho PASS. |
| [B04](../superpowers/plans/2026-12-17-agent-kn-llm-delivery.md#b04) | KN lifecycle, embedding thật và vector release | B00 | Có run thật với model/revision/preprocess/pooling/dimension/dtype/normalization/instructions và tài nguyên được ghi; BGE-M3dense1024 là mốc đánh giá, không tự gọi production winner. |
| [B05](../superpowers/plans/2026-12-17-agent-kn-llm-delivery.md#b05) | RAG: query builder, dense/hybrid, rerank và grounding retrieval | B02, B04 | Có dense và hybrid chạy thật qua Agent/SQLAlchemy/psycopg; lexical-only được đánh capability đúng tên, không gọi FTS là BM25. |
| [B06](../superpowers/plans/2026-12-17-agent-kn-llm-delivery.md#b06) | Agent: fact/state, memory, tools và human escalation | B02, B05 | Không thêm vòng LLM tự trị ngầm; CORE giữ quyền quyết định, Agent chỉ đề xuất fact/question/review với nguồn và giới hạn rõ. |
| [B07](../superpowers/plans/2026-12-17-agent-kn-llm-delivery.md#b07) | LLM có kiểm soát: prompt, structured output, validator và LLMOps | B05, B06 | Có provider/model/revision/prompt/params/outbound-data/cost budget được duyệt và ít nhất smoke thực có request ID; mock-only không chứng minh đã nối LLM. |
| [B08](../superpowers/plans/2026-12-17-backend-core-delivery.md#b08) | BE tích hợp API, DB, quyền, job và capability | B02, B03, B06, B07 | API schema sinh từ Python; capability phân biệt OFF/READY/UNAVAILABLE/EXPERIMENT_ONLY và lexical/dense/rerank/model; không hardcode readiness theo ý muốn. |
| [B09](../superpowers/plans/2026-12-17-frontend-delivery.md#b09) | FE User: luồng đầu cuối, giải thích và khả năng tiếp cận | B06, B08 | Map đủ U01–U05 sang luồng thật; route có thể hợp nhất nếu không mất chức năng và được ghi mapping. |
| [B10](../superpowers/plans/2026-12-17-frontend-delivery.md#b10) | FE Admin: dữ liệu, model, tri thức, batch và vận hành | B01, B03, B04, B07, B08 | Map đủ17mã Admin trong ma trận UI; không đếm22màn prototype là22tính năng backend đã có. |
| [B11](../superpowers/plans/2026-12-17-validation-release-operations.md#b11) | Đánh giá tổng thể, bảo mật, CI/CD và release candidate | B01, B02, B03, B04, B05, B06, B07, B08, B09, B10 | Không còn Critical/Important chưa xử lý trên phạm vi RC; nguồn/case/quyền/risk-authority/unsafeexternalaction invariants đạt toàn bộ bộ an toàn đã duyệt. |
| [B12](../superpowers/plans/2026-12-17-validation-release-operations.md#b12) | Pilot, monitoring, feedback và vòng cải tiến sau phát hành | B11 | Có runbook với owner/escalation/rollback/backup/decommission và một vòng diễn tập lỗi có trace thật; không chỉ viết tài liệu. |

## Thứ tự và điểm dừng
1. B00 chốt gói quyết định, contract và operating point trước. Không để ngưỡng chất lượng chỉ xuất hiện sau khi xem kết quả.
2. Sau B00: B01, B02 và B04 có thể phát triển theo quyền sở hữu file riêng. Không tự song song hóa ghi cùng file hoặc dùng nhãn chưa khóa.
3. B03 theo B01; B05 theo B02/B04; B06 theo B02/B05; B07 theo B05/B06.
4. B08 tích hợp các ports đã nghiệm thu. FE có thể chuẩn bị theo contract, nhưng B09/B10 chỉ nghiệm thu khi API tương ứng chạy thật.
5. B11 kiểm release candidate nội bộ; B12 chạy pilot và diễn tập vận hành. B11 không phụ thuộc kết quả B12, còn quyền production là quyết định riêng sau pilot.

## Cách nghiệm thu một block
Ba trạng thái độc lập: **SOFTWARE_ACCEPTED** (code/hợp đồng đạt), **QUALITY_QUALIFIED** (đạt policy chất lượng trên đúng dữ liệu/profile), **ACTIVATED** (được bật cho release cụ thể). Một bundle chạy được hoặc một bộ synthetic pass không tự đạt cả ba.

Mỗi lần bàn giao phải có: commit và tree sạch trong phạm vi; manifest môi trường/artifact/config/hash; tập kiểm đã khóa và quyền dùng; lệnh tái lập; kết quả theo slice với mẫu số; từng ca lệch và nguyên nhân; lỗi còn lại/giới hạn; rollback; cập nhật backlog/HANDOFF. Kiểm trên commit đã tạo, gồm regression và tập xác nhận chưa dùng sửa; mở tập để sửa thì đổi vai trò thành dev và khóa tập xác nhận mới. Không lấy tỷ lệ trên tập nhỏ để khẳng định chất lượng ngoài thực tế.

Các bất biến an toàn phải đạt trong bộ đối chứng: không xuyên chủ/khoản/revision, không bịa bằng chứng/xác minh, không coi lỗi hoặc thiếu model là điểm 0, không vượt quota, không để LLM thay quyết định. Với chỉ số chất lượng thống kê, B00 phải chốt **số, đơn vị, slice, min_n và cơ sở khoảng tin cậy** trong MetricGatePolicy; thiếu chúng là BLOCKED, không tự đặt ngưỡng cho pass. Chưa đủ dữ liệu thật thì giữ trạng thái giới hạn và thành phần tắt.

## Hồ sơ quyết định trước thực thi
[DP01–DP10](AI_AGENT_DECISIONS.md) là một gói review: scope, ngưỡng, model/provider, dependency/resource/cost, privacy, input limits, DB, phối hợp Anti và activation. Các giá trị chưa có bằng chứng được đánh dấu rõ. Duyệt kế hoạch không đồng nghĩa duyệt một dependency/model/provider chưa định danh.

Giữ nguyên modular monolith, Python/TypeScript, contracts và các ports hiện có. Không mặc định thêm microservices, framework Agent hoặc hệ multi-agent. Đường dẫn trong subplan là mục tiêu đề xuất; kiểm HEAD và ownership với Anti trước khi sửa. Migration phải được cấp revision sau preflight, không chiếm trước số trên nhánh chung.

Trong lần cập nhật này chỉ thay tài liệu: giữ luật và ML thật tắt; không cài/tải, không gọi provider, không đổi database, không push/merge/deploy. Khi được duyệt block và quyền cụ thể, thực hiện trọn block, tự sửa/kiểm/commit nhỏ rồi báo một lần.

## Kiểm soát bỏ sót
- [48 quy trình bắt buộc](AI_AGENT_LIFECYCLE.md): yêu cầu → block → bằng chứng; áp dụng xuyên vòng đời, không chỉ giai đoạn code.
- [12 nhóm kỹ thuật có điều kiện](AI_AGENT_OPTIONAL_DECISIONS.md): lý do chưa chọn, điều kiện xem lại và owner; không thêm công nghệ chỉ để đủ tên.
- [Traceability 78 đầu việc / 25 nhóm audit](AI_AGENT_TRACEABILITY.csv); [22 chức năng giao diện](AI_AGENT_UI_COVERAGE.md).
- [Hợp đồng liên block](AI_AGENT_INTERFACE_CATALOG.md), [spec](../../specs/025-product-delivery/spec.md), [nguồn chính thức và giới hạn áp dụng](../research/2026-12-17-ai-agent-delivery-sources.md).

Khung vòng đời có nhiều phần dùng chung giữa các sản phẩm AI agent; lựa chọn agent tự điều phối, ReAct, fine-tuning, GraphRAG hay MCP phụ thuộc bài toán. Mỗi yêu cầu/ADR mới phải cập nhật các bảng coverage và gate liên quan trước khi được coi là hoàn tất. Checklist này là cơ chế rà soát cho ENG01, không phải lời bảo đảm mọi thay đổi tương lai đều đã biết trước.

## Trạng thái B00
Phần mềm cổng kiểm tra và gói quyết định đã được chuẩn bị. [Review một lần DP01–DP10, ngưỡng và quyền đề xuất](B00_DECISION_PACKAGE.md). Chủ dự án đã đồng ý gói B00 trong hội thoại; activation record vẫn chưa ký. B02 đã được giao và triển khai nội bộ, xem cập nhật dưới. B04 đã được duyệt riêng ở phạm vi phần mềm. Giữ luật/ML thật tắt. [Candidate thực](../../reports/B00_RELEASE_REVIEW.json) cố ý BLOCKED, không lấy approval fixture của test làm quyền triển khai.

## Trạng thái B02 — 18/12/2026
Đã thực hiện phương án B được owner cho phép, dùng chung evaluator/factory/Agent-KN/HTTP/PG; source aef8331 đã kiểm từ git archive. [Kết quả, từng lỗi review, giới hạn và Change Ledger](../../reports/B02_IMPLEMENTATION.md). Trạng thái SOFTWARE_VERIFIED_AWAITING_OWNER_REVIEW; QUALITY_NOT_QUALIFIED, activation=false. Không dùng kết quả này để đánh dấu xong embedding/LLM/Agent tổng quát hoặc phần ML của Anti.

## Trạng thái B04 — 19/12/2026
Phương án được duyệt đã đổi sang Gemini Embedding2 API và một BGE-M3 local; Qwen không thực hiện. Có encode thật document/query, profile/vector candidate và lifecycle PG, đã kiểm lại trên [6499f2a](../../reports/B04_FIX_ACCEPTANCE.md). [Báo cáo và từng ca còn lệch](../../reports/B04_IMPLEMENTATION.md), [runbook](../KN_EMBEDDING.md). SOFTWARE_ACCEPTED_IN_CHAT; quality/activation chưa đạt. Agent vẫn lexical/clausefusion, B05 mới tích hợp dense/hybrid/no-answer; chưa tự coi RAG hoàn tất.

## Mốc lịch sử — phương án B05 trước triển khai
B04 phần kiểm phần mềm đã được owner duyệt trong hội thoại; quality/activation giữ riêng. [Phương án trọn B05](../superpowers/plans/2026-12-19-b05-retrieval.md): query theo khoản, exact Gemini dense + lexical RRF, một reranker thử có điều kiện, support/no-answer và trace; kèm ngưỡng/cỡ mẫu/tài nguyên xin duyệt. Mốc lịch sử ghi lúc chưa triển khai. Hiện đã có code B05, xem hiện trạng B00 ở đầu tài liệu.

## Giao việc từng task

[Gói điều phối B00–B12](work-packets/README.md) chia phần còn lại thành 71 task. Model thực hiện báo cáo ngay sau từng task, kể cả khi bị chặn. Gói chỉ phục vụ lập kế hoạch và bàn giao.
