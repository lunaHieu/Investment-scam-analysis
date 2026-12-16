# Đối chiếu Agent và thiết kế xác minh

Ngày 16/12/2026 · Mốc Git `1f2d0fe` cộng thay đổi cục bộ chưa commit. [Phương án B](spec.md) đã duyệt cho [V1–V3 ngoại tuyến](../../reports/AGENT_CONTEXT_PILOT.md). Bảng phân biệt kết quả đã ghi nhận với các bước dự kiến.

| Hạng mục | Minh chứng hiện có | Phần còn thiếu |
| --- | --- | --- |
| AGK-03 | [Manifest v1](../../data/reference/kn_uts_vlc_v1/manifest.json) ghi 8 nguồn UTS_VLC và 2 bổ sung, 26 đoạn, 31 câu gốc. | OFFLINE_REVIEW_READY. Còn rà độc lập, quyền theo mục đích, ánh xạ từng câu giải thích với nguồn và quy trình xuất bản. |
| AGK-04, BE-03 | [009](../009-agent-knowledge-preview/spec.md) và [kết quả mặc định](../../reports/AGENT_KNOWLEDGE_DEFAULT_RESULTS.json). Ở checkout cục bộ, POST /api/v1/agent/knowledge-preview bật fusion, có thể tắt. 32 JSON khớp psql, đủ 24/24 kể cả 18 liên văn bản, 8/8 thiếu căn cứ. | Hồi quy sau sửa M04. Không suy chất lượng trên câu mới. Trạng thái truy xuất là ứng viên. Chưa có quyết định HIT/MISS cho analyze, chưa kiểm thu hồi và mẫu dự phòng trọn luồng. |
| BE-03, AGK-07 | [Đối chứng HTTP](../../reports/AGENT_KNOWLEDGE_PREVIEW.md) ghi 8 ca, 6 quyết định mô phỏng và 0 truy vấn KN từ luồng rủi ro. | Khi cần model thật vẫn trả 503 MODEL_UNAVAILABLE. Không dùng kết quả câu hỏi KN thay P1 hoặc tự coi trích dẫn là xác minh giao dịch. |
| AGK-01/02, RUL-04 | Đã có bộ chọn 7 CTX và tính lại chỉ số theo sự kiện ngoại tuyến. [Workbench](../../docs/specs/eng01/v4.1/docs_md/ENG01_08_Agent_and_Orchestrator_v4.1.md) chạy trong tab. | Phiên thử nghiệm ghim bank trong release chính sách, lưu sửa và dừng cùng snapshot. Quản lý question_bank đầy đủ vẫn mở. Corpus KN không cấp sẵn release câu hỏi cho DB. |
| BE-05 | VerificationStore.start/answer ghim request, P1, policy, câu hỏi, kiểm revision và idempotency. [Kiểm thử DB](../../tests/test_db_integrity.py) có start song song, answer song song và chốt ba câu. | Đã thêm service và ledger B riêng, kiểm token theo hồ sơ, bộ ngắn và lịch sử sửa qua PostgreSQL thử nghiệm. Xác thực danh tính đầu cuối vẫn mở. |
| BE-08/10, AGK-05/06/07, FE-05 | [003](../003-pipeline-operations/spec.md) mô tả yêu cầu vận hành. | Chưa nghiệm thu quyền, trace, giao diện, quản lý nguồn hoặc quota. Giữ ML và gọi provider ngoài phạm vi. |

## Vòng đời đề xuất

| Thao tác | Trạng thái và kết quả |
| --- | --- |
| Đánh giá điều kiện | NOT_APPLICABLE nếu không đủ điều kiện hoặc hết chỗ cần hỏi. NOT_STARTED nếu có 1–3 câu. Hai trạng thái chỉ là kết quả chọn câu, chưa tạo phiên DB. |
| Bắt đầu | ACTIVE, revision 1. Khóa theo chủ hồ sơ, request_id, input_revision, p1_id. Cùng hồ sơ mở lại trả cùng phiên, kể cả đổi khóa gửi. |
| Trả lời | Mỗi câu đã trả lời kể cả UNKNOWN/SKIPPED tiêu thụ một vị trí. Đủ số câu đã ghim thì COMPLETED ngay. |
| Sửa | Cho sửa trong ACTIVE và COMPLETED. Thêm sự kiện thay thế, giữ chỉ số lượt, tính lại từ bản hiện hành, giữ trạng thái. Không ghi đè nguồn ban đầu. |
| Dừng sớm | ACTIVE → EARLY_STOPPED, giữ kết quả phần đã trả lời. Khóa sửa, không sinh NO, không mở lại bằng khóa mới. |
| Đổi input, hủy hoặc hết hạn | Chặn ghi cả khi gửi lại. Đổi input cần phân tích mới có lineage. CANCELLED và EXPIRED là trạng thái backend đề xuất, giữ thời hạn gốc. |

Mỗi thay đổi hợp lệ tăng revision một lần. Kiểm quyền và hiệu lực trước trả replay. Cùng khóa và cùng nội dung trả biên nhận gốc trước khi kiểm revision cũ. Đổi nội dung cùng khóa, revision sai hoặc phiên đóng trái phép trả 409. Hai thao tác khác nhau cùng revision chỉ một thành công. Ghi sự kiện, projection hiện hành, chỉ số và trace trong một giao dịch. Không ghi nội dung tin nhắn hoặc mã bí mật vào trace.

## Ranh giới lưu trữ và tương thích

- [0001](../../migrations/versions/0001_foundation.py) buộc p2_shadow_score ≥ p1_score_ref. [0006](../../migrations/versions/0006_context_snapshot.py) kiểm P1 và phiên bản. B cần bảng snapshot riêng theo session_id và revision, có ràng buộc chỉ số trong [0,1], liên kết đúng P1 và chính sách, cấm điểm khi ABSTAINED. Không nới sàn cũ, không đổi nhãn dữ liệu A thành B.
- [0002](../../migrations/versions/0002_db_integrity.sql) duy nhất theo phiên và fact. [0003](../../migrations/versions/0003_verification_pinning.sql) kiểm danh sách ghim và tự đóng ở lượt 3. Dùng migration tiến mới cho lịch sử sửa, dừng, quyền, ràng buộc một phiên và đóng theo độ dài snapshot. Kiểm nâng cấp trên dữ liệu cũ trước bật ghi. Khi quay lui tắt luồng mới và giữ lịch sử chỉ đọc.
- Giữ EngineResponse hiện tại với p2_shadow null. Dùng DTO phản hồi verify có phiên bản riêng đối chiếu [P2Shadow](../../docs/specs/eng01/v4.1/contracts/EngineResponse.schema.json). Ghi score_type, context_index, p1_score_ref chỉ để đối chiếu, revision, fact, mã rule đã dùng và loại trùng, giới hạn và mức xác minh. P2 null vẫn trả trạng thái và fact ở cấp phiên.
- Giữ giới hạn 10.000 ký tự, URL 2.048, NFC và locator gốc theo [quyết định hiện hành](../../docs/CONTRACT_DECISIONS.md). Fixture ghim Source và revision. CAS-03/04/05 còn mở, chưa nhận hồ sơ đa nguồn trực tiếp từ sản phẩm.

[Kế hoạch thực thi](../../docs/superpowers/plans/2026-12-16-agent-verification.md) · [Nghiệm thu](tasks.md)
