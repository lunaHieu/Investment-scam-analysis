# 7 · Dữ kiện, các cổng quyết định và lịch sử xử lý

[Trang duyệt](README.md) · [Chính sách](03-policy.md) · [Đối chứng](08-routing-tests.md)

**Thứ tự triển khai** — đặc tả dữ kiện và trace → kiểm chuyển bước → kiểm thay đổi ngữ cảnh → tối ưu câu hỏi. Tham khảo FIN19 tại P-031, mốc 5a6f76a, src/agents/question_bank/selector.py (phân nhóm dữ kiện có thể hỏi, xung đột, cần nguồn bên ngoài, cạn lượt) và src/transactions/agent_decision_gate.py (đánh giá độ đầy đủ). Luồng dưới đây là thiết kế ENG01.

## 1. Hợp đồng tối thiểu

Mỗi gói gửi đi có case_id, revision, assessment_id, target_id, as_of, snapshot_hash, fact_version, trace_id, schema_version, component_version và trạng thái. Tham chiếu evidence_id phải truy về phiên bản nguồn trong cùng phạm vi quyền. Không ghép gói khác phiên bản. Dùng [Fact và Evidence](01-architecture.md) xuyên suốt.

| Khối | Nhận | Trả bắt buộc |
|---|---|---|
| Chuẩn hóa và trích | Snapshot đúng quyền tại mốc hiện hành | Đoạn gốc, ánh xạ, lượt và vai, sự kiện, nguồn, dữ kiện bị bỏ sót hoặc bị cắt, lỗi từng phần |
| Rulebase | Facts, quan hệ, lịch sử T khi áp dụng, phạm vi đánh giá | Luật khớp/loại/chưa biết, bằng chứng thuận và nghịch, phần chưa phủ, mã cấu hình, điểm có trạng thái, mức sơ bộ, missing_facts và conflicts theo khoản |
| Kiểm đầu vào ML | Đầu vào chuẩn hóa đúng snapshot và hồ sơ năng lực model | input_valid, profile, lý do thiếu/không hỗ trợ, input_hash. Kiểm trước cả khi gọi inference |
| ML | Gói đã qua M, phiên bản model và calibrator phù hợp | input_valid, inference_status, score có kiểu và phạm vi hoặc null, uncertainty, model_version, calibration_version, input_hash, mã lỗi. Không trả 0 khi lỗi |
| Fusion | Điểm luật và đường chứng minh, ML hợp lệ cùng phạm vi, phiên bản kết hợp | Các giá trị thành phần, cờ bất đồng, mức tạm, căn cứ và phần chưa biết. Khi không thể hợp nhất, trả lý do, không tạo điểm |
| KN | Câu truy vấn dựng từ fact_version hiện tại, thực thể, khoản, mốc và phạm vi cần kiểm | Source ID, phiên bản, trích đoạn, ngày hiệu lực, kết quả phù hợp/mâu thuẫn/chưa đủ và hash truy vấn. Tương đồng không tự xác minh |
| Agent | Hồ sơ đầy đủ của đường hiện hành, phản chứng, câu đã hỏi, phản hồi mới, kết quả KN, lượt còn lại | Dữ kiện bổ sung, xuất xứ và locator, quan hệ sửa/thay, trường thiếu, mâu thuẫn, đề xuất câu hỏi và lý do, nhận xét độ đủ hoặc giới hạn. Không ghi điểm, nhãn hay quyền bỏ bước |
| CORE / policy | Tập dữ kiện sau đối soát, kết quả các cổng và trace khớp phiên bản | Hành động, mã lý do, căn cứ, giới hạn, phần chưa biết, mức cuối nếu đủ, quyền hỏi tiếp và lý do dừng. CORE kiểm lại điều kiện, không nhận một cờ “đủ” từ Agent làm quyết định |

### Giải thích Fusion

Gắn cùng target_id, fact_version và input_hash tương ứng từng khối. Lưu rb_ref (mức, độ phủ, hiệu lực và lý do), ml_ref (mức/score, input_valid, inference_status, model và calibration), phiên bản Fusion, proposed_level, disagreement và downgrade_reason. Mỗi tín hiệu còn hiệu lực có evidence_ids, phản chứng, cách xử lý theo policy và mã lý do hoặc PENDING. Liệt kê missing_facts, ảnh hưởng nếu được xác nhận, ai có thể trả lời (người dùng, nguồn độc lập, không thể giải bằng hội thoại). Thiếu trường giải thích bắt buộc hoặc kết quả không hợp lệ thì từ chối hợp nhất. Không coi bất đồng tự thân là một dữ kiện thiếu.

### Một kết quả theo khoản và phiên bản

Dùng lại gói trên, Fact, Evidence và mã lỗi. Các trường dưới đây mô tả các trục độc lập trong shadow, chưa thêm DTO công khai.

| Trục | Nội dung |
|---|---|
| processing | RUNNING, NEEDS_INPUT, COMPLETED, UNAVAILABLE, INCONCLUSIVE hoặc OUT_OF_SCOPE cùng reason và trạng thái phiên mở/đã đóng |
| risk | level có thể null, maturity PROVISIONAL hoặc FINAL khi có mức, tham chiếu kết quả RB, đề nghị Fusion lưu riêng. Giữ mức hợp lệ gần nhất **cùng phiên bản**, bỏ mức mất căn cứ |
| facts | Giá trị theo nguồn hoặc UNKNOWN kèm lý do, CONFLICT giữ cả hai evidence_id. Lỗi kỹ thuật ghi tại khối |
| gates | M/P/L/D mỗi cổng có status, reason, evidence_ids và phiên bản. Chưa tới bước là UNKNOWN/PENDING, bỏ theo tuyến là SKIPPED_BY_POLICY |
| actions | Danh sách quyền CORE cho phép và khuyến nghị còn hiệu lực theo khoản, mã mẫu, căn cứ, policy, thời điểm xét lại hoặc hết hạn. Tách lịch sử đã gỡ |
| provenance | Liên kết từng mức, cổng, câu hỏi và hành động với snapshot, fact_version, evidence_id, trace_id và phiên bản thành phần |

Ví dụ G18 tại v1 trên khoản A, C01 còn hiệu lực và có yêu cầu nộp ngay E1. Agent lỗi, processing=UNAVAILABLE/AGENT_ERROR, risk=HIGH/PROVISIONAL, vai người nhận UNKNOWN, M và L bỏ theo HIGH, P=PASS/E1, D=FAIL/AGENT_ERROR. Chỉ giữ khuyến nghị thử gắn E1, chưa có mức cuối.

## 2. Bốn phép kiểm độc lập

Trả PASS, FAIL hoặc UNKNOWN cùng điều kiện chưa đạt và evidence_id. Chưa biết không được coi là đạt. Với bước bị bỏ qua, ghi SKIPPED_BY_POLICY và mã tuyến. Không nhầm với lỗi dịch vụ.

| Cổng | Điều kiện đạt đồng thời | Khi chưa đạt |
|---|---|---|
| M · Đủ cho ML | Hồ sơ đầu vào được model hỗ trợ, trường bắt buộc hợp lệ, đủ nội dung theo profile, không cắt mất dữ kiện quyết định, mapping và phiên bản đúng. Model sẵn sàng là kiểm kỹ thuật riêng | Thiếu phần có thể hỏi thì yêu cầu bổ sung. Sai profile hoặc thiếu model thì ghi lỗi phù hợp. Không dùng ML trên dữ liệu ngoài phạm vi |
| P · Đủ cho biện pháp phòng ngừa | Có hành động cụ thể sắp xảy ra, bằng chứng trực tiếp đang hiệu lực và gắn đúng khoản, không phải phủ định, giả định hay ví dụ. Mẫu khuyến nghị phải được duyệt riêng | Nếu chưa rõ thì chỉ nêu câu cần làm rõ. PASS chỉ cho phép đề xuất tạm dừng để kiểm tra. Không chặn thanh toán, kết luận lừa đảo hay bỏ qua ML/Agent |
| L · Đủ cho qua mức thấp | Mức LOW hợp lệ, COMPLETE, trong miền và nhóm đầu vào đã được đánh giá cho kết thúc sớm, nguồn cần thiết đã đọc, không còn hành động nhạy cảm chưa giải thích, dấu hiệu chưa xử lý, xung đột, biện pháp P đang áp dụng hay bước bắt buộc còn thiếu. Có căn cứ cụ thể giải thích rủi ro đã được loại trừ | Không phát LOW chỉ vì điểm thấp hay không khớp luật. Phân tích thêm nếu có khả năng, nếu không giữ chưa kết luận. Chưa kiểm định nhánh LOW thì khóa quyền kết thúc thật |
| D · Đủ cho nhận định sau xác minh | Agent đã rà đúng phiên bản và đúng khoản, mọi bước bắt buộc có kết quả hợp lệ, có bằng chứng cho từng yếu tố quyết định, phản chứng và bất đồng trọng yếu đã được giải quyết, không còn dữ kiện thiếu có thể đảo kết quả. Mức cuối phải có chính sách đã duyệt. Nếu hạ về LOW phải qua L | Thiếu thì hỏi nếu có thể. Cần nguồn độc lập thì tra đúng nguồn. Không thay kiểm chứng bằng lời tự khai. Hết đường xử lý thì chưa kết luận |

Khi HIGH hoặc MEDIUM được xác lập từ điểm đã chứng minh nhưng độ phủ còn PARTIAL, vẫn định tuyến theo mức đó và chuyển rõ phần thiếu. Không cho kết luận chỉ dựa trên phần đã chấm. Khi tuyến yêu cầu ML và chưa đủ cho M, Agent chỉ được hỗ trợ lấy thông tin đầu vào trước khi chạy lại tuyến, không được thay thế lượt ML bắt buộc.

Một hồ sơ có thể đạt M mà trượt L và D. Ví dụ tin dài đầy đủ chữ nhưng chưa rõ phí bị trừ hay cần nộp ngoài. Cũng có thể đạt P nhưng chưa đạt D. Ví dụ có lời đòi chuyển ngay, đã rõ khoản phải chuyển nhưng chưa xác nhận thẩm quyền thu. Lúc này chỉ được khuyến nghị kiểm tra nếu đủ điều kiện P.

**Kiểm theo quyết định.** Với R05 phải phân biệt khoản thu ngoài, bắt buộc, quyền rút và cùng khoản. C01 cần thêm lời hứa gốc và hiệu lực. C02 cần hai lần chặn và hai nghĩa vụ khác nhau. T04 phải biết nguồn, phạm vi, hiệu lực và đúng đích. Còn thiếu thông tin không liên quan như nghề nghiệp người tham gia không cản D. Nếu có dấu hiệu mạnh nhưng độ tin cậy thấp, Agent phải tìm phản chứng trước khi chuyển CORE. HIGH không phải mặc định sau xác minh.

### Phân tuyến ở 03–06 theo [sơ đồ bản 2 đã duyệt](eng01-flow.svg)

Phân biệt cấu hình đã chọn trước với sự cố khi chạy. Kiểm tính toàn vẹn dữ kiện lõi trước khi xét cờ ML. Ghim cấu hình và phiên bản ở đầu phiên. Lưu mã bước của sơ đồ trong trace nội bộ, tách khỏi mã API.

| Điều kiện | Tuyến và giới hạn |
|---|---|
| Trích xuất lỗi làm mất căn cứ chấm RB | 07a, UNAVAILABLE, mức trống. Không hỏi người dùng để khắc phục lỗi hệ thống |
| MEDIUM và cấu hình có phiên bản chủ động tắt ML **(đã duyệt 17/12/2026)** | 03 → 05. M bỏ theo chính sách, ML NOT_RUN với lý do DISABLED_BY_CONFIG, Fusion bỏ, điểm ML và Fusion để trống. Agent rà mức RB tạm và dữ kiện thiếu. Nếu chỉ còn thiếu quyền chốt tuyến này thì 07c, INCONCLUSIVE / POLICY_PENDING. Không tự chốt RB. Không áp ngoại lệ này cho LOW chưa đủ L |
| ML bật, thiếu ngữ cảnh người dùng biết và có thể bổ sung | 04 → 06 nếu còn lượt và câu có ích. Sau khi bổ sung kiểm lại điều kiện M trước khi chạy ML. Hết cách xác minh thì 07c |
| ML bật, trích xuất đặc trưng lỗi nhưng RB còn hợp lệ, thiếu model, timeout, Fusion lỗi hoặc không xác định được cấu hình bắt buộc | 07b, UNAVAILABLE kèm mã thành phần. Giữ mức tạm và khuyến nghị còn căn cứ. Không chuyển thành NOT_RUN do tắt, không tiêu lượt để hỏi trường nội bộ |
| Chỉ nguồn độc lập mới trả lời được | Tra nguồn đúng phạm vi. Nguồn bắt buộc lỗi → 07b nếu còn mức hợp lệ. Nguồn hoạt động nhưng không đủ căn cứ và hết cách xác minh → 07c |

Hoãn phát triển ML tự nó không phải tín hiệu cấu hình tắt. Không đổi tuyến HIGH và LOW đủ L. Sau 06, chỉ quay thẳng về 05 nếu bước bắt buộc đã hoàn tất hoặc được phép bỏ và kết quả còn hợp lệ theo phiên bản, đầu vào và phạm vi. Nếu thay đổi căn cứ quyết định, xét lại 01b → 02. Xem [điều kiện hạ mức](03-policy.md).

### 08–10 · Đầu ra chung

CORE tổng hợp theo khoản, không dùng khoản cao để bỏ bước bắt buộc của khoản khác. Bước 09 ưu tiên mẫu có căn cứ. Áp [ADD-01](../../baseline/01_QUYET_DINH_THONG_NHAT.md) về giới hạn gọi, quyền và timeout. Lỗi diễn giải thì dùng mẫu phù hợp trạng thái, giữ quyết định. Bước 10 trả một kết quả hồ sơ gồm các trục ở mục 1. Lịch sử và phản hồi tách khỏi quyết định.

### Vòng đời P

CORE xét P trên snapshot đầu tiên có căn cứ, trước khi đợi ML, KN, Agent hay câu trả lời. Kiểm lại trước khi hiển thị, khi nhận dữ kiện, khi trạng thái nguồn thay đổi, tới hạn hoặc dừng. Không đợi D. Nếu C01/C02 có yêu cầu chuyển ngay còn hiệu lực, mẫu TEST_ONLY có thể là “Tạm dừng chuyển thêm và kiểm tra điều kiện rút qua kênh độc lập”. Agent vẫn phải rà.

- Giữ nếu căn cứ, hiệu lực và phạm vi còn nguyên, kể cả khi ML hoặc Agent lỗi. Ghi riêng UNAVAILABLE của bước bắt buộc. Nếu chính nguồn làm căn cứ P không còn kiểm được và hết hiệu lực xác nhận thì ngừng hiển thị.
- Khi đích hoặc hành động đổi, gỡ mẫu cũ, xét lại P rồi thay bằng mẫu đúng phạm vi nếu đạt. Khi hủy hợp lệ, hết hạn, có phản chứng làm mất căn cứ hoặc P không còn PASS, gỡ ngay. Ghi KEEP, REPLACE hoặc REMOVE và lý do, giữ lịch sử, không tự hạ mức.
- Chỉ hiển thị thật khi mẫu và thẩm quyền đã duyệt. P không cấp quyền khóa, từ chối hoặc chặn giao dịch. Mọi cưỡng chế cần căn cứ và quyền riêng, chưa đề xuất kích hoạt.

## 3. Mỗi lượt phải dùng đúng dữ kiện mới

1. Kiểm owner, phiên bản, tính lặp của submission_id và câu được trả lời. Ghi riêng nội dung tự kể ngoài câu đang hỏi. Không ép mọi câu trả lời thành Có/Không.
2. Trích tất cả dữ kiện mới kể cả thông tin ngoài câu hỏi. Giữ nguồn tự khai. Nếu người dùng sửa chính lời mình, liên kết supersedes đến phát ngôn cũ, không xóa bản cũ. Nếu phủ nhận nguồn độc lập khác, giữ cả hai và đánh dấu xung đột.
3. Tạo fact_version mới khi dữ kiện có nghĩa thay đổi, đánh dấu hết hiệu lực theo phụ thuộc cho liên kết, luật, mức, truy hồi, câu hỏi và quyết định. Nếu đầu vào phân tích thay đổi, tạo snapshot và assessment mới. Không sửa P1 cũ, không đặt lại ngân sách hỏi hoặc LLM.
4. Đánh giá lại luật và tuyến. Chỉ tái dùng kết quả khi hash đầu vào của khối, phiên bản và phạm vi trùng. Nếu cần KN, dựng lại truy vấn từ dữ kiện mới trước khi chọn câu tiếp. Kết quả ML/KN hoặc câu hỏi trả muộn của phiên bản cũ không được áp dụng.
5. CORE xác định những trường còn có thể thay đổi kết quả. Agent đề xuất câu dựa trên các trường này. Loại trường đã biết, đã bỏ qua, chỉ nguồn ngoài trả lời được hoặc không còn phù hợp. Không hỏi lại câu cũ chỉ vì có trong hàng đợi. Kiểm lại fact_version ngay trước khi hiển thị và khi nhận trả lời.
6. Sau phản hồi cuối vẫn chạy đủ tuyến. Nếu đã đủ thì dừng ngay. Nếu chỉ thay đổi trạng thái trả lời, cập nhật revision, loại câu không còn hữu ích, không chạy lại vô hạn trên cùng dữ kiện.

### Ngân sách và đóng phiên (bản 2 ngoại tuyến)

Một phiên gốc của chủ hồ sơ dùng chung tối đa ba câu trên tất cả khoản, assessment kế tiếp và lần mở lại có liên kết. Giữ sổ question_id đã hiển thị và lịch sử trường đã hỏi. Đặt chỗ một câu mỗi lần, xác nhận hiển thị đầu tiên mới tiêu lượt. Hủy trước hiển thị giải phóng chỗ. Đã hiển thị vẫn tính kể cả bị thay, bỏ qua, không biết hay hủy. Gửi lại cùng ID chỉ xác nhận một lần. Khi mất xác nhận, giữ chỗ và đối soát cùng ID trước khi phát câu khác. Bằng chứng hiển thị hợp lệ trước lúc hủy được tính đúng một lần, không phục hồi câu cũ.

Không biết, từ chối hoặc bỏ qua giữ UNKNOWN cùng lý do riêng. Chỉ hỏi trường khác có ích. Nếu mâu thuẫn thì giữ cả nguồn và tìm căn cứ phân giải. Hết lượt cấm phát thêm, vẫn dùng nguồn sẵn có. Khi hết đường xác minh thì đóng INCONCLUSIVE. Lỗi bắt buộc ghi UNAVAILABLE, chỉ retry nếu được phép và vẫn đúng phiên.

Sau đóng, không nhận câu trả lời tự động vào phiên cũ. Đề xuất chỉ nhận bổ sung chủ động qua thao tác mở lại rõ ràng của đúng chủ, trong hạn lưu, có dữ kiện mới hợp lệ và quyền được duyệt. Tạo phiên con và assessment mới, tăng fact_version, nối lịch sử bất biến, giữ nguyên số đã dùng kể cả 3/3. Có thể kết thúc bằng dữ kiện chủ động mà không hỏi thêm. Nếu thiếu quyền, hết hạn hoặc không đổi thì từ chối, không tự tạo phiên mới để né giới hạn. Chưa có cơ chế cấp thêm lượt.

### Sửa hai dữ kiện trong một lượt

> Phí bị trừ vào số dư, không phải chuyển thêm. Nhưng họ vừa yêu cầu tôi đổi tài khoản nhận vốn.

- Ghi hai locator trên cùng lượt mới. Phần phí chỉ supersedes lời tự khai cũ về cách thu cùng khoản và nghĩa vụ. Giữ nguồn gốc, người nói, thời điểm và span cả hai bản. Nếu chỉ có lời khai đã sửa, khấu trừ loại FIN_R05 cho nghĩa vụ này, xét lại C01/C02 phụ thuộc. Nếu chưa rõ cách thu thì UNKNOWN. Nếu tin gốc độc lập vẫn đòi nộp ngoài mới được rút thì giữ bằng chứng đó và CONFLICT, chưa tự bác yêu cầu. Không ảnh hưởng khoản khác.
- Lưu riêng lời khai đổi đích. OBS_R10 chỉ khớp khi có hai chỉ dẫn có thứ tự, cùng nghĩa vụ, đúng bên chỉ định, đích mới thay đích cũ. Thiếu chỉ dẫn trước thì UNKNOWN. Hai lựa chọn song song bị loại. Không suy T05 hay quyền thụ hưởng từ lời kể. Đối chiếu độc lập chỉ xác nhận trường đúng phạm vi và thời điểm của nguồn đó.
- Sau khi ghi cả hai trong một phiên bản, vô hiệu CTX_R07 cũ, giữ lượt nếu đã hiện. Tính lại RB, P và tuyến, dựng lại KN theo bên nhận mới nếu cần. Chỉ xét CTX_R06 khi còn thiếu vai thụ hưởng mà người dùng có thể làm rõ. CORE kiểm lại các cổng trước quyết định.

## 4. Lỗi, thiếu dữ liệu và dừng

| Tình huống | Xử lý bắt buộc |
|---|---|
| ML không sẵn sàng, timeout, output sai, Fusion thiếu cấu hình | Ghi UNAVAILABLE với mã thành phần. Không gán điểm thay thế, không đi vòng sang HIGH, không cho qua. Có thể thử lại cùng dữ kiện theo chính sách retry. HIGH bỏ ML theo quy tắc thì không phụ thuộc lỗi ML. |
| Agent bắt buộc gặp lỗi hoặc KN bắt buộc không dùng được | Giữ kết quả sơ bộ, báo thiếu năng lực kỹ thuật. Không coi “chưa tìm thấy” là phản chứng. Nếu KN không bắt buộc, ghi giới hạn và đánh giá D theo bằng chứng còn lại. |
| Không biết, bỏ qua, từ chối | Ghi trạng thái riêng, không suy phủ định, không cộng điểm. Xét nguồn khác hoặc câu khác có ích. |
| Xung đột hoặc thiếu căn cứ độc lập | Hỏi làm rõ nếu có ích và còn lượt, nếu không đủ thì INCONCLUSIVE. Không biểu quyết theo số lần lặp lại. |
| Ba lượt đã dùng, hết câu phù hợp hoặc không tiến triển | Kiểm lại D sau câu cuối. Nếu chưa đủ thì INCONCLUSIVE với missing_facts và stop_reason. Không ép chọn nhãn. |
| Nội dung nằm ngoài phạm vi hoặc chưa có dữ liệu tối thiểu | OUT_OF_SCOPE hoặc NEEDS_INPUT. Không suy LOW. |

Đây là trạng thái nội bộ đề xuất. Tách INCONCLUSIVE do thiếu căn cứ khỏi UNAVAILABLE do kỹ thuật. Chưa đổi enum, HTTP, P1/P2 hoặc giới hạn ba câu của hệ thống hiện hành.

### Chấp nhận kết quả và kiểm soát đồng thời

Kế thừa scope và expected_revision của [luồng xác minh](../../../src/eng01/application/verification.py). Phần kiểm soát mở rộng dưới đây là đề xuất. Giữ request_id, input_revision, p1_id nếu có và định danh khoản/sự kiện/kỳ. Không tạo P1 giả. revision tăng khi ghi thay đổi trạng thái, fact_version tăng khi thay dữ kiện có nghĩa. Một thay đổi nguồn có thể chỉ làm đổi snapshot_hash hoặc phiên bản phụ thuộc.

| Sự kiện | Điều kiện và hiệu ứng nguyên tử | Trace |
|---|---|---|
| Gửi lại | Xác thực chủ và scope trước. Tra khóa phiên + loại thao tác + submission_id và hash nội dung trước so revision. Trùng trả biên nhận cũ có phiên bản, không áp lại kể cả sau đóng. Cùng khóa khác nội dung từ chối | REPLAY hoặc KEY_CONFLICT |
| Hai cập nhật | Kiểm phiên còn mở, câu còn hiệu lực và expected_revision. Ghi dữ kiện, sổ lượt, biên nhận và revision kế tiếp trong cùng giao dịch có điều kiện. Chỉ một bên thắng. Bên còn lại đọc lại và đối soát trước thao tác mới, không tự gộp | ACCEPT hoặc REVISION_CONFLICT |
| ML, KN, đề xuất câu hỏi | Yêu cầu đang chờ đúng khối và ID, đúng chủ, phiên, khoản, assessment, revision, fact_version, snapshot, hash đầu vào và phiên bản phụ thuộc. Kiểm lại tại lúc ghi và trước hiển thị. Khi đổi revision, phát lại công việc còn cần trên bản mới. Không dùng điểm, trích dẫn hoặc câu từ bản cũ | APPLIED hoặc STALE_RESULT kèm loại khối |
| Phiên đã đóng | Phản hồi mới hoặc kết quả đến sau đóng bị loại. Chỉ mở lại theo mục 3. Sai quyền từ chối trước tra cứu nội dung | CLOSED hoặc ACCESS_DENIED trong nhật ký kiểm soát |

Mọi lần loại chỉ ghi audit tối thiểu gồm mã thao tác, bản kỳ vọng và hiện hành nếu được phép, lý do và số lượt không đổi. Không cập nhật mức, P, câu chờ hay revision của phiên từ kết quả bị loại. Không trả thông tin phiên cho người sai quyền.

## 5. Trace phải có trước khi tối ưu câu hỏi

Mỗi lần chuyển ghi sự kiện nối tiếp gồm trace_id, previous_event_id, assessment_id, target_id, revision, fact_version, thời gian, khối vào/ra, lý do chọn hay bỏ bước, độ trễ và mã lỗi. Lưu thêm:

- Tham chiếu snapshot có kiểm soát, hash, phiên bản trích xuất, luật, policy, model, calibration, Fusion, kho tri thức, bộ câu hỏi và tập dữ kiện đã dùng.
- Luật khớp, loại, thiếu, xung đột, phản chứng, điểm từng nhánh, kết quả M/P/L/D và lý do. Khi bỏ ML ghi rõ lý do, để trống điểm ML.
- Truy vấn KN theo phiên bản, fact_ids được đưa vào, kết quả và căn cứ. Câu hỏi đã cân nhắc, câu chọn, trường cần làm rõ, lý do loại câu cũ, question_id và lượt còn lại.
- Dữ kiện thêm, sửa, vô hiệu hóa, bước bị tính lại, phiên bản trước/sau, quyết định CORE và nguyên nhân dừng.

Phải lần được từ dữ kiện mới tới luật, truy hồi, câu hỏi và quyết định nào đã dùng nó hoặc vì sao không dùng. Kiểm replay bằng snapshot và kết quả thành phần đã lưu, không gọi lại dịch vụ ngoài. Giới hạn theo chủ hồ sơ, TTL và phân quyền. Không đưa chat, số tài khoản, bí mật hoặc truy vấn gốc vào log chung. Hết thời hạn chỉ báo phần không thể tái hiện, không tái tạo dữ kiện giả.
