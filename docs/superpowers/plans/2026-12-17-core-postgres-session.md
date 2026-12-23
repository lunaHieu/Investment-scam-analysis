# CORE 021 — Lưu phiên và tiếp tục xử lý qua HTTP — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Chỉ thực thi sau khi chủ dự án duyệt block. Nếu công cụ không có skill, giữ nguyên checklist và các cổng kiểm chứng, không cài thêm công cụ.

**Goal:** Lưu/khôi phục phiên CORE v0.3 bằng PostgreSQL và chạy xuyên suốt qua HTTP nội bộ có kiểm quyền, an toàn khi restart, gửi lặp hoặc nhiều worker.

**Architecture:** Giữ domain quyết định và điều phối CORE 020; thêm service giao dịch và store qua ports application. Snapshot dữ liệu có version và nhật ký chuyển bước dùng lại cấu trúc trace hiện có. Không serialize object phiên, khóa, provider hay callback. Route thử nội bộ tắt mặc định, không đổi response công khai đang dùng.

**Tech Stack:** Python/FastAPI, SQLAlchemy/psycopg, PostgreSQL 17 + pgvector hiện có, Alembic và pytest theo lock của repo. Không dependency mới.

**Spec:** specs/020-core-routing/spec.md; specs/020-core-routing/acceptance-and-next.md; docs/rulebase/v0.3/07-routing.md; reports/CORE_020_BENIGN_ACCEPTANCE.md; AGENTS.md và constitution. Khi được duyệt tạo specs/021-core-session-persistence/{spec,plan,tasks}.md trước implementation.

**Trạng thái:** Chủ dự án đã duyệt toàn block. Đã bàn giao thử nghiệm nội bộ, mã kiểm bfc7b5b; xem [báo cáo](../../../reports/CORE_021_ACCEPTANCE.md). Mặc định vận hành giữ nguyên.

## Hiện trạng và lý do chọn

CORE 020 A–E đã được triển khai và kiểm ngoại tuyến. Mốc bàn giao gần nhất a7cab86, mã kiểm 1b2e062; sau merge dataset HEAD tại lúc soạn là 18347c7. Các số test cũ là bằng chứng lịch sử, không thay việc kiểm lại khi thực thi.

CoreSession tại src/eng01/application/core_routing.py lưu revision, fact_version, lượt hỏi, pending_question, idempotency_store, actions, trace và kết quả trong RAM, dùng RLock. ScenarioSession thêm phần T/nhóm luật ngoại tuyến tại application/core_scenario_session.py; bootstrap hiện không tạo phiên này. Kiểm khóa trong một tiến trình chưa xác nhận an toàn giao dịch DB hoặc nhiều worker.

Dự án đã có cơ chế chủ hồ sơ/token, assessment, lịch sử và phiên xác minh. Tái dùng auth, transaction và TTL khi phù hợp; không coi luồng xác minh cũ và CORE v0.3 là cùng state machine để ép dùng chung bảng/hợp đồng.

## Phạm vi cần chủ dự án duyệt

- Tạo migration bổ sung, không sửa migration cũ; lưu phiên/snapshot/chuyển bước CORE với ràng buộc chủ, phiên bản và idempotency.
- Thêm route thử HTTP nội bộ có xác thực, tắt mặc định; DTO có version riêng nếu cần, không nới schema public cũ. Không expose service ra Internet.
- Tạo database kiểm thử riêng để chạy integration, cho phép fixture tạo/xóa dữ liệu và database tạm do chính bộ kiểm tạo. Không reset/drop database hiện có hoặc dữ liệu người dùng.
- Viết harness chạy luồng có đầu vào, bổ sung/sửa dữ kiện và đọc kết quả; không thêm màn hình FE.
- ML thật thuộc Anti. CORE chỉ kiểm nhánh ML tắt và các provider giả lập trong tests/harness. Không tải model hoặc train ở block này.
- Giữ chín luật FIN/URL vận hành tắt. Đường thử dùng cấu hình test-only có version, không cấp quyền bật luật hoặc phát hành chất lượng.

## Ràng buộc chung

- Không thêm luật, tổ hợp, cách cộng điểm hoặc đổi policy; không mở rộng KN, Agent LLM, T sandbox ngân hàng hoặc dữ liệu kênh thật.
- Một kết quả hồ sơ, các khoản độc lập. Thiếu/lỗi khác tắt theo cấu hình; lời khai không thành xác minh độc lập.
- Tối đa ba lượt hỏi theo phiên gốc, kể cả sau restart hoặc tạo revision. Gửi lặp không trừ thêm lượt.
- Hết TTL hoặc mất quyền không được phục hồi từ cache, replay, snapshot hay idempotency receipt. Đọc lại không gia hạn TTL.
- Không đưa raw text, URL, câu trả lời, credential hoặc định danh vào log/metric. Dữ liệu cần lưu có scope, quyền và vòng đời rõ.
- Không pickle CoreSession hoặc lưu RLock/provider. Dùng snapshot dữ liệu có schema/version và dependency versions; không giữ transaction DB trong lúc chờ provider.
- CORE và ML không sửa cùng checkout đồng thời. Chốt quyền sở hữu checkout khi bắt đầu; không ghi đè công việc Anti hoặc gom phần ML vào commit CORE.
- Commit nhỏ theo khối; chưa push, merge, mở route mặc định hoặc đổi policy vận hành.

## Review focus

1. Hai kết nối DB cùng trả lời một câu hoặc sửa cùng revision: chỉ một thay đổi hợp lệ được ghi.
2. Gửi lại yêu cầu sau restart: đúng receipt/kết quả trước đó, không chạy lại và không tăng lượt.
3. Provider trả muộn khi người dùng đã sửa dữ kiện: kết quả cũ không ghi đè snapshot mới.
4. Chủ khác, token không còn quyền hoặc TTL vừa hết: không rò dữ kiện qua read/write/replay.
5. Hai khoản có cùng câu/chủ/người nhận: bằng chứng và kết quả không chảy sang khoản còn lại.

Mỗi điểm phải có integration test PostgreSQL và kiểm qua HTTP ở đường có thể quan sát được.

## Các đầu việc trong một block

### 1. Khóa hành vi và đặc tả persistence

- [ ] Đối chiếu HEAD, HANDOFF, diff và hai phiên CoreSession/ScenarioSession; ghi rõ phần nào cần persist, phần nào tính lại và dependency nào phải pin.
- [ ] Tạo spec/plan/tasks 021 và bảng ánh xạ từ trạng thái trong RAM sang snapshot, command receipt và trace. Chọn mô hình lưu tối thiểu đủ restore/replay; không dựng hạ tầng event sourcing tổng quát.
- [ ] Khóa bộ đối chứng mới và kỳ vọng trước chạy, gồm restart, hai chủ, nhiều khoản, hết hạn, idempotency, cạnh tranh, rollback và kết quả trễ.
- [ ] So sánh đầu ra với baseline CORE 020 trên cùng cấu hình và provider outputs; bỏ qua riêng các trường kỹ thuật không xác định như ID/thời điểm theo quy tắc ghi trước.

Tệp chính: specs/021-core-session-persistence/, tests/fixtures/core_session_v1/.
Đạt khi mọi bất biến/ràng buộc trên có ca kiểm và nơi chịu trách nhiệm, không thay thuật toán quyết định.

### 2. Snapshot và store PostgreSQL

- [ ] Thêm port lưu phiên do application sở hữu, adapter tại infrastructure, migration mới dưới vị trí Alembic hiện có. Tái dùng transaction/auth/TTL hiện có nếu semantics phù hợp.
- [ ] Lưu trạng thái đủ phục hồi pending question, quota, dữ kiện, kết quả/khuyến nghị và các version; validate schema/hash khi nạp. Không âm thầm thay luật/config của phiên cũ.
- [ ] Ràng buộc revision/idempotency bằng giao dịch DB. Khóa hoặc compare-and-swap phải có bằng chứng qua hai kết nối độc lập, không chỉ RLock.
- [ ] Commit snapshot, receipt, trace và kết quả nhất quán; lỗi giữa chừng rollback toàn bộ. Side effect/provider result phải có scope, request identity và kiểm phiên bản trước áp dụng.
- [ ] Kiểm migration nâng cấp và rollback trên DB thử riêng; rollback không dùng trên dữ liệu thật.

Tệp dự kiến: application/core_session_service.py, application/core_session_ports.py, infrastructure/core_session_store.py, migration mới; tái dùng hoặc thêm codec dữ liệu tối thiểu khi cần.
Đạt khi restore trong tiến trình mới giữ nguyên trạng thái nghiệp vụ và không mở lại phiên đã đóng/hết hạn.

### 3. HTTP nội bộ và quyền chủ hồ sơ

- [ ] Chốt route/DTO có version cho tạo phiên từ hồ sơ được phép, đọc trạng thái, bổ sung/sửa đầu vào và trả lời câu đang chờ. Các thao tác không dùng thì không tạo endpoint.
- [ ] Nối service mới qua composition root opt-in; mặc định route thử tắt/không đăng ký. Không đổi endpoint legacy hoặc cho client truyền risk score.
- [ ] Kiểm quyền tại từng thao tác, cả replay; validate expected_revision và idempotency payload. Không dùng owner_id do client khai làm bằng chứng quyền.
- [ ] HTTP trả mã lỗi/reason ổn định, không phản chiếu input hoặc exception nội bộ. Không lộ sự tồn tại hồ sơ của chủ khác.
- [ ] Lưu và trả provenance/offset từ nguồn gốc, không tự dịch offset hoặc ghép các nguồn làm mất định danh.

Tệp dự kiến: contracts/core_session.py nếu cần DTO riêng, interfaces/http/core_session.py, test API.
Đạt khi thực hiện được chuỗi tạo → xem kết quả tạm → trả lời/sửa dữ kiện → xem phiên bản mới qua HTTP thật với store PostgreSQL.

### 4. Giữ đúng semantics CORE 020

- [ ] MEDIUM + ML tắt rõ theo config đi Agent, NOT_RUN/DISABLED_BY_CONFIG, không có ML/Fusion score hoặc lời khẳng định model đã chạy.
- [ ] HIGH qua Agent; LOW chỉ kết thúc sớm khi đạt L; thiếu quyền chốt giữ trạng thái tương ứng. Không đổi semantics lỗi thành phần.
- [ ] Phản hồi cuối vẫn được xét; retry không tăng lượt; sửa dữ kiện quyết định đi lại tuyến cần thiết; bổ sung ngữ cảnh không tự hạ mức bằng lời khai.
- [ ] Khôi phục đúng khuyến nghị còn hiệu lực, câu chờ và snapshot. Không dùng cache/provider result khác khoản, revision hoặc phiên bản.
- [ ] Lưu trace đủ phát lại tại các ranh giới trước/sau restart. Bản ghi giả lập phải ghi đúng loại, không coi bank mock hoặc nguồn định danh là xác minh ngân hàng.

Đạt khi kết quả nghiệp vụ trước/sau persistence khớp baseline trên cả CoreSession và phạm vi ScenarioSession được dùng trong đường thử.

### 5. Kiểm tích hợp, sửa tận gốc và bàn giao

- [ ] Chạy kiểm unit/contract trước, integration trên PostgreSQL thật, HTTP, replay CORE và toàn bộ tests không integration cùng architecture guard.
- [ ] Tiêm lỗi ở các ranh giới ghi snapshot/receipt/trace để chứng minh atomicity. Thử restart bằng instance/tiến trình mới không còn state/cache cũ.
- [ ] Chạy cạnh tranh bằng hai connection/session DB độc lập: cùng key/cùng payload, cùng key/khác payload, hai key cùng revision, read/write sát TTL và kết quả provider trễ.
- [ ] Khi có lỗi, sửa trên dev và đưa hồi quy; khóa ca xác nhận mới cho nguyên nhân cùng họ. Không chỉnh nhãn kỳ vọng đã khóa để đạt.
- [ ] Kiểm lại source đã commit, ghi lệnh/exit code/DB phiên bản và commit. Không lấy kết quả working tree có thay đổi ngoài Git thay kết quả commit.
- [ ] Báo một lần, liệt kê mọi ca còn lệch và nguyên nhân, migration/config mới, đường chạy thử/rollback, giới hạn và cổng phát hành còn thiếu. Cập nhật backlog bằng minh chứng, không đóng toàn bộ CAS-05/CAS-06/BE-10 nếu còn phạm vi chưa làm.

Báo cáo dự kiến reports/CORE_021_ACCEPTANCE.md và kết quả máy đọc, cùng HANDOFF. Đánh dấu rõ chỉ demo opt-in, chưa phải quyền phát hành hoặc chất lượng trên dữ liệu thực.

## Tiêu chí nghiệm thu đề nghị

| Mã | Bắt buộc đạt |
| --- | --- |
| K1 | Một luồng hồ sơ qua HTTP nội bộ, lưu PostgreSQL, restart ứng dụng rồi tiếp tục đúng câu chờ, version, lượt hỏi, trace và kết quả |
| K2 | Không ca đối chứng trọng yếu nào chốt sai mức/trạng thái do persistence, ghép nhầm khoản/chủ hoặc nâng lời khai thành bằng chứng độc lập |
| K3 | Retry cùng nội dung sau restart không tạo assessment/receipt/lượt hỏi phụ; key dùng lại với nội dung khác bị từ chối |
| K4 | Hai writer cùng revision chỉ một chuyển bước thắng; kết quả cũ không ghi đè và lỗi ghi rollback nhất quán |
| K5 | Quyền và TTL được kiểm trên read/write/replay; không gia hạn do GET hoặc phục hồi dữ liệu hết hạn qua cache/snapshot |
| K6 | Nhánh ML tắt/lỗi, HIGH qua Agent, LOW đủ L và tối đa ba lượt giữ đúng như CORE 020 |
| K7 | Unit/contract, PostgreSQL integration, HTTP, CORE replay và architecture guard đạt trên commit bàn giao; migration được kiểm trên DB riêng |
| K8 | Mặc định vận hành không đổi, không bật luật/ML thật; có hướng dẫn thử opt-in, rollback và báo cáo từng giới hạn còn lại |

Không quy đổi test phần mềm thành precision/recall kênh thật. Chất lượng nhãn/rule, dữ liệu thực, calibration ML và ngưỡng phát hành vẫn có cổng nghiệm thu riêng.

## Phần để sau

- FE hiển thị timeline/kết quả CORE v0.3: sau khi contract phiên được nghiệm thu.
- Ghép model thật: sau bàn giao Anti, kiểm artifact/calibrator và duyệt policy tích hợp.
- Agent LLM/live registry, nguồn bank thực và mở rộng mẫu kênh thật: chỉ mở khi có nhu cầu và quyền tương ứng.
- Bật luật hoặc thay quyết định vận hành: cần đủ điều kiện chất lượng, không nằm trong duyệt block này.

## Change Ledger của lượt lập kế hoạch

Tại thời điểm lập kế hoạch chỉ tạo tài liệu và HANDOFF. Khi thực thi đã bổ sung spec021, source, migration, API opt-in, kiểm thử và báo cáo theo phê duyệt; backlog cập nhật bằng minh chứng, không bật runtime.
