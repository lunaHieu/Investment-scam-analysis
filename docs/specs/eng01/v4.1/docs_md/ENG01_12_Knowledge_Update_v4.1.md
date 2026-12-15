# ENG01 — Quản trị tri thức và phát hành v4.1

## 1. Vai trò và trạng thái thực thi

Tri thức hỗ trợ giải thích và kiểm chứng lời mời đầu tư. Nó không xác định ground truth, tự sửa model hoặc xác nhận danh tính/giấy phép. V4.1 có 5 màn hình User và 17 màn hình Admin dùng chung dữ liệu tab; Nguồn, Tri thức, Phát hành, Phản hồi và Nhật ký đã có thao tác liên thông.

Candidate KB hiện chưa được dùng trong runtime retrieval hoặc P1. Publish/revoke thay trạng thái, kbVersion, snapshot và audit. P1 cũ bất biến; phiếu hiển thị phiên bản đã ghim cùng overlay khi kho hiện tại khác. Actual LLM sends luôn 0. Contract `eng01-response.4.0` được giữ; đây là nâng cấp workflow/UI, chưa là backend KB.

Nguồn thiết kế kế thừa luồng candidate v3 và tài liệu tri thức v4.0. Cách tổ chức tương tự ENG02/ENG03 được áp dụng theo miền đầu tư, không sao chép ngưỡng retrieval, dữ liệu hoặc trọng số của các engine đó.

## 2. Tách dữ liệu cá nhân và tri thức chung

| Lớp | Nội dung | Ràng buộc |
|---|---|---|
| Hồ sơ User | Raw input, evidence, answers và revision trong tab. | Phục vụ đúng ca; xuất case có thể chứa nội dung riêng. |
| Candidate | Mã dấu hiệu, điều kiện và ví dụ do người biên tập viết. | Chưa là kiến thức đã xác minh; không sao chép raw chat vào mẫu. |
| Snapshot quản trị | Thẻ đã publish, version, danh sách revoke, kết quả regression. | Bản bàn giao mô phỏng; chưa có index hoặc runtime retrieval. |
| Telemetry/audit | ID, trạng thái, version và mã sự kiện được phép. | Không raw text/URL; export bỏ ghi chú tự do và tên tệp. |

Feedback nhiều lần không tạo nhãn scam. Kết luận Admin được lưu riêng với P1 và có nhãn USER_REPORTED_NOT_GROUND_TRUTH. Quyền tham chiếu một tài liệu không tự bao gồm quyền lưu toàn văn, huấn luyện hoặc gửi provider. Mẫu hiếm vẫn cần rà tái nhận diện trước khi chia sẻ ngoài phiên.

## 3. Registry nguồn hiện hành và đích backend

Admin có thể thêm/sửa cấu hình nguồn, khai đơn vị phát hành, URL, tài phán, quyền dự kiến và ghi chú; chọn DRAFT/ACTIVE/PAUSED. URL được kiểm cấu trúc HTTP(S), không tự truy cập. “Đã đọc” chỉ ghi nhận tự khai; ACTIVE không có nghĩa nguồn đã được kiểm chứng.

Hai nguồn nền FTC và Investor.gov có phạm vi hướng dẫn phổ thông tại Hoa Kỳ. Chúng không xác minh pháp nhân hoặc giấy phép tại Việt Nam. Nguồn UBCKNN/NHNN từng được dự kiến phải có URL, nội dung và thời điểm cụ thể trước khi dùng; không tạo mã nguồn hay câu trích để lấp chỗ thiếu.

| Metadata backend đề xuất | Mục đích |
|---|---|
| source_id, publisher, canonical_url, title | Truy đúng tài liệu và chủ thể phát hành. |
| published_at, retrieved_at, revision_hash | Ghi bản thực sự đã đọc; không biết thì để null. |
| jurisdiction, language, coverage | Ngăn áp dụng vượt phạm vi. |
| rights_ref, allowed_use, provider_allowed | Tách tham chiếu, lưu bản sao, nghiên cứu và gửi ngoài. |
| reviewer, expires_at, status, retention | Quản lý hiệu lực và trách nhiệm. |

Prototype chưa xác minh tự động các trường backend này. Chỉnh registry không viết lại nguồn hướng dẫn đã ghim trong response cũ. Không có crawler, RSS worker hay lịch thu thập mạng; chỉ thêm sau khi có quyền, cursor/retry và log thực.

## 4. Quét fixture, biên tập và regression

“Quét fixture” đọc hai tình huống do người thiết kế viết, gắn source_id được chọn để thử ingest. Chúng không phải trích dẫn hoặc dữ liệu crawl từ URL đó. Lần quét lặp kiểm chữ ký cục bộ và báo trùng; đây chưa là dedup ngữ nghĩa.

Candidate có title, summary, condition, rule_ids, source_id, positive_example, negative_example, revision và regression_report. Candidate tạo từ ca User chỉ lấy tổ hợp mã luật và mô tả tổng quát; người biên tập bổ sung ví dụ riêng. PUBLISHED không làm quy tắc M0 hoặc model tự học.

Regression gọi evaluator M0 cục bộ cho ví dụ dương và phản ví dụ. Tám kiểm tra gồm metadata, nguồn ACTIVE, có mã luật, hai ví dụ khác nhau, hai đầu vào qua gate, dương kích hoạt mọi luật mục tiêu và phản ví dụ không kích hoạt chúng. PASS chỉ chứng minh hai ví dụ đã khai đáp ứng phép kiểm này, không chứng minh tính đúng của hướng dẫn hay quyền nguồn.

Fingerprint gắn báo cáo với điều kiện, ví dụ, source_id và rule_ids. Sửa nội dung liên quan vô hiệu báo cáo cũ. Bridge kiểm fingerprint nội dung trước publish; Admin chỉ mở duyệt/phát hành khi có report PASS hiện hành và nguồn ACTIVE. Thao tác biên tập, regression và lifecycle sinh audit trong tab.

## 5. Vòng đời hiện tại

| Trạng thái | Thao tác được minh họa | Giới hạn |
|---|---|---|
| PENDING_REVIEW | Biên tập, lưu, regression, duyệt hoặc từ chối. | Chưa dùng làm hướng dẫn runtime. |
| APPROVED | Khóa sửa; cho publish sau khi kiểm điều kiện. | Duyệt khác phát hành. |
| PUBLISHED | Ghi version/snapshot; có thể revoke. | Chưa có index, truy hồi hoặc deploy. |
| REJECTED | Không publish; có thể chỉnh và kiểm lại. | Trạng thái cục bộ, không nhãn dữ liệu. |
| REVOKED | Hiển thị đã rút; gói xem trước đánh dấu bị chặn. | Không hồi sinh bằng preview release cũ. |

Trong triển khai thật cần thêm PENDING_PRIVACY, phân tách người soạn/người duyệt và quyền theo tài khoản. Vai trò User/Admin hiện chỉ là hai không gian demo. Không suy đã có RBAC hay chữ ký audit bền vững từ nút duyệt.

Ví dụ thẻ về phí rút vốn phải phân biệt yêu cầu nộp thêm phí để rút khoản đầu tư với bảng phí chung hoặc bài báo cảnh báo. Một từ “phí” không đủ. Cách nói mới cần version ruleset/extractor và kiểm thử riêng; hành vi mới cần nhãn và đánh giá. Không để một đoạn nguồn hay câu trò chuyện tự thay policy.

## 6. Snapshot, thu hồi và rollback

Snapshot ghi phiên bản KB, các candidate đã publish, danh sách đã revoke và báo cáo regression. Ca phân tích giữ phiên bản tại thời điểm tạo. Overlay nói rõ candidate chưa tham gia retrieval; không tuyên bố ca cũ đã sử dụng một thẻ chỉ mới phát hành sau đó.

Rollback hiện là INACTIVE_PREVIEW: chọn gói cũ để so sánh/xuất, không chuyển pointer hoặc kích hoạt bundle. Thẻ đã revoke được đánh dấu BLOCKED_CURRENT_REVOCATION trong preview. Nguồn FTC/SEC nền độc lập với candidate; thu hồi candidate không đồng nghĩa nguồn chính thức đã bị thu hồi.

Đích backend cần release bất biến, manifest/hash, compatibility KB–Question Bank, kiểm referential integrity, index và chuyển pointer nguyên tử. Denylist thu hồi phải kiểm trước retrieval lẫn trước output, ưu tiên hơn pin/cache/rollback. Những cơ chế DB, index, cache và đồng thời này vẫn NOT_RUN.

## 7. Retrieval và đánh giá tương lai

HINT chỉ gợi câu hỏi khi thiếu fact; MATCH cần đủ điều kiện, không trúng ngoại lệ và nguồn còn hiệu lực; MISS nêu giới hạn. Cosine cao hoặc trùng từ khóa chưa chứng minh MATCH. KN_CACHE_HIT chỉ dành cho diễn giải tái sử dụng đã kiểm đúng facts, scope và version; không gọi mọi match là cache hit.

Đo MATCH precision, coverage, hit rate@k trên ca có đáp án và MISS trên ca không có đáp án; giữ evaluation khỏi KB. Kiểm sửa nguồn, hết quyền, expiry, thiếu câu hỏi, revoke giữa phiên và restore bundle. Không đánh giá cập nhật tri thức bằng việc P1 tăng.

Hiện đã có 16/16 kiểm tra module Admin, 32/32 kho vận hành và 9/9 bất biến độc lập; browser ghi nhận quét trùng, regression, approve/publish/revoke và overlay. Các kết quả này xác nhận workflow trình duyệt, không xác nhận retrieval quality hoặc backend. Các bộ còn lại và nguồn artifact được liệt kê đầy đủ ở tài liệu 11.

## 8. Tham chiếu và changelog

Tham chiếu: `ENG01_03_Core_Features_and_Protocol_v4.1.docx`; `ENG01_08_Agent_and_Orchestrator_v4.1.docx`; `ENG01_10_AgentOps_and_Evaluation_v4.1.docx`; `ENG01_11_Testing_and_Acceptance_v4.1.docx`; `prototype_src/admin.js`; `prototype_src/bridge.js`; `validation/VALIDATION_REPORT.md`.

V4.1 tách rõ registry/fixture/regression đang chạy khỏi retrieval đề xuất; mô tả trạng thái và snapshot thật của giao diện; ghi rollback preview và actual LLM=0; giữ yêu cầu provenance, quyền, phản ví dụ và thu hồi cho triển khai sau.
