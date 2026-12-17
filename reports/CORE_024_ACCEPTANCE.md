# CORE 024 — KN tham chiếu tách khỏi xác minh vụ việc

Hoàn thành block nội bộ trên `core-024-agent-knowledge`, base `def8fb0`, commit kiểm `002c9e2`. [Kết quả máy đọc](CORE_024_RESULTS.json), [phạm vi](../specs/024-agent-knowledge/spec.md). Luật, ML thật và CORE API vẫn tắt mặc định; không push/merge.

## Đường đã nối và ranh giới quyết định

Context Agent gọi AgentKnowledgeService qua retriever fusion hiện có khi ngữ cảnh còn thiếu/mâu thuẫn và có chủ đề phù hợp. Truy vấn hiện hỗ trợ một câu hỏi chung về nghĩa vụ thông tin/công bố chi phí giao dịch từ xa, lấy từ cấu trúc tín hiệu; không gửi tên khoản, tài khoản, URL hay tin người dùng vào KN. Đây là giới hạn triển khai chủ động, không phải Agent/KN hiểu tự do mọi chủ đề.

Kết quả nằm ở `TargetResult.reference_context`: REFERENCE_ONLY, NOT_CASE_VERIFICATION, target/snapshot, trạng thái, query code, ngày tra cứu, release, citations và các vế được hỗ trợ. Nó không vào CaseInput.sources, danh sách EvidenceRef của vụ việc hay KnPort.verify. UI có mục “Căn cứ tham chiếu” riêng, ghi rõ chưa xác định áp dụng cho khoản đó và không phải bằng chứng xác minh vụ việc.

| Tình huống | Hành vi |
| --- | --- |
| FOUND / PARTIAL | Hiện đoạn tham chiếu cùng văn bản/điều/ngày/nguồn; PARTIAL giữ cảnh báo thiếu vế |
| EMPTY | Nói rõ KN hiện có chưa trả căn cứ phù hợp, không suy hồ sơ an toàn |
| UNAVAILABLE / NOT_CONFIGURED | Hiển thị lỗi/thiếu cấu hình tham chiếu, giữ kết quả kiểm ngữ cảnh |
| NOT_NEEDED | Không truy xuất khi context đã đủ hoặc không có chủ đề phù hợp |
| Tìm thấy luật nhưng thiếu nguồn hoặc có mâu thuẫn | Giữ câu hỏi/INCONCLUSIVE, không lấp missing facts, không hạ mức hay đổi cổng D |
| C09 cần xác minh độc lập nhưng thiếu KnPort | Vẫn UNAVAILABLE; KN tham chiếu không thay cổng xác minh |
| UNKNOWN cùng snapshot | Tái dùng tham chiếu đã lưu đúng khoản/query/snapshot, không query lại |
| Nhiều khoản cùng câu hỏi chung | Tối đa một lookup trong một lần xử lý; metadata vẫn bind riêng từng khoản |
| Lỗi lookup ở nhiều khoản | Dùng trạng thái lỗi chung trong lần xử lý; chỉ thử lại khi có command đánh giá tiếp, READ không truy xuất |
| Dữ kiện khoản A đổi | Không giữ reference snapshot cũ của khoản B; bỏ metadata tham chiếu cũ, không sửa risk/gates của B |

Ngày `as_of` là ngày đánh giá theo múi giờ Việt Nam, không phải thời điểm vụ việc được suy ra. Citation không được có ngày bắt đầu hiệu lực sau as_of; điều này không chứng nhận mọi điều kiện áp dụng pháp luật cho khoản đang xét. Chỉ nhận release `kn-uts-vlc-v1`.

## Persistence, trace và tương thích

Metadata đi cùng receipt/checkpoint sẵn có, không migration hay bảng mới. Trace REFERENCE_LOOKUP tách khỏi CONTEXT_REVIEW, có phiên bản KN và số lookup; evidence_ids của event tham chiếu để trống, không biến citation thành chứng cứ hồ sơ.

Factory `core-context-kn-1` pin phiên bản mới. Hai factory cũ context/absent-Agent vẫn được restore khi config khớp đúng; không nâng cấp ngầm hồ sơ cũ. READ/timeline/replay không gọi KN. Xóa/hết hạn/quyền sở hữu vẫn theo CORE021; không kéo dài TTL. Rollback về phần mềm cũ không bảo đảm đọc phiên mới, sẽ fail closed.

Schema mới sinh từ Python tại [CoreReferenceContext.schema.json](../contracts/CoreReferenceContext.schema.json). Thay đổi description422 “Unprocessable Content” trong OpenAPI là kết quả generator/framework đang có, không thay mã lỗi hay nghiệp vụ API. Không đổi dependency/lockfile.

## Review và sửa lỗi

Review độc lập tại `bee54f6`:
1. Important: live adapter kiểm identity nhưng decode checkpoint/replay chưa bind target/snapshot/release. Nay validator TargetResult/CaseRoutingResult và release literal kiểm tại decode.
2. Important: citations không được vế hỏi nào hỗ trợ vẫn có thể hiện PARTIAL. Nay bắt toàn bộ citation có liên kết; vế NO_CANDIDATE_RETURNED không được mang citation IDs. Backend từ chối metadata sai dưới dạng optional UNAVAILABLE, frontend cũng từ chối.
3. Minor được người triển khai nâng thành Important: as_of tương lai trong dữ liệu lưu/nhận có thể làm citation chưa hiệu lực trông hợp lệ. Nay kiểm ở biên application trước ghi/restore/replay và frontend, giữ ngày lịch sử.

Cả ba sửa trong `002c9e2`, có14 kiểm thử Python thất bại trước sửa rồi đạt, cùng mutation test frontend. Không có lần review độc lập thứ hai; toàn bộ kiểm sau sửa là của người triển khai.

## Kiểm trên commit

Export `git archive 002c9e2`, chạy PYTHONPATH từ export; log riêng tại `reports/local/core024/committed-002c9e2/`.

| Kiểm | Kết quả |
| --- | --- |
| Python không tích hợp | 1766 passed,4 skipped,100 deselected;2 warning ML cũ |
| PostgreSQL/HTTP toàn bộ | 100 passed,1770 deselected |
| Kiểm unit mới CORE024 | 43 passed, gồm12 đối chứng khóa và14 ca lỗi review |
| Frontend | 15 test; typecheck/build đạt |
| Browser | U01–U13 + citation/evidence ID collision và HTML escaping đạt;3 luồng cũ đạt |
| Browser thật | Scripted legacy, Context Agent, Context Agent + fusion/KN thật đều đạt qua Chrome/Vite/FastAPI/PostgreSQL |
| Architecture / CORE020 | PASS /4 prefix giữ kết quả |

DB riêng PostgreSQL17.12/pgvector1.0.0, migration0013 hiện có; runner tự dọn container riêng, không sửa database đang dùng. Browser mới xác nhận tham chiếu nằm ngoài evidence vụ việc, giữ thiếu dữ kiện, cùng retry sau cắt phản hồi200, không ghi trùng và resume đúng phiên.

[12 ca synthetic đã khóa](../tests/fixtures/core_reference_v1/locked.json) tại `30a7e17`:12/12 khớp, không sửa nhãn sau chạy. Gồm đủ/thiếu vế, không tìm thấy/lỗi, sai release/ngày/URL/locator và nội dung tài liệu cố ra lệnh hạ rủi ro. Đây là kiểm contract/phần mềm, không đo độ chính xác pháp lý hay độ phù hợp tự nhiên.

Bộ32 câu KN đã khóa trước đó chạy lại qua fusion/SQLAlchemy/psycopg:24/24 câu có đáp án đủ căn cứ,18/18 câu liên văn bản đủ,8/8 câu không có căn cứ được nhận ra,0 citation ngoài kết quả truy xuất; không có ca lệch. Không chỉnh thuật toán/corpus retrieval trong block này.

Hai điều chỉnh bộ điều khiển kiểm được ghi riêng: evaluator trả dict kết quả chứa metrics32, không phải list32; browser variant KN phải kiểm phiên bản mới `core-context-kn-1` thay vì version Agent cũ. Không nới tiêu chí hay giả provider để lấy PASS.

**Ca còn lệch: không còn trong các bộ chạy của CORE024.** K11 của CORE023 vẫn giữ nguyên đính chính và kỳ vọng gốc trong bộ cũ; block này không sửa nhãn đó.

## Giới hạn và các phần chưa chứng nhận

- Chỉ chủ đề tham chiếu chung về phí/thông tin từ xa hiện được nối tự động; chưa có lựa chọn nhiều chủ đề, xét loại sản phẩm hay kết luận áp dụng pháp luật cho vụ việc.
- Không xác minh cá nhân, giấy phép, ngân hàng hay giao dịch thật; không dùng dữ liệu mô phỏng thay chứng cứ xác minh. Không hạ rủi ro từ kết quả retrieval hoặc lời khai.
- Reviewer tự chạy29 Python,6 codec frontend/typecheck/architecture; không tự chạy PostgreSQL/browser/full export. Các kết quả toàn bộ trên đây do người triển khai thực hiện trên commit sau sửa.
- Chưa kiểm tải/SLA, mọi tổ hợp latency/concurrency/provider bên ngoài hoặc tính đúng một lần của lời gọi trả phí. Lookup dùng statement timeout5s có sẵn; cache chỉ giảm query, không phải chứng nhận vận hành.
- Link cho phép HTTP(S), chặn scheme/credential không an toàn nhưng chưa có allowlist host. Chỉ hiển thị nguồn trong corpus, không fetch link phía server; không gọi đây là chống mọi SSRF hay chứng nhận mọi website.
- Bốn skip phụ thuộc dữ liệu/artifact ML; không train hay chạy model thật để lấp skip. Chưa phát hành public hay chứng nhận độ chính xác trên kênh thật.

## Change Ledger

| Tệp | Symbol | Lý do |
| --- | --- | --- |
| contracts/core_reference.py; shadow_routing.py | CoreReferenceContext; identity validators | Metadata tham chiếu tách riêng, coverage/release/target/snapshot hợp lệ |
| application/core_reference_agent.py | ReferenceContextAgent, reference_service | Enrich qua KN, query không chứa dữ liệu hồ sơ, skip/reuse/cache |
| application/core_routing.py; core_session_service.py | AgentOutput, _finish, _restore | Gắn reference/trace, bỏ stale metadata, kiểm ngày khi decode |
| bootstrap.py | create_application | Nối KN hiện có trong cờ CORE opt-in, giữ ML tắt |
| frontend/src/core-api.ts; CoreTimeline.tsx | checkReference, reference section | Codec chặt, UI tách evidence/căn cứ, link và text an toàn |
| tests/test_core_024*; browser tests | Unit/PG/32queries/browser | Chứng minh ranh giới và hồi quy |
| export_contracts.py; contracts/CoreReferenceContext.schema.json | Generator/schema | Schema nguồn Python |
| specs/024; backlog; HANDOFF | Trạng thái/phạm vi | Minh chứng và phần còn mở |

Commit nhỏ: `e56ad79` adapter/DTO; `dbdf932` UI/schema; `30a7e17` khóa đối chứng; `bee54f6` PG/browser/cache; `ac30480` browser namespace; `002c9e2` sửa review.

Đề xuất block tiếp theo để duyệt: đánh giá chọn chủ đề và độ phù hợp của căn cứ KN trên tập tình huống mới nhiều khoản, trước khi mở rộng sang cấp phép/hiệu lực/phạm vi sản phẩm; giữ nguyên ranh giới tham chiếu và xác minh độc lập.
