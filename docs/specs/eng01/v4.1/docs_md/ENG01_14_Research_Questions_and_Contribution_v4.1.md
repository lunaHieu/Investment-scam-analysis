# ENG01 — Câu hỏi nghiên cứu và đóng góp v4.1

## 1. Phạm vi và trạng thái bằng chứng

Đề tài kế thừa nghiên cứu hệ thống hỗ trợ cảnh báo sớm và giải thích rủi ro lừa đảo đầu tư trực tuyến. ENG01 tập trung nội dung lời mời đầu tư; ENG02 phụ trách website phishing và ENG03 phụ trách xác thực media. Hai engine là đối chiếu tổ chức hệ thống trong bộ tài liệu, không là benchmark chứng minh ENG01 tốt hơn.

V4.1 đã mở rộng prototype thành 5 màn hình User và 17 màn hình Admin dùng chung dữ liệu phiên, có monitoring, orchestrator, trace, feedback và lifecycle KB. Đây là tiến bộ về hệ thống/phần mềm. M1–M3, calibration, nghiên cứu người dùng và tác động thực tế chưa có kết quả để kết luận. Thông tin tác giả/hướng dẫn giữ theo PRD; không hàm ý đã được phê duyệt hoặc xác nhận tính mới.

Contract canonical giữ `eng01-response.4.0`. M0 trong HTML trả điểm quy tắc demo, `calibrated_risk_score=null`; P2 là chỉ số ngữ cảnh tự khai riêng. Candidate KB chưa nối retrieval; LLM thật bằng 0. Những ranh giới này phải xuất hiện trong chương phương pháp và thực nghiệm.

## 2. Câu hỏi và thiết kế đối chứng

| Mã | Câu hỏi nghiên cứu | Thiết kế cần thực hiện |
|---|---|---|
| RQ1 | M0/M1 phân biệt nội dung đầu tư rủi ro và hợp lệ đến đâu khi chiến dịch không lặp? | Grouped split; AP, macro-F1, FPR/recall ở threshold khóa; lỗi theo nguồn/pattern. |
| RQ2 | Encoder/hybrid có giá trị thêm so với M1 dưới cùng dữ liệu và độ phủ? | M2/M3 cùng holdout; ablation; paired bootstrap theo component; chi phí/latency thật. |
| RQ3 | Calibration và từ chối giảm lỗi trên phần trả lời mà giữ coverage hữu ích không? | Reliability, Brier/ECE, risk–coverage và số ca bị từ chối. |
| RQ4 | Giải thích/câu hỏi giúp hiểu đúng và chọn bước kiểm chứng phù hợp không? | A0–A3 cùng P1/evidence; rubric grounding; nhiệm vụ người dùng có đối trọng thứ tự. |
| RQ5 | Tri thức có quản trị cập nhật hướng dẫn mà giữ truy vết và ngân sách LLM không? | Kiểm lifecycle/revoke; MATCH precision/coverage, hit rate@k và actual sends khi có backend. |
| RQ6 | Chất lượng giảm thế nào theo thời gian, nguồn, kênh hoặc chất lượng đầu vào? | Future/new-campaign, external source, OCR/URL-only; coverage và CI từng slice. |

Giả thuyết phải có thể bị bác bỏ. Không mặc định hybrid thắng, hỏi nhiều tốt hơn, similarity cao là đúng hoặc LLM luôn hữu ích. RQ1–RQ3/RQ6 chưa có thực nghiệm ML; RQ4 chưa có nghiên cứu với người tham gia; RQ5 mới có bằng chứng workflow prototype, chưa đủ trả lời về retrieval hay runtime thật.

## 3. Đóng góp có thể bảo vệ

| Đóng góp | Bằng chứng tối thiểu | Trạng thái/giới hạn |
|---|---|---|
| Protocol chống rò chiến dịch | Manifest, component construction, split audit và phân tích optimism. | Đã đặc tả; chưa kiểm trên corpus nghiên cứu thật. |
| Dữ liệu tiếng Việt có provenance | Quyền, sổ tay nhãn, double annotation, phân xử và thống kê. | Dự kiến; không công bố quy mô chưa kiểm chứng. |
| So sánh M0–M3/calibration | Code, predictions, plan, paired CI và failure cases. | NOT_RUN; không dùng số demo thay thực nghiệm. |
| Evidence/P1/P2 tách biệt | Schema, span nguồn, revision và invariant tests. | Có bằng chứng phần mềm; không tự là thuật toán mới. |
| Workflow User/Admin có truy vết | Feedback, trace, candidate regression, publish/revoke, reset. | Đã chạy trong tab; chưa chứng minh concurrency/backend. |
| Prototype hỗ trợ nhiệm vụ | Quan sát thao tác, lỗi, thời gian và hiểu giới hạn. | Browser QA đã có; nghiên cứu khả dụng còn đề xuất. |

Giá trị hệ thống nằm ở việc nối một request xuyên User, Admin và log, giữ nguồn gốc thông tin và cho phép sửa/xóa có phạm vi. Không gọi 22 màn hình là 22 đóng góp khoa học. Một protocol tái lập và phân tích thất bại rõ có thể có giá trị dù hybrid chưa vượt baseline.

## 4. Thiết kế so sánh công bằng

Khóa dataset, codebook và kế hoạch phân tích trước khi so model. Giữ cùng mẫu ở từng cặp, báo nhánh không áp dụng vì thiếu đầu vào. Với holdout theo thời gian/nhóm, công bố component bị loại qua mốc và tác động lên prevalence. Nếu chưa có nguồn độc lập, chỉ kết luận về dịch chuyển nội bộ.

Fit vectorizer và nhánh nền trong train; M3 dùng dự đoán ngoài fold theo nhóm. Calibrator học trên calibration; ứng viên/ngưỡng chọn bằng validation; final test chỉ mở khi bundle khóa. Không thay vocabulary, luật, cutoff hoặc prompt theo đáp án test. Thay sau khi xem test tạo vòng nghiên cứu mới hoặc giới hạn phải công bố.

Đăng ký metric chính, ngân sách FPR và coverage. Khi chạy nhiều cấu hình, báo toàn bộ hoặc quy trình lựa chọn; không chỉ chọn kết quả đẹp. Bootstrap theo component giữ phụ thuộc, so chênh lệch theo cặp. Số lần lặp lớn không bù cho quá ít nhóm độc lập. Báo support, CI và metric không xác định, không điền số giả.

Với RQ4, giữ P1, evidence và thứ tự facts như nhau giữa A0–A3. A0 là hướng dẫn mẫu; A1 thêm câu hỏi; A2 thêm KB có điều kiện; A3 chỉ thêm diễn đạt khi đủ điều kiện. So biến thể khác lượng thông tin sẽ không tách được hiệu ứng LLM. Dùng nhiệm vụ tìm bằng chứng, sửa lời khai và nhận biết thiếu dữ liệu; thang “thấy hay” không đủ.

## 5. Bằng chứng phần mềm đã có

Mốc kiểm chứng prototype v4.1 ghi nhận 50/50 evaluator, 32/32 Ops, 9/9 bất biến độc lập, 16/16 Admin, 22/22 chuẩn hóa, 26/26 cấu trúc/hợp đồng gói, 13/13 AnalyzeRequest và 7/7 manifest tổng hợp. Tài liệu 11 ánh xạ từng bộ tới artifact. Các bộ giao nhau, không cộng thành cỡ mẫu ML hoặc accuracy.

Browser QA đã quan sát User phân tích→xác minh→feedback; Admin giải quyết phản hồi mà P1 không đổi; nguồn fixture→regression→approve/publish/revoke; CSV→monitoring/trace; reset xóa cả DOM ẩn. Responsive được xem trên desktop và iframe 390/768 px, chưa phải thiết bị thật hay chứng nhận accessibility.

Trace là LOGICAL_FLOW_SNAPSHOT tái dựng từ response. Thời gian chỉ đo toàn evaluator trong trình duyệt; từng span chưa đo. Scenario timeout/nguồn thu hồi có cohort và modeled sends riêng, actual sends=0. Rollback chỉ INACTIVE_PREVIEW. Những chi tiết này hỗ trợ mô tả kiến trúc, chưa chứng minh hiệu năng service hay ngân sách provider trong điều kiện đồng thời.

## 6. Mối đe dọa tới tính hợp lệ

Nhãn có thể nhầm nội dung đáng nghi với vụ lừa đảo đã xác nhận. Corpus công khai thường thiếu ca hợp lệ khó hoặc cách nói mới; dấu vết nguồn/format có thể thay thế ý nghĩa trong dự đoán. OCR mất phủ định có thể đổi bản chất câu. Cần phân tích slice và ví dụ đã lược riêng tư.

Các rủi ro khác là nhóm gần trùng chưa phát hiện, ngưỡng chọn theo test, KB chứa đáp án evaluation, người gán nhãn thấy dự đoán và người tham gia học đáp án qua thứ tự demo. Kiểm soát bằng split audit, gán nhãn mù, tách evaluation khỏi KB và đối trọng thứ tự. Điều chưa làm phải ghi giới hạn.

Source registry ACTIVE là trạng thái cấu hình tự khai, không xác thực nguồn. Feedback không tự là ground truth. Các số 16.202 bản ghi, 838 mẫu và metric v3 là LEGACY_UNVERIFIED đến khi có artifact tái lập. Không suy giảm mất tiền hoặc hiệu quả trên dân số từ việc hoàn thành một tác vụ prototype.

## 7. Bố cục ENG01 và thứ tự tiếp theo

| Chương | Nội dung cần thể hiện |
|---|---|
| 1–2 | Bài toán/người dùng/phạm vi; nghiên cứu liên quan có nguồn. |
| 3 | Dữ liệu/nhãn/split, M0–M3, gates, contract và Agent policy. |
| 4 | Hệ thống thực hiện so với backend dự kiến; User/Admin, evidence và trace. |
| 5 | Kết quả thật, trạng thái từng RQ, CI/ablation/lỗi và khả dụng. |
| 6 | Kết luận theo bằng chứng, giới hạn và phần chưa biết. |

Ưu tiên kiểm corpus/rights và nhãn, khóa manifest/split rồi chạy M0/M1. Chỉ quyết định M2/M3, OCR hoặc nguồn mới sau khi baseline có bằng chứng. Song song dùng prototype phát hiện hiểu nhầm và thiết kế pilot có mục đích, đồng thuận, quyền rút lui và nhiệm vụ rõ. Không giả định đã tuyển người hoặc được duyệt nghiên cứu.

## 8. Tham chiếu và changelog

Đối chiếu `ENG01_01_PRD_v4.1.docx`, `ENG01_06_Data_and_ML_Experiment_v4.1.docx`, `ENG01_10_AgentOps_and_Evaluation_v4.1.docx`, `ENG01_11_Testing_and_Acceptance_v4.1.docx`, `ENG01_12_Knowledge_Update_v4.1.docx` và `validation/VALIDATION_REPORT.md`.

V4.1 cập nhật phần hệ thống đã hoàn thành, số kiểm thử và trạng thái từng RQ; giữ thiết kế đối chứng và mối đe dọa tính hợp lệ. Chưa khẳng định tính mới thuật toán, hiệu quả thực tế hoặc đáp ứng toàn bộ quy chuẩn trình bày ENG01 của trường.
