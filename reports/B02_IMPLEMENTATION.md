# B02 — Rulebase v0.3 / CORE runtime nội bộ
18/12/2026 · **SOFTWARE_VERIFIED_AWAITING_OWNER_REVIEW** · source `aef8331`, branch `delivery-b02-scenario-runtime`. Chưa phải nghiệm thu chất lượng hay quyền bật production.

## Kết quả
Đã nối evaluator 38 định nghĩa/10 tổ hợp vào ScenarioSession, Agent ngữ cảnh/KN tham chiếu và API/SQLAlchemy/psycopg/PostgreSQL hiện có bằng factory nội bộ có release/profile pin. Không thay bootstrap, frontend, migration, dependency hoặc source Anti. [Ma trận năng lực](../docs/rulebase/v0.3/B02_CAPABILITY_MATRIX.md), [cách dùng/giới hạn](../docs/rulebase/v0.3/B02_RUNTIME.md), [kết quả máy đọc](B02_IMPLEMENTATION.json).

T mock tính từ bản ghi tài khoản/lịch sử/yêu cầu/tham chiếu giả định; không có kết nối ngân hàng. SIMULATED không trở thành xác minh độc lập. Giữ điểm max theo đường chứng minh, evidence vị trí gốc, UNKNOWN và ngữ cảnh thiếu. Metadata nội bộ đi cùng timeline/restart/replay; hợp đồng P1/P2 không đổi.

## Kiểm trên source đã commit
Xuất `git archive aef8331850e6f2602d1027eb0a4ca1c7f1c9c43b` vào thư mục riêng trên E, chạy từ source đã xuất với `PYTHONPATH=src`; dùng interpreter và node_modules đã có (junction), không cài gói.

| Kiểm | Kết quả |
| --- | --- |
| pytest không integration | 3.770 PASS, 4 SKIP, 131 deselected |
| Toàn bộ PostgreSQL integration | 131 PASS, 3.774 deselected |
| DB thật riêng | PostgreSQL 17.12 / pgvector 1.0.0 / migration 0013_core_sessions |
| Architecture | PASS |
| TypeScript | check PASS, 15 unit PASS |
| Xác nhận mới trước/sau sửa review | 32/32 và 16/16; có lock riêng |

131 integration bao gồm 31 ca B02 mới và 100 ca cũ, các luồng browser CORE scripted/context/reference. Chạy trên container/DB riêng, dọn đúng container của runner; DB người dùng giữ nguyên. Bằng chứng riêng: `reports/local/delivery-b02/committed-aef8331/`.

Bốn SKIP: ba ca inference M1 không có trained bundle, một ca Kaggle chưa có processed dataset; không tính PASS. Hai FutureWarning sklearn cũ về C/average từ kiểm đơn vị MLOps; không train model thật trong block.

## Kiểm độ rộng trung thực
Bộ đầu có 114 ô seed theo loại, nhưng 107 cặp rule/seed duy nhất (bảy CTX dùng cùng nội dung cho positive/missing). 912 lượt biến đổi ban đầu chỉ có **673 cặp rule/đầu vào thực tế khác nhau**, 10–23/định nghĩa. Đã giữ nguyên bộ cũ và thêm kiểm dịch thời gian nhất quán: tổng 1.824 lượt, **1.521 cặp khác nhau**, 26–47/định nghĩa; mỗi nhóm positive/exclusion/missing có 12–16 đầu vào khác nhau.

Các bản dịch thời gian là kiểm tính bất biến về thời điểm và thứ tự, không phải thêm 912 cách diễn đạt hoặc tin nhắn thực độc lập. CTX MATCHED là có câu cần hỏi, không phải kết luận gian lận. Mẫu thiếu nguồn hợp lệ giữ UNKNOWN/NOT_CONFIGURED/UNAVAILABLE, không dựng ca dương giả để đủ số. Kiểm uniqueness chụp đúng đối số truyền vào evaluator, gồm raw T và request ID.

Lock gốc/32 xác nhận và 16 xác nhận sau review có trước lần chạy tương ứng. Supplement gặp lỗi tạo manifest/escape ở harness; diễn biến được ghi nguyên trong supplement_lock.json. Không sửa gold gốc; không gọi supplement là holdout ngôn ngữ độc lập.

## Review và từng nhóm lỗi
Review độc lập một lần trên b4345f5: 0 Critical, 10 Important, 2 Minor. Bảng dưới là xử lý của executor, đã kiểm lại; không tuyên bố có lượt review độc lập thứ hai.

| Phát hiện | Nguyên nhân và sửa | Ca bảo vệ |
| --- | --- | --- |
| 1. C09 từ tài khoản phủ định/trích dẫn/người khác/ví dụ | Recipient từng lấy cả message; chỉ liên kết clause được khẳng định trong đúng scope, giữ phản chứng toàn đoạn rõ ràng | 6 đối chứng scope; CF03–08/15 |
| 2. Khác currency hoặc amount mơ hồ vẫn ghép T | Amount None từng bỏ qua cả currency; tách kiểm và chặn số chưa phân giải | 3 amount controls; CF09–12 |
| 3. Aside công ty nuốt khoản khác | Ngữ pháp tên công ty quá rộng; không cho chứa marker khoản/hành động | company-aside control; CF13/14 |
| 4. C09 dừng trước Agent khi verify lỗi | Early return cũ; profile B02 vẫn rà ngữ cảnh, hỏi nếu có thể, giữ FAIL/provisional | C09 Agent/gap test; legacy profiles vẫn nguyên |
| 5. AB path nâng USER_REPORTED thành USER_PROVIDED | Provenance hằng; lấy từ nguồn thật | reported-source control |
| 6. T04 locator gồm nguồn tương lai/thu hồi | Ghi mọi nguồn allowed; chỉ ghi nguồn eligible/matched tại as_of | future/revoked locator control |
| 7. Mock request sai kiểu gây exception | Thiếu semantic validation; cô lập bundle T không dùng được, text tiếp tục | recipient None/list, amount/time sai |
| 8. Replay/restore nhận provenance/locator/owner bị đổi | Chỉ so release/hash; pin owner và digest từng receipt/current result, giữ replay lịch sử | 4 tamper controls + historical replay |
| 9. Sửa owner/routing live vẫn dùng mock cũ | Context chỉ kiểm suffix; pin đầy đủ case/owner/routing | owner + ML flag mutation controls |
| 10. Đếm biến thể trùng như ca độc lập | Biến đổi không áp dụng mọi seed; audit actual inputs, bổ sung invariant và báo số thật | distinct-input audit |
| Minor: transient cache sau answer bị từ chối | Giữ lại observation của input đã nhận | rejected-answer/UNKNOWN regression |
| Minor: parity bỏ qua findings/evidence | So cả findings, provenance và locator qua HTTP/PG | 30 scenario parity controls |
| Bổ sung: tài khoản ở câu sau thiếu evidence | Gắn forward recipient nhưng chưa mang span | forward-recipient-evidence RED→GREEN |

Lần RED review đầu: 21 FAIL, 3 PASS. Không nới assertion cũ để qua. Hồi quy đầu lộ 6 khác biệt của legacy KN fail-fast; đã giới hạn luồng hỏi sau lỗi vào B02 bằng hook, giữ nguyên kỳ vọng cũ. Fixture text-retention được chỉnh về directive FIN04 đã hỗ trợ vì dạng tự chèn amount chưa thuộc ngữ pháp đó, vẫn giữ kỳ vọng score30. Một fixture C06 được tách nguồn để kiểm70 riêng vì raw cũ đồng thời thỏa C09=90; tổ hợp cũ được giữ thành ca max90.

**Không còn ca lệch so với kỳ vọng trong các tập đã chạy.** Điều này không chứng minh không còn lỗi trên lời nói tự do ngoài tập.

## Phần chưa đủ / phải làm sau
- Chưa có natural-channel cohort đủ quyền/cỡ mẫu: FPR/recall/coverage thực tế NOT_MEASURED, QUALITY_NOT_QUALIFIED. Giữ 9 FIN/URL và ML thật tắt; CORE API mặc định tắt.
- Agent mới hiểu tối thiểu CTX01→actor, CTX06→recipient, CTX07→fee. Các gap còn lại có thể INCONCLUSIVE; mở rộng ở B06, không giả đủ điều kiện.
- KN là tham chiếu, không xác minh vụ việc. Chưa có nguồn độc lập để chốt C09 thật hoặc hạ mức dựa trên mock/lời kể.
- Embedding/vector lifecycle B04, hybrid/rerank B05, LLM B07, production composition/registry B08, real ML/calibration B03 không nằm trong B02. Anti tiếp tục phần ML riêng.
- Digest chống bất nhất bản ghi/receipt, không thay xác thực/ủy quyền và không chống người quản trị DB cố ý thay đồng thời mọi digest.
- Trạng thái triển khai chưa tự là owner SOFTWARE_ACCEPTED; cần review báo cáo, activation cần record riêng.

## Commit và Change Ledger
| Commit | Khối |
| --- | --- |
| 895abd0 | Logic/fixture B02 gốc |
| c45337e | Factory/session/metadata/PG |
| f81078d | Ma trận năng lực/runtime |
| b4345f5 | Cache input đã chấp nhận |
| f93c4d9 | Scope recipient, nguồn và evidence |
| 19b8598 | Pin phiên, quarantine mock, context Agent và replay |
| aef8331 | Audit đầu vào duy nhất / invariant thời gian |

| File | Symbol / lý do |
| --- | --- |
| scenario_factory.py | make_scenario_session/scenario_service: composition nội bộ, release/owner/mock pin |
| core_scenario_session.py | ScenarioSession: cùng evaluator, evidence, mapping CTX tối thiểu, context guard |
| core_routing.py | _review_after_kn_failure/_run_agent_and_finalize: B02 context review, legacy tương thích |
| core_snapshot.py; core_session_service.py | freeze/restore/execute: receipt integrity, restart/idempotency |
| shadow_routing.py; schema | CoreScenarioContext/Finding: metadata nội bộ phân trạng thái |
| core_extensions.py; core_extension_scope.py; fin_scope.py; transaction_rules.py | scope/amount/provenance/eligible locators |
| delivery_b02* tests/fixtures | lock, literal gold, đối chứng, HTTP/PG parity, audit uniqueness |
| docs/planning; specs/025; B02_CAPABILITY_MATRIX; B02_RUNTIME | Đồng bộ tiến độ, giới hạn và phần để sau |

## Tái lập / rollback
Theo [runtime](../docs/rulebase/v0.3/B02_RUNTIME.md). Dùng đúng checkout và PYTHONPATH. Không inject scenario_service thì production không đổi; không tự đổi engine lịch sử. Không có migration để rollback. Các checkpoint B02 chưa phát hành trước đợt sửa có context khác sẽ bị từ chối; không âm thầm migrate.

Bước đề xuất tiếp: chuẩn bị phương án B04 embedding/vector lifecycle với model/profile, quyền tải, benchmark và tiêu chí nghiệm thu để owner duyệt trước. Không tự cài/tải/model-call từ báo cáo này.
