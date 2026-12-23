# B02 — phương án nối Rulebase v0.3 vào CORE runtime

18/12/2026 · **APPROVED_APPROACH_B; SOFTWARE_VERIFIED_AWAITING_OWNER_REVIEW**. Chủ dự án đã cho thực hiện trọn block. [Báo cáo và giới hạn](../../reports/B02_IMPLEMENTATION.md). Phần dưới giữ phương án đã duyệt để đối chiếu. Baseline kiểm tra: 932a0ef trên nhánh delivery-b00-release-gates, working tree sạch trước lần lập phương án này.

## Mục tiêu cụ thể

Dùng cùng evaluator v0.3 cho kiểm ngoại tuyến và luồng hồ sơ có API/PostgreSQL; xử lý 38 định nghĩa/10 tổ hợp theo khoản, giữ bằng chứng, phiên bản và thứ tự sự kiện. Nối T mock từ bản ghi giả định vào cùng luồng. Tái sử dụng Agent ngữ cảnh/KN tham chiếu đã có. Bàn giao phần mềm chạy được và bằng chứng đối chiếu, không gọi đây là đã đủ chất lượng production.

B00 đã được chủ dự án đồng ý trong hội thoại. Điều đó không tự ký approval record cho một release production hoặc bật component. Candidate B00 đang BLOCKED là hồ sơ lịch sử chưa có activation approval; không dùng test fixture approval để vượt cổng.

## Hiện trạng đã đọc lại

| Thành phần | Có trong code | Khoảng cần khép ở B02 |
| --- | --- | --- |
| Domain | core_rules/core_extensions/transaction_rules; FIN/OBS/REL/T/URL/CTX và C01–C10 | Đối chiếu từng điều kiện với thiết kế, chỉ rõ supported/missing/limited; không suy đủ chất lượng từ việc có ID |
| ScenarioSession | Tích hợp evaluator trong luồng ngoại tuyến, dùng score_mode=max mặc định | Factory có release/profile và đưa vào dịch vụ hồ sơ thử nghiệm |
| Runtime hiện hành | reference_factory tạo CoreSession cơ bản với ML OFF, ReferenceContextAgent | Nối cùng Agent/KN vào ScenarioSession, giữ backward compatibility |
| Persistence | core_snapshot đã biết CoreSession và ScenarioSession, có scenario context/checksum | Kiểm factory khôi phục đúng phiên bản/config/T data; không viết serializer thứ hai |
| API/DB | CoreSessionService có ownership, TTL, CAS, replay, timeline | Chạy cùng kịch bản qua app thử nghiệm/SQLAlchemy/psycopg và PostgreSQL riêng |
| Extractor production | Chín FIN/URL disabled/policy_eligible=false | Giữ nguyên trạng thái; không dùng bật extractor cũ để thay cho tích hợp evaluator v0.3 |

## Phương án lựa chọn

| Phương án | Cách làm | Đánh giá |
| --- | --- | --- |
| A | Bật trực tiếp chín detector production vào bootstrap | Không chọn: không đại diện 38 định nghĩa/10 tổ hợp và chưa có bằng chứng cho activation |
| B — đề xuất | Dùng lại ScenarioSession/domain evaluator; bổ sung factory nội bộ theo release, nối Agent/KN và persistence/API hiện có trong profile thử nghiệm | Ít thay đổi nhất, cùng một engine để đối chiếu, tái sử dụng code đã kiểm và không tạo luồng chấm điểm song song |
| C | Viết lại engine hoặc thêm một service rulebase riêng | Không chọn: tăng phạm vi, khó đối chiếu với phần đã nghiệm thu, chưa có nhu cầu kiến trúc |

## Hướng thực hiện trọn block

### 1. Khóa ma trận năng lực và bộ kiểm trước khi sửa

Lập một ma trận 38 dòng luật cơ sở và 10 dòng tổ hợp. Mỗi dòng phải có: ý nghĩa, điều kiện kích hoạt, phản chứng, trường còn thiếu, dữ liệu cần, output/evidence, dependencies, mức hỗ trợ code, giới hạn và ca kiểm. Phân biệt capability chưa cấu hình với kết quả UNKNOWN của một ca cụ thể.

Không yêu cầu mọi ID lúc nào cũng phải MATCHED. Điều kiện thiếu dữ kiện hoặc chưa có nguồn xác minh phải được đánh dấu; không đổi UNKNOWN thành EXCLUDED rồi cho LOW kết thúc. C10 thiếu xác minh độc lập phải giữ thiếu, không lấy điều luật KN làm xác minh vụ việc.

Giữ FIN_R01–R05 và bộ hồi quy đã có, không viết lại detector bằng một tập keyword mới. Chỉ sửa lỗi nối/scope/semantics được đối chứng; mỗi lỗi thêm cặp đổi vai/đổi khoản/đổi thời gian hoặc phủ định phù hợp. Không dùng B02 làm đợt mở rộng vô hạn cách diễn đạt cho mọi luật.

### 2. Tạo một đường đánh giá thống nhất

Factory nội bộ make_scenario_session chọn đúng release/profile/config đã pin; tái sử dụng ScenarioSession và gắn Agent ngữ cảnh/ReferenceContextAgent hiện có. Profile phát triển giữ ML OFF rõ ràng, không nối ML thật hoặc thêm LLM.

Luồng: snapshot đúng quyền → dữ kiện và quan hệ → luật đơn/tổ hợp → điểm RB theo khoản → CORE routing → Agent/KN khi cần → receipt/trace/timeline theo khoản. Chỉ một kết quả CORE; không có API phụ tính điểm khác.

Giữ score_mode=max: lấy điểm cao nhất trong các đường chứng minh hợp lệ, không cộng chồng luật đơn và tổ hợp cùng bằng chứng. rank/sum_capped vẫn chỉ là phép so ngoại tuyến, không được tự chọn làm runtime mặc định. Không thay các mốc thử v0.3 hoặc P1 thresholds của B00.

LOW chỉ được kết thúc khi cổng L đủ; HIGH bỏ ML nhưng qua Agent; MEDIUM với ML OFF đi Agent với mức RB tạm. Chỉ có thể chốt cuối khi đúng quyền/cổng policy; OFF khác lỗi hoặc thiếu cấu hình. Agent chưa hiểu một fact mới thì giữ thiếu/giới hạn và lý do, không giả SUFFICIENT.

### 3. Nối T mock có kiểm soát

Tính T01–T06 từ account coverage/history/requests/references giả định, giữ owner, target, currency, as_of, observed_at và locator. Không đưa nhãn kỳ vọng hoặc T01=true trực tiếp vào evaluator.

Chỉ nhận bundle mock do server/factory thử nghiệm chọn theo ID/hash và liên kết đúng hồ sơ; không thêm endpoint cho client tự khai T đã xác minh. Đổi chủ/khoản, thiếu coverage, giao dịch tương lai, PENDING/REVERSED, tham chiếu hết hạn/thu hồi phải có đối chứng riêng. Mock luôn SIMULATED/DEMO_ONLY, không mở gate independent verification hoặc hạ mức hồ sơ thật.

Không dựng ngân hàng, sandbox ngân hàng hoặc connector ngân hàng. Nếu thiếu bundle/hỏng binding, T trả UNKNOWN/UNAVAILABLE theo đúng lớp lỗi; phần text độc lập còn hợp lệ vẫn được đánh giá, không mặc định toàn hồ sơ an toàn.

### 4. Khép persistence và API thử nghiệm

Tái sử dụng checkpoint hiện có. Kiểm lưu/khôi phục ScenarioSession cùng config, mock hash và fact/snapshot version; thay release/context phải mở revision/phiên phù hợp, không tiếp tục bằng dữ liệu cũ. Session cũ dùng factory tương thích đã pin; không đổi âm thầm engine của lịch sử. Loại checkpoint không tương thích thay vì tự migrate semantics.

Dùng create_app/CoreSessionService và repository PostgreSQL hiện có với factory thử nghiệm được inject rõ. Đây là HTTP/service/DB thật trong môi trường test, không phải service giả hoặc đường bypass ownership. Bootstrap production và flags mặc định giữ nguyên; wiring cấu hình triển khai chung thuộc B08.

Timeline phải giữ đúng luật/tổ hợp/bằng chứng và metadata mô phỏng theo khoản; không sửa UI trong B02. Nếu wire hiện có không thể biểu diễn một dữ kiện bắt buộc, báo contract gap cụ thể, không nhét vào reason text hay đổi schema ngầm. Chỉ bổ sung contract additive thực sự cần, có kiểm tương thích, trong phạm vi được duyệt.

### 5. Kiểm độc lập và bàn giao

Khóa expectations/evidence/hash trước chạy. Tập đã dùng sửa trở thành dev; dùng tập xác nhận mới cho sửa detector/scope. Chạy hồi quy, nhóm đối chứng mới, HTTP/PG, restart/replay/concurrency, architecture guard; commit nhỏ theo đầu ra rồi chạy lại trên commit.

Một lượt review độc lập toàn block, tự sửa nguyên nhân và ca tương tự, kiểm lại; báo cáo một lần. Không dừng hỏi từng test/commit. Thiếu dữ liệu chất lượng thật không được che bằng cách gọi tập synthetic là ngữ liệu thực.

## Phạm vi thay đổi dự kiến

Chính: application/scenario_factory.py mới, core_scenario_session.py, core_snapshot.py, core_reference_agent.py/core_context_agent.py và CoreSessionService tại chỗ cần nối factory. Domain core_rules/core_extensions/transaction_rules và fin_url_extractor chỉ sửa khi có lỗi đã tái hiện. Tái sử dụng contracts và test harness hiện có; thêm test_delivery_b02.py, fixtures/manifest và báo cáo theo block.

Không đổi code training/data của Anti, không thêm dependency, không train/download/gọi model/provider, không đổi frontend hoặc public analyze/P1/P2. Không nới enum RuleId production 0.2 để giả hỗ trợ v0.3; dùng contract CORE đã có và kiểm mapping/version.

Ưu tiên không migration vì snapshot đã chứa scenario context. Không sửa DB đang dùng. Nếu thực tế phát sinh nhu cầu schema migration vượt khả năng snapshot hiện tại, ghi blocker với bằng chứng/thiết kế cụ thể để quyết định theo block, không tự chiếm migration revision của Anti.

## Tiêu chí nghiệm thu

| Cổng | Bằng chứng phải có |
| --- | --- |
| Coverage cấu trúc | Đủ 38 định nghĩa/10 tổ hợp được map vào implementation, dữ liệu, trạng thái và test; không ID treo hoặc hỗ trợ giả |
| Logic/evidence | Tối thiểu 24 ca/định nghĩa theo B00: 8 khớp/8 loại trừ/8 thiếu, tổng ≥912; tổ hợp có dương/đối chứng/thiếu và cặp binding. Luật không có nhánh MATCHED hợp lệ khi thiếu nguồn phải ghi lý do và kiểm fail-closed, không dựng bằng chứng giả để đủ quota |
| An toàn | 0 sai owner/khoản/source/offset/as_of; 0 dùng mock/KN/lời kể làm xác minh độc lập; 0 đếm trùng đường chứng minh; 0 kết luận sớm khi thiếu cổng |
| T mock | Tính từ raw records; kiểm dưới/bằng/trên biên, thiếu lịch sử, đổi người nhận, giao dịch chưa biết ở thời điểm xét và nguồn thu hồi; tất cả output giữ nhãn mô phỏng |
| Runtime parity | Cùng case/prefix/config/as_of/release: offline và HTTP/SQLAlchemy/psycopg/PG có cùng kết quả nghiệp vụ, evidence, missing facts và routing; không so UUID/timestamp sinh ngẫu nhiên như lỗi logic |
| Session | Restart/replay/CAS không mất cấu hình/mock binding, không trừ thêm lượt, không nhận kết quả trễ; lịch sử dùng engine/version đúng, giữ giới hạn 3 câu |
| Tương thích | Các luồng CORE/Agent/KN cũ không hồi quy; production FIN/URL, ML thật và CORE API default vẫn tắt; source Anti được bảo toàn |
| Chất lượng thực | Báo riêng theo B00: HIGH FPR upper95≤1%, MEDIUM/HIGH≤3%, recall lower95≥85%, coverage lower95≥80% khi có đúng cohort/min_n. Chưa đủ dữ liệu thật thì QUALITY_BLOCKED, không nhận synthetic thay; không chặn việc nghiệm thu phần mềm và không bật production |
| Bàn giao | Commits có phạm vi rõ; kiểm trên commit; manifest, lệnh tái lập, từng ca lệch/nguyên nhân, giới hạn, rollback và HANDOFF. Không còn Critical/Important chưa xử lý trong phạm vi |

Quy tắc 24 ca là độ phủ logic của định nghĩa, không chứng minh recall thực tế hoặc đòi dựng ca dương trái điều kiện nguồn. Báo riêng những định nghĩa phụ thuộc nguồn độc lập chưa có; không đổi ý nghĩa luật để làm test pass.

## Đầu ra và cách chia commit

1. Registry/coverage và bộ ca khóa có nhãn/evidence.
2. Factory/engine/Agent-KN thống nhất và mapping evidence/score.
3. T mock binding và checkpoint/khôi phục.
4. HTTP/PostgreSQL parity, adversarial/regression và sửa sau review.
5. Báo cáo, backlog, manifest và HANDOFF theo kết quả thực.

Đây là ranh giới commit/đầu ra để review, không phải năm lần xin duyệt. Chủ dự án duyệt phương án B một lần rồi giao trọn block; nếu được cấp môi trường PostgreSQL riêng, chỉ tạo/dọn DB kiểm thử của block trong allowlist. Không push/merge/deploy hoặc bật luật/model qua lần duyệt B02.

## Các phần để bổ sung sau, không giấu trong trạng thái hoàn tất

- B03: ML/calibration/fusion thật, Anti tiếp tục sở hữu training/bundle.
- B04–B05: embedding/dense hybrid/reranker; B02 chỉ giữ KN tham chiếu hiện có.
- B06: mở rộng Agent ngữ nghĩa/fact/tool tổng quát; B02 chỉ mapping tối thiểu và giữ thiếu rõ ràng khi chưa hiểu.
- B07: LLM/provider/grounding; không có call mới trong B02.
- B08: composition triển khai chung, authority registry và API quản trị đầy đủ.
- Dữ liệu tin nhắn thật/capability xác minh độc lập: cần nguồn/quyền và đánh giá riêng; không bù bằng thêm keyword/rule ID.

## Cập nhật sau thực thi
Nguồn aef8331 đã kiểm cả unit/PG từ git archive. B02 phần mềm nội bộ đã được kiểm; chưa có quality qualification/activation. 24 ca/rule được kiểm bằng số đầu vào duy nhất, báo riêng biến thể thời gian và tập thực còn thiếu. Không áp số lượt synthetic làm cỡ mẫu thống kê. B04/B06/B08 và phần Anti vẫn riêng.
