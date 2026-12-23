# ENG01 — hoàn thiện bốn khối sản phẩm AI agent
19/12/2026 · **PLAN_APPROVED; B02_AWAITING_OWNER_REVIEW, B04_SOFTWARE_ACCEPTED** · baseline tài liệu411d2e6; source B04 kiểm lại6499f2a. B00 đồng ý trong hội thoại, chưa có activation record. [Báo cáo B04](../../reports/B04_IMPLEMENTATION.md); không suy ra các block khác đã hoàn tất.

## Mục tiêu và ràng buộc
Bao phủ MLOps, Agent/KN/LLM, BE và FE, từ yêu cầu đến vận hành sau phát hành. Không cắt embedding/LLM theo ngày MVP hoặc coi blueprint/prototype là phần mềm đã chạy.

Constitution/AGENTS, baseline đã duyệt, luồng Rulebase v0.3 bản 2, ADR 001–004 và schema Python hiện hành là nguồn ràng buộc. Audit 411d2e6 phản ánh hiện trạng; báo cáo CORE 020–024 chỉ chứng minh phạm vi đã kiểm, không thay cho nghiệm thu toàn hệ thống.

## Yêu cầu
- SR01: Map đủ 78 đầu việc backlog, 25 nhóm audit và 22 chức năng UI. Không nhân thêm module để đủ số; giữ trạng thái thực thi hiện tại.
- SR02: Mỗi quy trình [L01–L48](../../docs/planning/AI_AGENT_LIFECYCLE.csv) có block/test/evidence. Mỗi kỹ thuật [C01–C12](../../docs/planning/AI_AGENT_OPTIONAL_DECISIONS.csv) có quyết định, điều kiện xem lại và owner.
- SR03: Rulebase gồm 38 định nghĩa/10 tổ hợp, observations/relations/UNKNOWN, T mock và các cổng theo bản 2. Không lẫn lời kể, dữ liệu giả định, xác minh độc lập và tham chiếu KN.
- SR04: Embedding tài liệu/query thật cùng profile, vector release; so R0/R1/R2 và ghi quyết định R3. Lexical fusion, hybrid RRF và classifier fusion là ba công việc khác nhau.
- SR05: Agent có fact/state/checkpoint/memory/tool permissions và tối đa 3 câu hỏi toàn phiên. CORE giữ quyền quyết định. Không tự thêm planner/control loop bằng LLM.
- SR06: LLM có benchmark provider/model, prompt pack, ranh giới context, structured output theo Explanation hiện có, whitelist/semantic grounding và fallback. Timeout 3 giây, tối đa 1 attempt/lượt gốc. KN hit/ABSTAINED/include_explanation=false/MFI có 0 sends. Muốn đổi ngân sách phải có quyết định riêng.
- SR07: MLOps có quyền/nhãn/split/eval, model/calibrator/fusion/XAI, artifact/version parity/registry/rollback và monitoring; candidate chưa tự là qualified.
- SR08: BE có roles/ownership/TTL/CAS/version/idempotency/capability. FE không tự chấm điểm hoặc tạo telemetry giả. Candidate KN/prompt/model không tự publish.
- SR09: Bảo mật và quality gates được kiểm trong từng block. Đo component, trajectory và end-to-end trên tập khóa trước; có human review, fault/load/rollback drills. Tập mở để sửa không còn là holdout.
- SR10: Vận hành gồm monitoring tối thiểu dữ liệu riêng tư, incident/escalation, feedback quarantine, retrain/reindex/prompt change quay lại eval; xóa dữ liệu phải tính cả memory/vector/cache và retention của backup.

## Kiến trúc và phạm vi
Tái sử dụng modular monolith, contracts, CoreSession/ScenarioSession, AgentKnowledgeService/KnowledgeRetriever, DB/roles, application ports và FE hiện có. Không tự đổi framework, thêm microservices hoặc nới architecture guard.

Create/Modify trong subplan là mục tiêu đề xuất, không phải báo cáo file đã tồn tại. B00 đối chiếu HEAD/dirty paths của Anti và dành migration revision trước khi sửa phần liên quan; không ghi đè công việc người khác.

## Ba cấp nghiệm thu
1. SOFTWARE_ACCEPTED: hợp đồng/chức năng đạt trên commit với bằng chứng môi trường và giới hạn; không tự suy ra chất lượng thực tế.
2. QUALITY_QUALIFIED: đạt MetricGatePolicy đã ký trước đánh giá cuối, đúng dữ liệu/profile/operating point, cỡ mẫu và tài nguyên. Thiếu policy/data không được giả PASS.
3. ACTIVATED: owner cho phép bật đúng release/scope/outbound/cost. Duyệt kế hoạch hoặc đóng block không tự bật luật/model/provider.

## Cách thực thi sau duyệt
Giữ production rules, real ML và CORE API tắt mặc định trong giai đoạn hiện tại. Lần lập kế hoạch này không cài/tải model, gọi provider, gửi dữ liệu, đổi DB, push/merge hoặc deploy.

Sau khi được duyệt block và quyền cụ thể, làm trọn phạm vi, tự sửa/kiểm trên commit, commit nhỏ và báo một lần. Gói dependency/model/DB/provider phải có định danh/phiên bản/tài nguyên/chi phí cụ thể trước sử dụng; không hỏi duyệt từng test.

Không hứa một checklist bao phủ mọi thay đổi tương lai. Bất kỳ yêu cầu/ADR mới nào phải cập nhật traceability, owner và gate trước khi được coi là hoàn tất.

## Thực thi B04 — 19/12/2026
Source d3834d4 encode thật Gemini/BGE và kiểm PG, giữ nguyên Agent/default flags. B04 đã được duyệt phần mềm trên 6499f2a. Chất lượng truy xuất và kích hoạt vẫn chưa được duyệt. [Chi tiết](../../reports/B04_FIX_ACCEPTANCE.md).
