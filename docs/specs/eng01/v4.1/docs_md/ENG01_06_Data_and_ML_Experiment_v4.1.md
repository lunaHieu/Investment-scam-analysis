# ENG01 — Dữ liệu và thực nghiệm học máy v4.1

## 1. Trạng thái và câu hỏi nghiên cứu

ENG01 sàng lọc lời mời đầu tư trực tuyến từ văn bản, URL và chất lượng nguồn được khai báo. Nghiên cứu cần đo khả năng phân biệt nội dung rủi ro với nội dung hợp lệ có cách nói tương tự, nhất là khi đổi chiến dịch, tên miền, nguồn và thời gian. Tài sản số, forex hoặc một nền tảng cụ thể không tự là nhãn lừa đảo.

Prototype v4.1 có 5 màn hình User và 17 màn hình Admin dùng chung dữ liệu trong tab. M0 chạy quy tắc JavaScript; M1–M3, calibration và model serving chưa chạy. Candidate KB chưa tham gia retrieval. Feedback, P2 và thao tác Admin không sửa P1. Contract canonical vẫn là `eng01-response.4.0`; phiên bản giao diện là v4.1.

16.202 bản ghi, tập 838 mẫu, Macro-F1=0,706, AP=0,764 và Brier=0,184 trong v3 giữ trạng thái LEGACY_UNVERIFIED. Chưa có corpus, predictions, split hoặc run log để xác nhận. Mười tình huống tổng hợp và CSV mẫu của prototype chỉ là fixture phần mềm, không phải benchmark.

## 2. Đơn vị dữ liệu và nhãn

Một mẫu nghiên cứu là snapshot nội dung tại thời điểm quan sát. Với hội thoại, quy định cửa sổ chỉ gồm thông tin đã có trước P1. Câu trả lời xác minh, kết luận thẩm duyệt và sự kiện sau P1 không được đưa ngược vào đặc trưng.

| Thành phần | Trường tối thiểu | Điều kiện |
|---|---|---|
| Manifest | dataset_id, revision, source, rights_ref, collected_at, sha256 | Có quyền đúng mục đích; hash khớp dữ liệu. |
| Mẫu | sample_id, observed_at, text_ref, URL, language, channel, quality_flags | Lược dữ liệu riêng; không dùng tên tệp làm feature. |
| Nhãn | y_binary, pattern_labels, evidence_refs, annotator, adjudication | scam/non_scam/unknown riêng; nhãn mẫu có YES/NO/UNKNOWN. |
| Nhóm | campaign_id, domain_group, template_cluster, component_id | Giải thích quan hệ gộp và rà nhóm quá lớn. |
| Phân tập | sample_id, component_id, partition, seed, split_version | Train/calibration/validation/test không giao nhóm. |

Scam cần căn cứ theo sổ tay nhãn. Non_scam cần đối chứng đáng tin theo thời điểm; việc chưa xuất hiện trong danh sách cảnh báo không đủ làm nhãn âm. Unknown được giữ để đánh giá giới hạn và từ chối, không tự chuyển thành non_scam.

Hai người gán độc lập một tập pilot trước khi mở rộng. Báo bất đồng, tỷ lệ unknown, đồng thuận thô và Cohen’s kappa khi tính được; phân xử bằng căn cứ, không xem dự đoán trước. Sổ tay phải có bài cảnh báo trích lời lừa đảo, phủ định, tài liệu đầu tư nêu rủi ro, bảng phí hợp lệ và yêu cầu rút vốn thiếu bối cảnh.

## 3. Chia tập và kiểm soát rò rỉ

Gộp bản gốc/biến thể, cùng chiến dịch, miền đăng ký phù hợp và mẫu nội dung gần trùng đã rà soát. Dùng thành phần liên thông của các quan hệ để tránh một chuỗi liên quan bị cắt giữa train/test. Group ID chỉ dùng chia dữ liệu, không làm đầu vào model.

Không gộp mù mọi mẫu dùng chung shortener hoặc shared host. Ghi quy tắc loại quan hệ yếu, kiểm tra nhóm quá lớn và phiên bản hóa thay đổi. Giữ mọi biến thể sinh từ một bản gốc trong cùng partition. Bản diễn đạt lại từ train không được gọi là nguồn kiểm thử độc lập.

| Phép đánh giá | Thiết kế | Báo cáo bắt buộc |
|---|---|---|
| Theo nhóm | Partition độc lập về component. | Mẫu, nhóm, nguồn, ngôn ngữ và tỷ lệ dương. |
| Tương lai | Test sau mốc thời gian, không chung component với tập trước. | Nhóm xuyên mốc bị cách ly và số mẫu bị ảnh hưởng. |
| Nguồn độc lập | Giữ hẳn nguồn có quyền và nhãn phù hợp ngoài phát triển. | Khác biệt phạm vi, prevalence và quy tắc nhãn. |
| Robustness | Mất dấu, OCR lỗi, emoji, khoảng trắng, paraphrase có kiểm soát. | Nguồn biến thể, mức thay đổi và kết quả từng slice. |

Nếu dữ liệu không đủ bốn partition, đăng ký trước phương án nested grouped CV và nêu độ bất định. Không ghép calibration với final test. Mã nguồn, từ vựng, ngưỡng và prompt không được chỉnh bằng việc xem đáp án test.

## 4. Registry và thứ tự thực nghiệm

| Mã | Thành phần | Trạng thái và vai trò |
|---|---|---|
| M0 | Luật có ngữ cảnh | Demo đang chạy; `demo_heuristic`, không là xác suất. Đánh giá trên nhãn thật còn NOT_RUN. |
| M1 | TF-IDF từ/ký tự + Logistic Regression | Baseline ML ưu tiên; NOT_RUN. Fit vectorizer và thống kê trong train. |
| M2 | Encoder + đầu phân loại | NOT_RUN; kiểm giá trị ngữ nghĩa sau M1. Embedding không phải xác suất lớp. |
| M3 | Kết hợp M1/M2/luật | NOT_RUN; meta-model học từ dự đoán ngoài fold theo nhóm. |

Ánh xạ lịch sử: v3 M1→M1, M2→M2, M3 rules→M0, M4 hybrid→M3. Ghi registry version trên cấu hình và báo cáo để tránh so nhầm.

Trong mỗi fold train, fit lại pipeline nền trên các nhóm còn lại rồi dự đoán nhóm giữ ra. Dùng dự đoán ngoài fold để học tầng kết hợp; sau đó refit nhánh nền trên toàn train. Fit calibrator trên calibration, chọn ứng viên/ngưỡng trên validation và chỉ mở test khi bundle đã khóa. Không chỉnh lại cutoff trên test để đạt FPR mong muốn.

Tại cổng dữ liệu, đăng ký metric chính, ngân sách FPR và coverage tối thiểu. AP mô tả khả năng xếp hạng; recall tại threshold khóa mô tả điểm vận hành. Trọng số lớp, siêu tham số và đặc trưng chỉ được điều chỉnh trong phát triển. Thiếu một lớp thì báo metric không xác định, không điền 0 cho đủ bảng.

## 5. Chỉ số và độ bất định

| Nhóm | Định nghĩa và cách báo |
|---|---|
| Phân loại | TP/FP/TN/FN; precision, recall, F1 từng lớp, macro-F1; AP/PR và threshold version. |
| Báo nhầm | FPR=FP/(FP+TN), kèm số âm, số nhóm và ngưỡng đã khóa. |
| Hiệu chỉnh | Brier=mean((p−y)²), reliability plot, ECE với bin edges và support. Không áp dụng cho điểm demo/P2. |
| Từ chối | Coverage trên tổng ca trong miền đủ điều kiện; selective risk trên phần có quyết định. |
| Toàn tuyến | Tách invalid, valid, OOS, error, abstained và scored; ghi mẫu số từng tỷ lệ. |
| Nhãn mẫu | Precision/recall/F1 và support mỗi pattern; mask UNKNOWN riêng từng nhãn. |

Brier giảm riêng lẻ chưa đủ chứng minh calibration tốt hơn; cần xem reliability và phân bố bin. Bootstrap theo component, giữ cặp dự đoán của hai model để tính CI95 chênh lệch. Báo seed, số lần lặp, số nhóm và cách xử lý mẫu bootstrap chỉ có một lớp. CI của thực nghiệm không phải khoảng tin cậy tùy đặt cho từng ca.

## 6. Kế hoạch, bằng chứng và phạm vi đã chạy

E01 so M0/M1; E02 kiểm optimism khi chia ngẫu nhiên so với chia nhóm; E03 calibration; E04 M2/M3 và ablation; E05 temporal/external; E06 phủ định, URL và OCR. Các thực nghiệm chất lượng này vẫn NOT_RUN. Mỗi run cần config, môi trường/code, hash dữ liệu/split/bundle, seed, predictions, metric definitions, threshold và phân tích lỗi; công bố cả kết quả không đạt.

Đã có 50/50 kiểm tra evaluator, 22/22 chuẩn hóa đầu vào và 7/7 kiểm tra manifest tổng hợp. Chúng xác nhận hành vi phần mềm, không xác nhận một corpus thật đã sạch hoặc model tổng quát hóa tốt. Bảng đầy đủ tám bộ kiểm thử nằm ở tài liệu 11 và báo cáo validation. Source registry, feedback, kế hoạch đánh giá và số ca Admin không thay thế dữ liệu có nhãn.

## 7. Tài liệu liên quan và thay đổi

Tham chiếu cục bộ: `ENG01_03_Core_Features_and_Protocol_v4.1.docx`; `ENG01_11_Testing_and_Acceptance_v4.1.docx`; `ENG01_14_Research_Questions_and_Contribution_v4.1.docx`; `contracts/EngineResponse.schema.json`; `examples/manifest.synthetic.example.csv`; `validation/VALIDATION_REPORT.md`.

Changelog v4.1: giữ protocol nhãn/chia nhóm/calibration; cập nhật registry theo prototype thực thi; phân biệt dữ liệu tab với corpus nghiên cứu; ghi bằng chứng test hiện có và giữ metric legacy chưa kiểm chứng. Contract core v4.0 được giữ có chủ đích.
