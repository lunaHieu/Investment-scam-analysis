# B13 — Sửa liên kết đầu vào cho 188 hồ sơ

Phiếu 188 ca khóa trước khi sửa tại a9c7646. Bộ 240 đầu vào giữ nguyên hash đã khóa ở b4f5818. Source kiểm cuối 3fa606b. Branch feature/b13-ai-integration.

## Kết quả

188/188 ca E3 hết FEATURE_ERROR và giữ đủ các khoản có tên trước sửa. Trên E3/E5/E6, 225 ca định tuyến đều không còn FEATURE_ERROR. 15 câu KN được chạy bằng R0_FTS/R1/R2 trên PostgreSQL 17.12 và pgvector 1.0.0. Các cấu hình sản phẩm mặc định giữ tắt. Không gọi API ngoài, không sửa checkout của Anti.

Các vế văn bản được giữ dưới trường input_evidence riêng trong đánh giá khoản. Trường này cung cấp văn bản cho classifier và giữ vị trí trên nguồn gốc. Bằng chứng kích hoạt luật vẫn theo điều kiện từng luật. Classifier lấy văn bản hiện tại theo snapshot. Câu trung tính không mở khoản mặc định. Câu cam kết chưa có khoản rõ ràng được giữ để xử lý ngữ cảnh. Hai khoản nối bởi và/còn/nhưng/với được tách trước khi đánh giá và gắn vị trí. Trường mới được khôi phục từ snapshot, snapshot cũ thiếu trường vẫn được đọc.

So sánh input_evidence không tham gia phép so sánh dữ kiện quyết định của Rulebase. Điều này giữ việc chỉ bổ sung ngữ cảnh đi qua Agent mà không gọi lại ML. Khi đánh giá lại CaseInput đã sửa, classifier lấy đúng văn bản và snapshot mới.

## Từng ca còn lệch

| ID | Cấu hình còn lệch | Nguyên nhân |
|---|---|---|
| B13-181 | E2, M1 | Classifier vẫn đồng thuận MEDIUM với Rulebase, chưa kiểm được nhánh bất đồng |
| B13-184 | E2, M1 | Biến thể C03 vẫn đồng thuận sau khi dùng văn bản đúng khoản |
| B13-187 | E2, M1 | Cùng họ C03, kỳ vọng bất đồng chưa đạt |
| B13-190 | E2, M1 | Câu phụ không làm M1 đổi sang mức khác Rulebase |
| B13-193 | E2, M1 | Biến thể C03 cuối vẫn cùng mức MEDIUM |
| B13-240 | R0_FTS | Vế tài khoản nhận tiền bán chứng chỉ quỹ mở thiếu căn cứ Top 20, kết quả PARTIAL |

Cả năm ca C03 đã đạt kỳ vọng nhánh bất đồng ở E3/E5/E6 dùng M2. B13-240 đạt FULL ở R1/R2. Bộ chấm giữ exit 1 vì sáu ID còn lệch ở các cấu hình đối chứng. Các bản khóa và kỳ vọng không bị thay để đạt điểm.

## Kiểm chứng

Các ca phát triển kiểm thông báo giờ hỗ trợ, khoản có tên nhưng chưa khớp luật, hai khoản ở hai nguồn, hai khoản trong một câu, cam kết ở tin riêng và khôi phục input_evidence. Kiểm hồi quy phát hiện việc thêm locator làm đổi phép so sánh ngữ cảnh. Đã sửa để giữ nguyên số lần inference trong câu trả lời chỉ bổ sung ngữ cảnh.

Bốn bài PostgreSQL trên source 3fa606b đạt, gồm R0/R1/R2, E5/E6 dùng encoder BGE nội bộ, API M2 với replay/timeline và Chrome tích hợp. Bộ kiểm kiến trúc và hồi quy Python ghi ở phần cập nhật cuối bên dưới. Các bài đo hoạt động dùng dữ liệu tổng hợp có liên quan, chưa cung cấp cỡ mẫu độc lập cho nghiệm thu chất lượng AI.

## Bàn giao

- [Trước và sau cho 188 hồ sơ](B13_FEATURE_BINDING_188.csv)
- [Kết quả 240 ca theo từng cấu hình](B13_FEATURE_BINDING_240.csv)
- [Phiếu kỳ vọng khóa trước sửa](../tests/fixtures/delivery_b13_feature_binding/lock.json)

Raw evidence tại reports/local/b13-binding, các file matrix-3fa.jsonl, profiles-3fa.jsonl, kn-3fa.json, unit-3fa.log và pg-3fa/pytest.txt. Source git archive nằm ở cùng thư mục dưới 3fa606b. Các lần chạy e11ca79, d170b4e, 836992f giữ để chẩn đoán, không dùng thay source kiểm cuối.

Cải thiện tiếp theo là đánh giá độc lập về tham chiếu mơ hồ giữa nhiều khoản và các cách diễn đạt mới. Phạm vi đã kiểm có giới hạn ở bộ 240 ca cùng ca phát triển/hồi quy. Cổng chất lượng toàn B13 vẫn mở.

Kiểm cuối trên 3fa606b có 4.885 test Python đạt, 5 skip tùy chọn, 496 bài integration không thuộc lệnh unit. Hai cảnh báo sklearn có sẵn. Kiểm kiến trúc PASS.
