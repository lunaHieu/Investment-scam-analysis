# B13 — Kết quả tích hợp AI ngoại tuyến

**Quyết định giữ cấu hình mặc định tắt.** Đã chạy các cấu hình nội bộ với Rulebase, classifier, Agent và truy xuất. Cổng phần mềm 240/240 chưa đạt. Tập dữ liệu hiện có chưa đủ cho quyết định bật AI. Source đánh giá chính là `7cdf191`. Kiểm đối soát đóng góp của M1 tại `6f0fdd6`.

| Phần | Đã đo hoặc kiểm | Giới hạn |
|---|---|---|
| B13.01 | Khóa file ONNX, tokenizer, calibration và bundle M1 theo hash. Tải cục bộ | Bản chạy thử dùng dependency có sẵn |
| B13.02 | Rulebase v0.3, thử tổ hợp C01–C10 và đối chứng phủ định, nhiều khoản, giao dịch mô phỏng | 240 ca là hồi quy tổng hợp có liên hệ với fixture cũ |
| B13.03 | M1 và M2 thật qua port theo khoản và snapshot. Sửa nguồn văn bản cũ khi khôi phục hoặc sửa hồ sơ | 188 ca có ít nhất một khoản thiếu đoạn văn bản đủ điều kiện chấm |
| B13.04 | F0 giữ vùng bất định [0,42; 0,58], gọi Agent và lưu trạng thái. Đối soát 166 log-odds tuyến tính M1, sai số tối đa bằng 0 | Thiếu tập fit riêng hoặc cặp dự đoán out-of-fold hợp lệ để so F1/F1-R. E4 chưa chạy |
| B13.05 | BGE-M3 cục bộ, PostgreSQL 17.12 và pgvector 1.0.0. So R0_FTS/R1/R2 trên cùng corpus, 15 câu KN trong tập khóa | R2 đạt cả 15 câu. Trong 17 câu kèm theo của fixture cũ còn CL-23. Ngưỡng 200/60/150 chưa được chứng minh |
| B13.06 | Agent giữ căn cứ theo khoản, xử lý bất đồng, yêu cầu bổ sung, kết quả chưa chốt và đọc lại snapshot | Chưa có 200 nhóm hội thoại độc lập mới |
| B13.07 | E6 gọi đường diễn giải sau khi lưu CORE. Trên 225 hồ sơ, 393 kết quả theo khoản dùng mẫu dự phòng, 3 dùng KN đã có. Hồi quy riêng kiểm đường sinh hợp lệ với provider giả lập | Tập 240 chưa thực sự kích hoạt lượt sinh hợp lệ ở E6. Chất lượng provider thật chưa đo |
| B13.08 | Kiểm HTTP có M2 với token chủ hồ sơ, replay, timeline trên PostgreSQL. Kiểm FE typecheck/build, 45 test Node, Chrome quản trị và luồng tích hợp | Browser dùng profile vận hành đã có. Chưa có chứng cứ cho toàn bộ 22 chức năng khi bật AI thực trong cùng một phiên |
| B13.09 | Khóa 240 ID tại `b4f5818`. Chạy 225 hồ sơ qua E0/E1/E2/E3/E5/E6 và 15 câu KN qua 3 chế độ. Từng hồ sơ có kết quả theo cấu hình | E0 đối chiếu hành vi CORE với classifier tắt. E5/E6 dùng store phiên trong bộ nhớ và index PostgreSQL. Kiểm API/DB thật thực hiện riêng |
| B13.10 | 300 yêu cầu HTTP E3 có M2 ở concurrency 2 trong 30 lô, 1.000 yêu cầu API không model, 2 bài phục hồi. Đo theo commit | 300 lượt sử dụng lại đầu vào tổng hợp. Không suy tỷ lệ chất lượng AI từ số lượt tải |

## Sai lệch

B13-181, B13-184, B13-187, B13-190 và B13-193 đều thuộc họ C03. Nội dung bằng chứng trong 5 biến thể cho điểm M1 khoảng 0,670 và M2 khoảng 0,674. Cả hai đề xuất MEDIUM, trùng với Rulebase. Mục tiêu kiểm nhánh bất đồng của 5 ca chưa đạt. Các ID khác trong nhóm đã đi qua nhánh bất đồng. Giữ nguyên nhãn, số lượng và đoạn đầu vào đã khóa.

B13-240 (CL-15) kỳ vọng FULL. R0_FTS trả PARTIAL do thiếu căn cứ Top 20 cho vế tài khoản nhận tiền bán chứng chỉ quỹ mở. Vế về chứng cứ điện tử có điều khoản. R1 và R2 tìm đủ hai vế.

Ngoài các oracle trên, 188/225 hồ sơ có ít nhất một target trả FEATURE_ERROR ở cả E2/E3/E5/E6. Khi extractor không cung cấp đoạn bằng chứng có thể gắn với target hiện tại, classifier từ chối đầu vào. Hiện CORE chuyển sang UNAVAILABLE. Hiện tượng này bao gồm DEFAULT_TARGET do câu trung tính tạo thêm. Một hồ sơ vẫn có thể có khoản khác đã được đánh giá. Danh sách ID đầy đủ theo profile nằm trong `feature_errors` của tệp kết quả. Vì vậy 234 ID còn lại chỉ đạt các đối chiếu đã ghi trong phiếu.

## Chất lượng và vận hành

Hai tập gold đã được dùng để so model trước B13. Tập t166 trùng 166/166 văn bản với test của v3. Tập adv48 có 30 ca âm và 18 ca dương. Tập vi36 trùng 23 ca với train/validation/calibration. B13 chỉ sử dụng t166/adv48 cho hồi quy. Tại 0,58, M2 bỏ sót 8/38 dương và báo nhầm 1/128 âm trên t166, bỏ sót 1/18 dương và báo nhầm 0/30 âm trên adv48. Chi tiết từng sai lệch theo dòng dữ liệu, xác suất, Brier và ECE nằm trong JSON. CPU P95 của M2 vượt 50 ms trên cả hai tập. Chưa đạt G3.

E3 qua HTTP có 0 lỗi trong 300 yêu cầu, P95 khoảng 219 ms, cận trên 95% khoảng 235 ms. API không model có 0 lỗi trong 1.000 yêu cầu, P95 khoảng 68 ms, cận trên 95% khoảng 76 ms. Các số này áp dụng cho cấu hình máy và workload đã chạy. Tất cả benchmark dùng dữ liệu nội bộ và DB thử riêng.

## Minh chứng và chạy lại

- [Phiếu kỳ vọng, kết quả và lý do từng ca](B13_CASE_RESULTS.csv)
- [Metric, trạng thái, ID thiếu đầu vào và hash các kết quả gốc](B13_RESULTS.json)
- [Đối chiếu nhóm dữ liệu](B13_DATA_AUDIT.json)
- [Danh mục đã khóa](../tests/fixtures/delivery_b13/lock.json)
- [Cấu hình ONNX nội bộ](../docs/adr/020-local-onnx-inference.md)

Trong checkout sạch, dùng Python của dự án với `PYTHONPATH=src;.`. Chạy `scripts/evaluate_b13.py --artifacts <ml_vi_v3> --out <matrix.jsonl>`. Hai test `tests/test_b13_profiles_postgres.py` và `tests/test_b13_retrieval_postgres.py` chạy qua `scripts/check_core021.py` với đường dẫn artifact cục bộ theo phần đầu mỗi test. `scripts/check_b13_results.py --matrix <matrix.jsonl> --profiles <profiles.jsonl> --kn <kn.json> --out <cases.csv>` kiểm đủ dòng và trả exit 1 khi phát hiện ca lệch. File kết quả thô nằm tại `reports/local/b13/`. Các test kiểm việc chạy được có thể xanh trong khi bộ chấm kết quả báo đỏ.

Để chốt chất lượng cần nhóm dữ liệu tiếng Việt độc lập đủ quyền theo B00, bộ fit fusion tách riêng và xử lý đầu vào chưa gắn được với khoản. Giữ nguyên tập khóa cho hồi quy. Quyết định bật cấu hình thật thuộc G4.


## Kiểm trên commit

Checkout từ git archive tại 7cdf191 chạy 4.879 test ngoài DB đạt, 5 skip, 2 cảnh báo thư viện và kiểm kiến trúc đạt. Bốn bài PostgreSQL dành riêng cho B13 đạt, gồm latency HTTP, 3 chế độ retrieval, E5/E6 và HTTP M2. Hồi quy PostgreSQL tại 6f0fdd6 có 412 đạt, 22 skip theo cấu hình. Hai bài Chrome và hai bài restore cũng chạy riêng, 4/4 đạt. Bộ chấm 1.395 dòng kết quả phát hiện 6 ID lệch.
