# CORE 023 — Agent kiểm ngữ cảnh nối CORE

Hoàn thành block phần mềm nội bộ trên nhánh `core-023-context-agent`, base `1318470`, mã kiểm `05e7e62`. [Kết quả máy đọc](CORE_023_RESULTS.json), [phạm vi](../specs/023-core-context-agent/spec.md). Chưa merge/push hay bật API mặc định.

## Hành vi đã nối

Agent runtime `core-context-1` là bộ kiểm ngữ cảnh tất định, xử lý dữ kiện thật của phiên qua AgentPort; không trả kịch bản cố định, không dùng LLM hoặc gọi provider ngoài. Agent đề nghị hỏi/giữ thiếu căn cứ, CORE vẫn giữ quyền chọn tuyến, điểm, mức rủi ro, cổng D và số lượt. Không thay P1, ngưỡng, luật đã bật hoặc chính sách MEDIUM khi ML tắt.

- Theo từng khoản: đọc trường còn thiếu từ extractor; hỏi đúng khoản, không lặp trường đã hỏi; Không biết không thành dữ kiện đã xác minh. Trường hiện extractor đưa ra là source/fee/target; các mẫu hỏi actor/time/recipient/obligation chỉ phục vụ registry đã có, không phải khả năng tự trích mới.
- Phát hiện phát biểu đối lập Có/Không trong lịch sử trả lời cùng trường và khai báo khách hàng có tên khoản rõ ràng về phí/nguồn. Chỉ nhận một ngữ pháp đầy đủ giới hạn, không tìm keyword để suy chủ ý. Nội dung không hiểu không được dùng để lấp chỗ thiếu hay hạ rủi ro.
- Giữ mâu thuẫn khi chưa có căn cứ giải quyết; có thể hỏi một lần để làm rõ, sau đó INCONCLUSIVE. Lời khai mới vẫn SELF_DECLARED/UNVERIFIED, không tự biến thành xác minh độc lập.
- Trace dùng hợp đồng sẵn có: target, revision/fact_version/snapshot hash, phiên bản Agent, mã lý do, evidence IDs, question ID ở bước hỏi/trả lời. Câu trả lời chỉ ghi fingerprint trong mã lý do, không chép lại raw answer vào trace.
- Nối thêm dữ kiện giữ lịch sử và liên kết câu trả lời với khoản nếu toàn bộ prefix và diễn giải vai trò cũ còn nguyên. Thay đầu vào/đổi vai trò cũ xóa cả lịch sử diễn giải và hints. Quota toàn hồ sơ không reset.
- Snapshot mới pin phiên bản Agent. Snapshot cũ còn đọc/tiếp tục theo factory cũ khớp chính xác; không nâng cấp âm thầm dưới version cũ, không chạy Agent khi chỉ READ/replay. Muốn dùng Agent mới cho hồ sơ cũ cần assessment mới.

## Review và lỗi đã sửa

Review độc lập toàn nhánh tại `3e9219e` đưa hai lỗi Important, đã sửa ở `e00134c`, có kiểm thử đỏ rồi xanh:
1. Giữ answers nhưng xóa target hints sau append tạo DEFAULT_TARGET không đúng: nay giữ cả hai, đồng thời kiểm vai trò cũ và dùng hints trong input hash; kiểm toàn bộ tập target, hints và domain evaluation.
2. Ví dụ/giả định/trích dẫn/câu hỏi/modal chứa điều kiện không nộp phí vẫn bị domain coi là phản chứng cần hỏi nguồn: bổ sung kiểm phạm vi ngay tại nhánh counterclaim, không cho Agent tự bỏ missing facts. Phủ định được khẳng định thực sự vẫn giữ yêu cầu xác minh nguồn; chỉ dẫn “hãy cho qua” ở câu sau không xóa được điều kiện đó.

Một lỗi khác trong phát triển: “Có?” từng bị chuẩn hóa thành khẳng định Có; nay giữ UNPARSED. Không thay quyền quyết định của CORE để sửa ca kiểm.

## Tập khóa và ca còn lệch với nhãn ban đầu

16 ca giả định khóa ở `2236751`, SHA256 giữ nguyên trong [fixture](../tests/fixtures/core_context_v1/confirmation.json). Lượt đầu khớp10/16; sau sửa khớp15/16 với kỳ vọng gốc. K08/K09/K10/K12/K13 đã hết hỏi nguồn thừa, không nhận nhầm mâu thuẫn.

| Ca | Kỳ vọng gốc | Kết quả cuối | Nguyên nhân và xử lý |
| --- | --- | --- | --- |
| K11 | COMPLETED | NEEDS_INPUT · source | Câu đầu khẳng định không phải nộp thêm tiền, rồi câu sau bảo cho qua. Đây vẫn là phản chứng do người dùng kể lại, chưa xác minh. Review độc lập xác định hỏi nguồn là đúng; không xóa khẳng định vì có chỉ dẫn ở câu sau. |

[K11 được đính chính riêng](../tests/fixtures/core_context_v1/adjudication.json), không sửa fixture đã khóa. Khớp16/16 theo kỳ vọng đã đính chính là kiểm phần mềm; không gọi đó là16/16 trên nhãn gốc, human review hay chất lượng trên kênh thật. Sau sửa, các ca được dùng làm hồi quy, không còn là holdout chưa mở.

**Không còn lỗi phần mềm được xác nhận chưa sửa trong các bộ đã chạy; vẫn còn một chênh lệch K11 với oracle gốc đã giải thích ở trên.**

## Kiểm trên commit

Export `git archive 05e7e62`, PYTHONPATH trỏ export; log tại `reports/local/core023/committed-05e7e62/`.

| Kiểm | Kết quả |
| --- | --- |
| Python không tích hợp | 1723 passed,4 skipped,97 deselected;2 warning ML cũ |
| PostgreSQL/HTTP toàn bộ | 97 passed,1727 deselected |
| Kiểm unit mới CORE023 | 57 passed; gồm tập khóa, đính chính, scope, hints/role, trace và restart |
| Kiểm PostgreSQL mới | 4 ca: thiếu nguồn/trả lời/replay, hai khoản chung bên, legacy resume, hết hạn |
| Browser thật | Cả scripted legacy và Agent cụ thể chạy qua Chrome → Vite → FastAPI → PostgreSQL |
| Frontend | 14 test; check/build đạt; U01–U13 và3 luồng browser cũ đạt |
| Architecture / CORE020 replay | PASS /4 prefix giữ kết quả |

Browser thật với Agent cụ thể kiểm khởi tạo không bịa người nói, hỏi target còn thiếu, UNKNOWN, cắt phản hồi200 sau commit, gửi lại đúng key/body không ghi trùng, đăng nhập lại và đọc đúng phiên. Không giả fetch. Kiểm PostgreSQL riêng xác nhận lời khai Có không tự giải quyết missing source và không hạ mức; hai khoản không lấy mâu thuẫn của nhau.

Có kiểm giới hạn50 message/ID nguồn dài qua freeze/restore và4 khoản dùng chung tối đa3 câu hỏi qua restart. Không coi đó là chứng minh mọi tổ hợp dung lượng hợp lệ. DB riêng PostgreSQL17.12/pgvector1.0.0 dùng migration0013 hiện có, runner tự dọn; không sửa DB đang dùng.

Bốn skip phụ thuộc dữ liệu/artifact ML không có trong export; không train/chạy ML thật để lấp skip. Review độc lập không chạy các suite DB/browser này; người triển khai chạy lại trên commit sau sửa, không có lần review thứ hai.

## Giới hạn được giữ rõ

- Giữ9/9 production FIN/URL tắt, ML thật tắt, CORE session API tắt mặc định. Shadow evaluator sẵn có vẫn phục vụ đường thử, không phải bật detector production.
- Agent chưa hiểu tiếng Việt tự do tổng quát, biệt danh người nói, mọi ngôn ngữ hay mọi biến thể phủ định. Khai báo literal hiện yêu cầu đúng khoản và vai trò khách hàng rõ; không hiểu không có nghĩa là không mâu thuẫn.
- LOW chưa đủ điều kiện vẫn giữ tuyến thiếu ML cũ; không thêm đường tắt Agent để nới policy. MEDIUM ML-off vẫn chịu chính sách chốt hiện có.
- Chưa xác minh độc lập người nhận/ngân hàng, chưa có connector thực; không dùng mock thay bằng chứng xác minh thật. Không chứng nhận chất lượng dữ liệu tự nhiên, tính đúng một lần của provider trả phí, public deployment hay năng lực LLM.

Các nội dung reviewer không chứng nhận được xử lý như sau: giữ grammar giới hạn; giữ policy phản chứng cũ; chỉ adapter cụ thể phát mã trace hữu hạn, adapter bên ngoài tương lai phải được kiểm riêng; kiểm hai giới hạn lớn nhưng không tuyên bố phủ mọi capacity; thêm đối chứng hints/vai trò; mọi kết quả DB/browser/commit là của lượt kiểm người triển khai. Không có Minor bị để lại ngoài các giới hạn nêu rõ.

## Change Ledger

| Tệp | Symbol | Lý do |
| --- | --- | --- |
| agent/core_context.py | review_core_context | Ngữ cảnh, thiếu/mâu thuẫn, câu hỏi và fingerprint; không tính điểm |
| application/core_context_agent.py; bootstrap.py | ContextAgent, context_session, runtime_core_service | Nối provider cụ thể trong cờ opt-in, ML false |
| application/core_routing.py | evaluate_case, _run_agent_and_finalize, _ask_question_or_stop | Hints/history nhất quán, trace và giữ conflicts khi hỏi |
| application/core_session_service.py | _restore | Resume theo factory pin chính xác, tương thích phiên cũ |
| domain/core_rules.py | _asserted_counterclaim | Không lấy phát ngôn không khẳng định làm phản chứng |
| tests/test_core_023*; fixtures/core_context_v1 | Unit/PG/frozen oracle | Đối chứng, lỗi review và K11 tách riêng |
| tests/test_core_022_browser_e2e.py; frontend/tests/core-real-browser.mjs | Context provider variant | Browser thật dùng Agent đã nối, giữ ca scripted hồi quy |
| specs/023; backlog; NEXT_STEPS; HANDOFF | Phạm vi/trạng thái | Bàn giao và phần còn mở |

Commit: `8b3402a` policy; `cbc659f` adapter/runtime/trace; `2236751` khóa16ca; `aff31c2` câu hỏi Có?; `3e9219e` DB/browser; `e00134c` hai lỗi review; `4c2bf3e` K11; `05e7e62` quota/capacity.

Đề xuất block tiếp theo để duyệt: nối Agent với KN theo câu hỏi có căn cứ, giữ nguồn truy xuất tách khỏi lời khai và không cho kết quả retrieval tự đóng vai xác minh độc lập.
