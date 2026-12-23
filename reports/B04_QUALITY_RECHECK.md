# B04 — rà soát lại chất lượng
19/12/2026 · **CHANGES_REQUIRED** trên source103ada5. Chỉ review, chưa sửa product source. [Kết quả máy đọc](B04_QUALITY_RECHECK.json), [32đối chứng](../tests/fixtures/delivery_b04_quality_recheck/cases.json), [lock](../tests/fixtures/delivery_b04_quality_recheck/lock.json).

## Nhận định
B04 có encoder/index thật và metric cũ tái lập đúng, nhưng **chưa nên nghiệm thu trọn khối về chất lượng**. Có3vấn đề Important và điểm yếu lớn của BGE khi câu hỏi tiếng Việt không dấu. Không phát hiện Critical trong phạm vi lần kiểm, không suy ra hệ thống không còn lỗi.

3.799PASS là hồi quy toàn dự án, không phải3.799ca chất lượng embedding. B04 khi bàn giao có29unit/5PG; ranking chỉ trên26tóm tắt/55câu với nhãn sơ bộ. Không dùng số test tổng để thay cho cỡ mẫu đánh giá retrieval.

## Đối chứng mới, khóa trước chạy
32query:20bản bỏ dấu từ20câu gốc và12câu tình huống mới. Giữ corpus/model/gold; đúng profile và vector corpus cũ, canary trước/sau.5cặp BGE gọi lại bằng worker mới cho cùng hiện tượng, không chỉ đọc cache.

| Đủ điều khoản trong3kết quả đầu | BGE-M3 | Gemini Embedding2 |
| --- | --- | --- |
|20câu gốc có dấu, tái lập metric cũ|20/20|20/20|
|20câu tương ứng bỏ dấu|**3/20**|**20/20**|
|12câu tình huống mới|10/12|12/12|

Recall điều khoản@3 của BGE ở nhóm bỏ dấu19,23%;2câu còn thiếu ngay cả trong top20. Đây là điểm yếu quan sát của cấu hình hiện tại, chưa đủ quy nguyên nhân cho riêng tokenizer hoặc suy cho mọi tác vụ BGE. Gemini phù hợp hơn trên tập stress này; chưa là qualification cho toàn bộ dữ liệu kênh thật.

20câu bỏ dấu là các cặp biến đổi, không phải20case độc lập.12câu mới dùng nhãn sơ bộ theo corpus. S04 không chỉ rõ phạm vi tố tụng hình sự nên cần review nhãn; không lấy exact-ID match làm kết luận pháp lý. Cả hai model tìm đủ tập dự kiến ở S04, nên lưu ý này không đảo các lỗi đã thấy.

## Ba vấn đề còn tồn tại
### B04-Q1 · Important — resume đồng thời làm mất ngân sách
[EmbeddingRunCache](../src/eng01/infrastructure/knowledge_embeddings.py) chỉ khóa trong từng instance, không độc quyền run giữa process. Hai cache resume cùng snapshot có thể mỗi bên dành1call/100bytes rồi ghi đè: thử mô phỏng lưu1call/100bytes thay vì2/200. Vector/checkpoint cũng có thể ghi mất nhau. Mô phỏng không gửi request mạng.

Cần khóa độc quyền run bằng cơ chế OS trước khi đọc snapshot/tạo provider, nhả khi kết thúc hoặc tiến trình chết; process thứ hai fail trước khi gửi. Chỉ thêm finally/save không xử lý lost update. Vị trí175–205, CLI67–79.

### B04-Q2 · Important — Ctrl-C chưa vô hiệu worker ở mọi consumer
[LocalBgeProvider](../src/eng01/infrastructure/knowledge_embeddings.py) bắt Exception ở _receive/_encode; KeyboardInterrupt thoát ra mà chưa đóng provider. Tái hiện: ngắt chờ A → broken=False → caller bắt ngắt/gọi B → B nhận vector hợp lệ của A, tổng2dispatch.

CLI hiện có finally đóng worker, nên lỗi này ảnh hưởng consumer trực tiếp phục hồi và tái sử dụng instance. Không có bằng chứng các metric cũ đã bị lỗi này. Cần đóng/vô hiệu trên mọi ngắt rồi giữ KeyboardInterrupt lan truyền; kiểm cả trước/sau dispatch. Vị trí137/152.

### B04-Q3 · Important — ranh giới index chưa biết profile query
[PostgresVectorIndex.search](../src/eng01/infrastructure/knowledge_index.py) nhận bare tuple. Nó kiểm bundle và chiều/L2 nhưng không nhận profile hash của query; hai không gian khác nhau cùng chiều không phân biệt được.

Đã stage index và truyền query thuộc profile khác trong đối chứng2D trên PostgreSQL thật; vẫn trả kết quả. Đây là kiểm contract, không phải sự cố cross-model trong luồng hiện hành. CLI dùng một provider nên chưa thấy nhiễm, nhưng cần query kèm profile hash và bị từ chối khi lệch trước B05. Vị trí32.

Q1/Q2 do reviewer độc lập mới tái hiện; Q3 do executor kiểm thêm trên PG. Reviewer không truy cập credential/model/API. Đây là review mới do owner yêu cầu, không phải tuyên bố review cũ đã sạch mọi lỗi.

## Kiểm lại cách đo
Các metric20/20,21/23,22/23 cũ được tính lại trực tiếp từ vector/bundle và **khớp báo cáo**, không thấy số bị dựng. Tuy nhiên:

- Top20 trên corpus26đoạn là lọc khá rộng, không đủ làm cổng chất lượng mạnh.
- Cosine không đảm bảo có đáp án: BGE có probe thiếu căn cứ đạt0,685 trong khi một câu có căn cứ chỉ0,296; Gemini tương ứng0,810 và0,725. Đó là chồng lấn score, không phải ngưỡng đã hiệu chỉnh.
-12probe thiếu căn cứ cũ chưa có no-answer decision ở B04. Đã công bố thuộc B05, không đếm thành lỗi phân loại mới.
- Gemini hơn một câu ở23câu cũ chưa đủ chọn winner tổng quát; nhóm không dấu mới bổ sung bằng chứng đáng chú ý.
- Không rà lại hiệu lực/quyền của mọi nguồn pháp luật trong lần này; corpus vẫn26tóm tắt, không phải toàn văn.

## Từng ca BGE còn thiếu
Gemini không có ca thiếu exact-reference-set trong32query. BGE thiếu17bản không dấu và2tình huống:

| Ca | Cần | Top3 thực tế | Thiếu |
| --- | --- | --- | --- |
| U-B04-02 | sec-71, sec-72 | sec-71, ent-27, invest-7 | sec-72 |
| U-B04-03 | civil-127, civil-131 | electronic-9, sec-72, electronic-11 | civil-127, civil-131 |
| U-B04-04 | criminal-174 | civil-127, electronic-9, ent-27 | criminal-174 |
| U-B04-05 | criminal-290 | electronic-11, civil-131, electronic-9 | criminal-290 |
| U-B04-06 | procedure-87, procedure-99 | procedure-144, electronic-11, consumer-37 | procedure-87, procedure-99 |
| U-B04-07 | procedure-144, procedure-145 | electronic-11, procedure-99, electronic-9 | procedure-144, procedure-145 |
| U-B04-08 | sec-12 | sec-72, ent-27, invest-7 | sec-12 |
| U-B04-09 | sec-134 | criminal-290, civil-131, criminal-174 | sec-134 |
| U-B04-11 | consumer-3 | electronic-9, electronic-11, sec-72 | consumer-3 |
| U-B04-13 | consumer-10 | procedure-144, electronic-11, civil-127 | consumer-10 |
| U-B04-14 | electronic-8 | criminal-290, consumer-37, consumer-3 | electronic-8 |
| U-B04-15 | electronic-9 | civil-127, civil-131, invest-7 | electronic-9 |
| U-B04-16 | electronic-10, electronic-11 | procedure-145, procedure-144, civil-127 | electronic-10, electronic-11 |
| U-B04-17 | invest-51, invest-7 | sec-72, invest-7, civil-127 | invest-51 |
| U-B04-18 | digital-46 | consumer-3, ent-27, electronic-9 | digital-46 |
| U-B04-19 | digital-47 | consumer-3, civil-131, criminal-290 | digital-47 |
| U-B04-20 | pilot-7 | electronic-11, electronic-9, civil-127 | pilot-7 |
| S10 | pilot-7, sec-70 | pilot-7, digital-47, sec-72 | sec-70 |
| S11 | electronic-10, electronic-8 | electronic-9, electronic-10, procedure-99 | electronic-8 |

S10 thiếu vế thẩm quyền chứng khoán khi so hai thị trường. S11 tìm điều kiện bản gốc nhưng thiếu nguyên tắc giá trị pháp lý. Không sửa gold/model sau khi mở tập. Tập này nay đã mở; nếu dùng để tối ưu sau thì chuyển thành dev, cần tập xác nhận mới.

## Bằng chứng và giới hạn
Đã kiểm29unit B04; fault probes;1counterexamplePG thật; tái lập metric cũ;64queryencode mới và canary; thêm5cặp sanity BGE. Gemini gặp ConnectionReset/timeout, tiếp tục có kiểm checkpoint/canary trong giới hạn80calls/100.000bytes của audit. Counters cuối trong JSON; không đếm partial run làPASS.

Các đối chứng dùng nhãn sơ bộ; không có human legal adjudication độc lập, không phải ngữ liệu kênh thật. BGE vẫn là candidate có giới hạn; chưa dùng làm fallback không dấu. Không đổi luật/classifier/default index hoặc source Anti.

## Đề xuất một block sửa tiếp theo
Sửa trọn Q1–Q3: exclusive run lock; worker fail-closed khi bị ngắt; query DTO có profile hash. Khóa đối chứng mới cho concurrency/ngắt/cùng chiều khác profile, kiểm hồi quy và PG trên commit, commit nhỏ rồi báo một lần. Không thêm framework hoặc train lại encoder để che khoảng yếu.

Ưu tiên Gemini làm ứng viên tiếng Việt theo evidence hiện có; B05 cần no-answer/partial và hybrid trước khi bật default. Chưa nối B05 hoặc tự bật production trong lần review.

## Change Ledger
Chỉ thêm tập đối chứng/lock và báo cáo review; cập nhật nhận định hiện hành ở tài liệu bàn giao. Product source không đổi so với103ada5. Chưa sửa ba vấn đề được nêu.

## Cập nhật sau duyệt sửa Q1–Q3
Các mô tả lỗi trên là lịch sử source103ada5. Production source0df5fb8 đã sửa ba lỗi; kiểm lại trên6499f2a đạt3.824test không DB và140test PostgreSQL/pgvector, không còn blocker Docker. Xem [báo cáo sửa](B04_FIX_ACCEPTANCE.md). Metric và19ca BGE thiếu giữ nguyên; không nâng quality/activation theo số test phần mềm.
