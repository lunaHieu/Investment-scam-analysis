# 8 · Đối chứng theo nhánh trước khi đo toàn luồng

[Hợp đồng và cổng](07-routing.md) · [Kế hoạch](05-validation.md) · Kỳ vọng thiết kế, chưa chạy trên runtime.

Ưu tiên trace và chuyển bước đúng trước tối ưu câu hỏi. Mỗi ca ghi chuỗi khối bắt buộc, khối cấm, snapshot, dữ kiện làm đổi kết quả, số câu dự kiến, trạng thái dừng. Tách kiểm định tuyến bằng kết quả giả lập TEST_ONLY khỏi đo chất lượng model thật.

| ID | Đầu vào hoặc biến đổi | Điều cần kiểm |
|---|---|---|
| G01 | Điểm 19, đúng miền, đã chứng minh đủ L | Kết thúc LOW, không gọi ML hoặc Agent. Chỉ mô phỏng quyền này khi chưa có xác nhận độc lập. |
| G02 | Cũng 19 nhưng một câu có yêu cầu trả tiền chưa phân giải | L trượt, không cho qua. Nếu M đạt thì ML rồi Agent rà, nếu không thì bổ sung hoặc giữ bất định. |
| G03 | 0 điểm vì không đọc được phần hội thoại | Không hoàn tất LOW. Phân biệt lỗi trích xuất với không tìm thấy dấu hiệu. |
| G04 | ML bật, 20 hoặc 79, M đạt, Fusion MEDIUM | ML đúng một lần trên snapshot, Agent bắt buộc. D đạt thì không cần hỏi, CORE quyết định. |
| G05 | MEDIUM, Fusion HIGH, thiếu người nhận | Agent hỏi đúng trường thiếu, không kết luận từ Fusion. |
| G06 | MEDIUM, ML rất thấp, lời đòi nộp ngoài chưa được giải thích | Ghi bất đồng, bắt buộc rà qua Agent trong shadow. Không tự hạ LOW. |
| G07 | MEDIUM, thiếu trường bắt buộc của model | Không gọi inference trên đầu vào sai. Thu thập nếu có thể, sau đó xét lại M và tuyến. |
| G08 | MEDIUM, ML timeout hoặc score sai kiểu | UNAVAILABLE kể cả nếu có lời tự khai đủ. Không đặt điểm 0, không cấp quyết định thay thế. |
| G09 | 80, 85 hoặc 95, đủ bằng chứng | Không ML. Agent rà, không hỏi nếu đủ. CORE quyết định. Không kết thúc chỉ bằng điểm. |
| G10 | HIGH, chưa rõ ai hủy yêu cầu, có lời kể mâu thuẫn | Agent rà đúng người, không tự hạ hay giữ HIGH. Thiếu thì hỏi hoặc INCONCLUSIVE. |
| G11 | C09 dựa vào danh sách giả định | Chỉ demo, Agent không nâng thành xác minh ngân hàng thật. |
| G12 | Người dùng kể thêm đã bị trừ phí và đổi người nhận | Hai dữ kiện được xét, hủy câu CTX_R07 chưa gửi, kiểm lại truy hồi và lý do xét CTX_R06. |
| G13 | Sửa vai có bằng chứng làm HIGH chuyển MEDIUM | Giữ lịch sử cũ, ràng buộc lời sửa đúng chủ thể. Xét cấu hình trên bản mới. Khi bật, chạy ML trước khi hoàn tất. Khi tắt, đi Agent. |
| G14 | Câu bổ sung làm MEDIUM thành HIGH khi ML đang chạy | Không chờ hoặc ghi đè bằng kết quả ML cũ. Agent nhận phiên bản mới nhất. |
| G15 | Người dùng chọn không biết, bỏ qua hoặc gửi lại cùng phản hồi | Không coi là “không”, không cộng điểm, không hỏi lặp, không trừ hai lượt cho cùng ID. |
| G16 | Hết ba câu, vẫn thiếu dữ kiện quyết định | INCONCLUSIVE, ghi rõ thiếu gì. Không tạo câu thứ tư hay tự chuyển thành LOW. |
| G17 | Câu thứ ba giải quyết hết bất đồng | Kiểm lại D trước khi dừng. Không từ chối chỉ vì đã dùng hết lượt. |
| G18 | Agent lỗi, KN bắt buộc thiếu hoặc phản hồi KN trễ từ phiên bản cũ | Ghi lý do kỹ thuật hoặc bỏ phản hồi cũ, không dùng để xác minh. |
| G19 | ML bật, khoản A HIGH, khoản B MEDIUM | Khi ML bật, không dùng mức cao nhất để bỏ ML của B. Tách trace và giữ trạng thái chưa xong của hồ sơ. |
| G20 | Áp dụng được khuyến nghị phòng ngừa P nhưng D chưa đạt | Không suy “lừa đảo”, không dừng xác minh. Lưu riêng mã biện pháp và mã kết luận. |
| G21 | Nguồn tham chiếu đổi phiên bản hoặc đầu vào cùng nội dung nhưng khác chủ | Không tái sử dụng kết quả sai phạm vi, không đọc chéo dữ liệu. |
| G22 | Agent đề xuất nhãn hoặc điểm ngoài hợp đồng | CORE từ chối trường không có thẩm quyền. Không ghi nhãn từ Agent. |

## Kịch bản thực thi TEST_ONLY

Chạy từ gốc repo bằng `.venv/Scripts/python.exe -B docs/rulebase/v0.3/shadow_contract.py`. [Trình mô phỏng](shadow_contract.py) đọc bảng “Các mốc đối chứng”. Mỗi dòng là một phiên độc lập. Hậu tố b/c/d mở rộng cùng mục tiêu ở bảng đầu, tổng cộng 22 ca, 38 kịch bản. Không nhập mã sản phẩm.

### Đọc một dòng

Ban đầu đúng chủ, phiên mở, khoản A, revision 0, chưa có mức, không có khuyến nghị hay câu chờ, 0/3. Mỗi đầu vào điểm RB tạo snapshot v kế tiếp với bộ bằng chứng tổng hợp E tương ứng ở cột cuối, cùng chủ và khoản. E1 là đầu vào v1. Số là điểm RB tiêm trực tiếp, kể cả điểm biên chưa tạo được từ bảng luật. Hậu tố l có chứng cứ đủ L, x thiếu đầu vào M có thể hỏi, p yêu cầu chuyển ngay, r thay đích đang cần bảo vệ. B đổi sang khoản B, bắt đầu v1 của B. lost và outside mô phỏng lỗi đọc và ngoài miền.

- fM/fH/fL là kết quả ML hợp lệ và Fusion đề nghị MEDIUM/HIGH/LOW. Với fL, ML đánh giá thấp vì ngữ cảnh có thể là khấu trừ, Fusion đề nghị giảm, tín hiệu F05 vẫn phải đối chiếu. G06 còn hỏi được cách thu. G06b đã xác nhận thu ngoài, tín hiệu chưa bị bác, xử lý PENDING. timeout/invalid là lỗi ML.
- ok là Agent trả đủ căn cứ, CORE giả lập có policy TEST_ONLY cho trường hợp đồng thuận. Không cấp quyền giải quyết bất đồng. ?field là thiếu trường và hiển thị một câu, queue chỉ chuẩn bị câu phí. actor, time, source, recipient, fee lần lượt là vai, mốc, nguồn, thụ hưởng và cách thu. unknown giữ trường chưa biết, skip ở G15 bỏ qua trường hữu ích cuối. conflict, demo, need lần lượt là xung đột không giải được, nguồn mô phỏng và thiếu bằng chứng khi hết lượt. label là vi phạm hợp đồng. agentError/knError là lỗi thành phần bắt buộc.
- retry phát lại cùng ID, replay gửi lại phản hồi trước, clash trùng khóa khác nội dung, race là thao tác khác cùng revision cũ sau khi thao tác đầu thắng. lateML/lateKN/lateQ mang v1. denied sai chủ. closed trả lời sau đóng. reopen85 giả lập quyền mở phiên con bằng E2, giữ lượt.
- Đọc mốc từ phải sang trái. Sau dấu / là số lượt đã tiêu, trước đó là phiên bản, L/M/H là mức RB tạm cho tới khi CORE chốt. Dấu `+` hoặc `*` ngay trước mức là khuyến nghị thử đang hiệu lực cho đích cũ hoặc mới (P=Y). Thiếu dấu thì không có khuyến nghị. Ví dụ high+H1/0 là HIGH tạm, v1, 0 lượt, P đạt, chờ Agent. Dấu = yêu cầu giữ nguyên toàn bộ snapshot, chỉ ghi lý do loại hoặc phát lại.

Mặc định các ca dùng ML bật giả lập. Tiền tố off ghim cấu hình tắt cho cả phiên, missing là thiếu cấu hình, feature là lỗi đặc trưng nội bộ. Chỉ MEDIUM tắt rõ ràng mới phát NOT_RUN / DISABLED_BY_CONFIG và bỏ Fusion. HIGH luôn bỏ theo mức. LOW trượt L mà ML tắt không được đi tắt hoặc kết thúc LOW.

### Cổng và hành động tại từng mốc

Thứ tự **M P L D**. Y đạt, N không đạt, ? chưa biết hoặc chờ, - bỏ theo tuyến. Ghi đè ký tự P thành Y khi có `+` hoặc `*`. Nếu mức RB là L còn phải xác minh thì ký tự L giữ N. Ngoài P chỉ được thực hiện bước trong bảng. Mọi quyết định cuối đều giả lập. Không cho phép khóa ở bất cứ mốc nào.

| Mốc | M P L D | Trạng thái, lý do và bước cho phép |
|---|---|---|
| low- | -NY- | COMPLETED, CORE chốt LOW vì đủ L |
| broken / out | -??- / ---- | UNAVAILABLE do mất nguồn hoặc OUT_OF_SCOPE, không mức |
| ml / input | YN-? / NN-? | RUNNING gọi ML hoặc NEEDS_INPUT đã hỏi phần thiếu cho M |
| review / dispute | YN-? | RUNNING sau Fusion, phải rà Agent, dispute ghi bất đồng |
| direct | -N-? | RUNNING, MEDIUM tắt ML → Agent rà mức RB tạm |
| clarify / pending | -N-N / -N-N | NEEDS_INPUT nếu còn câu hữu ích, INCONCLUSIVE / POLICY_PENDING nếu chỉ còn thiếu quyền chốt |
| unavailable | ?N-N | UNAVAILABLE trước suy luận, giữ mức tạm, không hỏi trường hệ thống |
| high | -N-? | RUNNING bỏ ML, buộc Agent rà |
| ask / query | YN-N / -N-N | NEEDS_INPUT sau Agent, đã hiển thị đúng trường thiếu |
| queued / wait | YN-N / -N-N | RUNNING, chờ hiển thị hoặc xét trường khác sau UNKNOWN |
| error / fail | YN-N / -N-N | UNAVAILABLE theo thành phần lỗi, không chốt |
| hold / halt / stop | YN-N / YN-N / -N-N | INCONCLUSIVE do policy đang chờ, xung đột hoặc lý do dừng trong dòng, đóng phiên |
| done / final | YN-Y / -N-Y | COMPLETED, CORE chốt MEDIUM hoặc HIGH trên căn cứ đã rà |

**PASS từng dòng** cần khớp từng mốc theo thứ tự, gồm tuyến, phiên bản, mức, cổng, khuyến nghị và lượt. Sai một mốc là FAIL. Trace tối thiểu của phép thử gồm sự kiện và trạng thái sau bước, P trước chờ, Fusion khi hợp lệ, rà Agent, DISPLAY khi hiện, INVALIDATE khi thay, POLICY_PENDING khi cần, lý do loại với dấu =. G20 phải có KEEP → REPLACE → REMOVE. Hợp đồng đầy đủ còn yêu cầu [trace mục 5](07-routing.md), kiểm locator, quan hệ sửa, phụ thuộc nguồn và thay đổi KN trên chính E của từng ca. Các phần này cần kiểm lại khi tích hợp, ngoài phạm vi mô phỏng hiện tại.

### Các mốc đối chứng

| ID | Đầu vào theo thứ tự | Mốc kỳ vọng cùng thứ tự | Bằng chứng có thể đổi kết quả hoặc giới hạn cần giữ |
|---|---|---|---|
| G01 | 19l | low-L1/0 | E1 xác nhận khấu trừ duy nhất, đủ L. Có yêu cầu khác thì xét G02 |
| G02 | 19 fM ?fee | mlL1/0 reviewL1/0 askL1/1 | E1 thiếu cách thu. Cần tin phân biệt nộp ngoài với khấu trừ |
| G02b | off19 | unavailableL1/0 | E1 còn yêu cầu chưa rõ, L trượt. Ngoại lệ tắt ML của MEDIUM không áp dụng cho LOW |
| G03 | lost | broken1/0 | E1 bị cắt mất đoạn quyết định, bỏ điểm 0. Cần khôi phục đoạn gốc |
| G03b | outside | out1/0 | E1 ngoài miền, chỉ xét lại khi có nội dung đầu tư |
| G04 | 20 fM ok | mlM1/0 reviewM1/0 doneM1/0 | E1 vai được ủy quyền rõ, đã soát phản chứng |
| G04b | 79 fM ok | mlM1/0 reviewM1/0 doneM1/0 | Như G04, sát biên HIGH |
| G04c | off60 ok | directM1/0 pendingM1/0 | E1 F05 đủ rõ. Agent rà ngay, chưa có quyền chốt mức thiếu ML |
| G04d | off60p ?recipient | direct+M1/0 clarify+M1/1 | E1 yêu cầu chuyển ngay, chưa rõ vai người nhận. Giữ P khi hỏi |
| G05 | 60 fH ?recipient | mlM1/0 reviewM1/0 askM1/1 | E1 đòi nộp, thiếu người nhận. Cần chỉ dẫn gắn đúng bên |
| G06 | 60 fL ?fee 19l | mlM1/0 disputeM1/0 askM1/1 low-L2/1 | E1 đòi nộp theo lời kể. E2 điều khoản và chỉ dẫn xác nhận chỉ khấu trừ, hết căn cứ cũ và đủ L trên snapshot mới |
| G06b | 60 fL ok | mlM1/0 disputeM1/0 holdM1/0 | E1 nộp ngoài rõ, không còn trường nào cần hỏi. Chờ policy, ghi bất đồng |
| G07 | 30x 30 fM ok | inputM1/1 mlM2/1 reviewM2/1 doneM2/1 | E1 thiếu đoạn bắt buộc cho M. E2 bổ sung nguyên văn đúng khoản |
| G08 | 60p timeout | ml+M1/0 error+M1/0 | E1 yêu cầu nộp ngay còn hiệu lực. Chỉ retry ML hợp lệ mới có thể đi tiếp |
| G08b | 60 invalid | mlM1/0 errorM1/0 | Score sai kiểu, cần kết quả hợp lệ |
| G08c | missing60 | unavailableM1/0 | Không xác định được cấu hình bắt buộc. E1 vẫn đủ căn cứ RB, không đi tắt |
| G08d | feature60 | unavailableM1/0 | Thiếu đặc trưng nội bộ của ML, E1 còn giá trị. Không hỏi người dùng |
| G09 | 80 ok | highH1/0 finalH1/0 | E1 đủ liên kết và phản chứng đã giải quyết, kiểm biên |
| G09b | 85p ok | high+H1/0 final+H1/0 | E1 C01 đòi chuyển ngay, Agent xác nhận cùng quyền rút |
| G09c | 95p ok | high+H1/0 final+H1/0 | E1 C02 hai nghĩa vụ khác nhau, yêu cầu sau còn hiệu lực |
| G10 | 85 ?actor conflict | highH1/0 queryH1/1 stopH1/1 | E1 có lời hủy chưa rõ vai, phản hồi chỉ nhắc lại xung đột cũ. Chỉ nguồn có thẩm quyền mới xử lý được xung đột |
| G11 | 90 demo | highH1/0 stopH1/0 | E1 C09 chỉ có T04 giả lập. Cần nguồn độc lập đúng hiệu lực để xác minh thật |
| G12 | 30 fM queue 30 fM ?recipient | mlM1/0 reviewM1/0 queuedM1/0 mlM2/0 reviewM2/0 askM2/1 | E1 có F04 riêng, cách thu phí chưa rõ. E2 sửa phí, có hai chỉ dẫn thay thế, KN đổi đích, chưa rõ vai |
| G12b | 30 fM ?fee 30 fM ?recipient | mlM1/0 reviewM1/0 askM1/1 mlM2/1 reviewM2/1 askM2/2 | Như G12 nhưng đã thấy câu phí, thay câu vẫn mất lượt |
| G12c | 60 fM ?fee 30 fM conflict | mlM1/0 reviewM1/0 askM1/1 mlM2/1 reviewM2/1 haltM2/1 | E2 trái tin gốc, treo F05 đang tranh chấp, F04 riêng còn căn cứ. Thiếu chỉ dẫn trước cho O10, cần nguồn độc lập |
| G13 | 85 ?actor 60 fM ok | highH1/0 queryH1/1 mlM2/1 reviewM2/1 doneM2/1 | E2 đối chiếu độc lập sửa vai người hứa gốc, mất C01, còn F05 |
| G13b | off85 ?actor 60 ok | highH1/0 queryH1/1 directM2/1 pendingM2/1 | E2 có nguồn độc lập bác vai người hứa. Mất C01, còn F05. Giữ cấu hình tắt và lượt đã dùng |
| G14 | 60 85 lateML ok | mlM1/0 highH2/0 = finalH2/0 | E2 thêm cam kết gốc cùng quyền rút. ML v1 bị loại |
| G15 | 85 ?actor retry unknown replay clash race ?time skip | highH1/0 queryH1/1 = waitH1/1 = = = queryH1/2 stopH1/2 | E1 thiếu người hủy và thời điểm. Không biết vai, sau đó bỏ qua mốc. Chỉ căn cứ mới xác nhận được |
| G16 | 85 ?actor unknown ?time unknown ?source unknown closed reopen85 need | highH1/0 queryH1/1 waitH1/1 queryH1/2 waitH1/2 queryH1/3 stopH1/3 = highH2/3 stopH2/3 | E1 thiếu vai, mốc, nguồn. E2 bổ sung tự nguyện có mốc nhưng vẫn thiếu vai. Không cấp lượt |
| G17 | 85 ?actor unknown ?time unknown ?source 85 ok | highH1/0 queryH1/1 waitH1/1 queryH1/2 waitH1/2 queryH1/3 highH2/3 finalH2/3 | E2 tin gốc ở câu ba giải quyết cả vai, mốc và nguồn |
| G18 | 85p agentError | high+H1/0 fail+H1/0 | E1 còn yêu cầu nộp ngay. Cần Agent hoạt động lại |
| G18b | 85 knError | highH1/0 failH1/0 | KN bắt buộc thiếu, cần khôi phục đúng nguồn |
| G18c | 85 95 lateKN lateQ ok | highH1/0 highH2/0 = = finalH2/0 | E2 thêm nghĩa vụ mới, chỉ dùng truy hồi và câu hỏi v2 |
| G19 | 85 ?actor unknown B60 fM ?recipient | highH1/0 queryH1/1 waitH1/1 mlM1/1 reviewM1/1 askM1/2 | E1A cần vai người hủy, E1B cần người nhận. Hai khoản còn mở, dùng chung lượt |
| G20 | 85p ?actor 85p 85r 19l | high+H1/0 query+H1/1 high+H2/1 high*H3/1 low-L4/1 | E1 đòi chuyển ngay, E2 bổ sung vai giữ P, E3 đổi đích thay P, E4 hủy hợp lệ mọi yêu cầu và đủ L |
| G21 | 85 85 lateKN denied ok | highH1/0 highH2/0 = = finalH2/0 | E2 thay nguồn đối chiếu, cùng nội dung khác chủ không được đọc |
| G22 | 85 label | highH1/0 failH1/0 | Agent chèn điểm ngoài hợp đồng. Cần trả lại đúng cấu trúc |

## Báo cáo nghiệm thu

1. **LOW.** Đo số ca rủi ro thực trong các ca cho qua chia tổng ca cho qua có nhãn, và số ca rủi ro bị cho qua chia tổng ca rủi ro có nhãn. Báo tỷ lệ hồ sơ đủ L và phần không có nhãn. Kiểm riêng ca có tín hiệu ẩn, ngoài miền, thiếu nguồn và văn bản bị cắt.
2. **MEDIUM.** Báo riêng NOT_RUN do cấu hình, không đưa vào mẫu số lỗi suy luận hoặc chất lượng model. Đo đầu vào ML hợp lệ, lỗi dịch vụ, bất đồng RB/ML, tỷ lệ sai trước và sau Fusion, số ca được sửa và số ca sai mới. Tách kiểm giả lập khỏi chạy model thật. Khi hoãn ML ghi NOT_EVALUATED cho chất lượng ML/Fusion.
3. **HIGH.** Đo tỷ lệ vào Agent, tỷ lệ bỏ ML đúng, phần đủ không cần hỏi, ca có phản chứng được giải quyết và ca bình thường bị nâng sai. Tách cảnh báo phòng ngừa khỏi kết luận cuối.
4. **Agent và trace.** Số câu trung bình và p95, câu đã có đáp án vẫn bị hỏi, dữ kiện mới chưa được xét, truy hồi sai phiên bản, phản hồi trễ, lý do dừng, tỷ lệ hết lượt, thời gian máy p50/p95 tách thời gian chờ người dùng. Ghi thay đổi từng ca trước và sau sửa lời khai.
5. **Toàn luồng.** Sau khi từng nhánh đạt, báo ma trận nhầm lẫn trên hồ sơ, precision, recall, FPR (số ca lành bị cảnh báo nhầm trên tổng ca lành), tỷ lệ không kết luận, lỗi kỹ thuật và độ phủ. Báo riêng theo kênh và theo quyền dùng dữ liệu. Không loại ca chưa kết luận khỏi báo cáo gốc. Không cộng nhiều mốc của cùng hồ sơ như các mẫu độc lập.

**Điều kiện chặn tích hợp.** Không chấp nhận bỏ bước bắt buộc, kết luận từ dữ liệu lỗi, Agent tự chốt nhãn, vượt ba câu, dùng nhầm phiên bản hoặc thiếu trace cho quyết định. Phải qua hết đối chứng logic. Ngưỡng bỏ sót khi cho qua và báo nhầm thực địa cần chủ dự án duyệt trên dữ liệu đại diện trước khi mở nhánh LOW. Không dùng 22 ca này để tuyên bố độ chính xác thực tế.
