# B02 — runtime nội bộ dùng chung evaluator v0.3
Profile SOFTWARE_INTERNAL / SCENARIO_DEMO, không activation production. Cách nối đã có trong application/scenario_factory.py; bootstrap mặc định không đổi. [Ma trận38/10](B02_CAPABILITY_MATRIX.md).

## Cấu hình và hợp đồng
- make_scenario_session(case_id,owner_id,release=...,transaction_json=None,transaction_links=(),extension_json="{}",knowledge=None) tạo ScenarioSession với score_mode=max, ML OFF và ReferenceContextAgent.
- scenario_profile_sha256(extension_json) pin bảng luật/tổ hợp/điểm, cấu hình tham chiếu và agent version. Manifest phải có component rulebase_v03, version scenario-runtime-1, profile SCENARIO_DEMO, đúng hash và policy rb03-shadow-02. Chỉ SOFTWARE_INTERNAL được chấp nhận.
- scenario_service(store,release=...,knowledge=...,bindings=...) nối CoreSessionService hiện có. ScenarioMockBinding chọn raw mock theo cặp case_id/owner_id từ nguồn server; không có endpoint nhận rule score/config/approval từ client.
- Nếu cần khôi phục release cũ, caller đăng ký compatible_factories đã pin; không tự nâng semantic version. Factory cũ CoreSession/context/reference vẫn tương thích. Release/mock/config đổi thì không tiếp tục checkpoint cũ bằng engine mới.
- CoreScenarioContext là metadata additive trong CaseRoutingResult. Có release/profile/mock hashes, demo_only=true, 38 rule IDs qua findings; NOT_OBSERVED khác EXCLUDED; NOT_CONFIGURED là chưa có nguồn, UNAVAILABLE là nguồn mock không dùng được. CTX MATCHED là đề xuất câu hỏi, không phải gian lận. Metadata được giữ trong snapshot/receipt/replay; không phải provider call mới.
- Schema sinh từ Python: contracts/CoreScenarioContext.schema.json. Không đổi public EngineResponse, P1/P2, RuleId production, frontend hoặc migration.

## T mock
Raw JSON tối đa500.000bytes, provenance=SIMULATED, có bundle_id/case_id/owner_id. accounts/entries/requests đều thuộc owner_id đó; message→request links phải duy nhất và trỏ request tồn tại. Evaluator còn đối chiếu target/recipient/amount/currency/action và đúng knowledge time với tin được quan sát. URL/authority references chỉ từ config có version, runtime demo không nhận REFERENCE như dữ liệu xác minh độc lập.

T01–T06 được tính từ raw records; findings giữ SIMULATED và locator, snapshot giữ bundle hash. Không dựng ngân hàng/sandbox/API bank. JSON/owner/link sai bị từ chối; request mock sai ngữ nghĩa hoặc bản ghi T không dùng được bị cô lập, T=UNAVAILABLE và text độc lập vẫn chạy. Thiếu/hỏng binding không được bịa T hoặc kết luận an toàn. C09 hoặc authority mock không thể cấp xác minh độc lập.

## Khôi phục và hỏi bổ sung
Snapshot data-only hiện có được dùng lại, không migration. READ/replay không chạy lại detector/Agent/KN. Metadata của receipt phải khớp release/profile/mock context đã pin; restore còn kiểm source/offset của scenario evidence. Auth/TTL/CAS được DB hiện có thực thi trước replay. Runtime pin case/owner/toàn bộ RoutingConfig; receipt có digest theo từng command, nên replay lịch sử vẫn đúng sau câu trả lời mới. Digest kiểm bất nhất, không thay auth hoặc chống quản trị DB sửa đồng thời mọi dữ liệu.

Mapping tối thiểu cho Agent hiện hành: CTX_R01→actor, CTX_R06→recipient, CTX_R07→fee. Các khoảng ngữ cảnh khác giữ thiếu rõ ràng và có thể INCONCLUSIVE; không giả Agent đã hiểu mọi luật. UNKNOWN không tạo sự thật đã xác minh, giới hạn3 câu toàn phiên giữ nguyên. KN chỉ tham chiếu, không thay KnPort.verify. Khi cổng verify lỗi, profile B02 vẫn gọi Agent rà/nghi vấn ngữ cảnh; không mở D hoặc chốt nhờ việc hỏi. Các profile legacy giữ hành vi fail-fast cũ.

## Dữ liệu kiểm và giới hạn chất lượng
114 ô seed nhưng 107 cặp rule/seed khác nhau. 912 phép kiểm đầu có 673 cặp rule/đầu vào duy nhất (10–23/rule). Bổ sung invariant dịch thời gian: tổng1.824 phép kiểm,1.521 cặp khác nhau (26–47/rule,12–16/nhóm trạng thái). Đây là kiểm metamorphic, không phải mẫu ngôn ngữ/thực độc lập. C01–C10 có30 nhánh dương/loại/thiếu và cooccurrence max-not-sum. Có32 ca xác nhận khóa trước chạy vòng đầu và16 ca khóa sau sửa review; đều không dùng để điều chỉnh kỳ vọng.

Một fixture C06 ban đầu vô tình đồng thời thỏa C09 nên đúng ra90, không70. Đã tách nguồn cảnh báo để kiểm C06 độc lập, giữ tổ hợp ban đầu thành ca kiểm90. Không sửa gold của912 rule checks. Các báo cáo/nhãn cũ giữ nguyên; B02_FIN_TRUST_PROVENANCE.json pin source hiện hành, test vẫn đối chiếu đúng mọi fixture/outcome cũ.

Đây là bằng chứng phần mềm/ngữ pháp có phạm vi. Chưa có cohort tin nhắn thật đủ quyền/cỡ mẫu nên FPR/recall/coverage thực tế NOT_MEASURED, QUALITY_NOT_QUALIFIED. Không dùng những tỉ lệ synthetic để bật luật/model. Embedding/LLM/ML thật, Agent tổng quát và production composition vẫn thuộc các block tiếp theo.

## Tái lập
Dùng interpreter dự án đã có, PYTHONPATH trỏ src của đúng checkout. Không tự cài dependency.
- python -B -m pytest tests/test_delivery_b02.py tests/test_delivery_b02_logic.py tests/test_delivery_b02_confirmation.py -q
- python -B -m pytest -q -m "not integration"
- python -B scripts/check_core021.py --log-dir reports/local/delivery-b02/pg -- -q -m integration
- python -B -m eng01.architecture_check

Runner PostgreSQL chỉ dùng image dự án đã có, pull=never, tạo database/container riêng có nhãn ownership rồi dọn đúng đối tượng đó. Không đổi DB đang dùng. Rollback phần runtime bằng cách không inject scenario_service; lịch sử giữ factory cũ hoặc báo không tương thích, không tự tái đánh giá bằng chính sách khác.

Bằng chứng commit và từng lỗi đã sửa: [báo cáo B02](../../../reports/B02_IMPLEMENTATION.md).
