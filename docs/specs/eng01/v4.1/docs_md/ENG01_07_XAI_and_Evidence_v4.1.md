# ENG01 — Bằng chứng và giải thích

**Phiên bản tài liệu:** 4.1, ngày 15/12/2026. **Phạm vi:** prototype User/Admin chạy trong một tab. Giao diện và engine mang phiên bản 4.1; hợp đồng phản hồi và bộ quy tắc vẫn tương thích v4.0. Tài liệu này thay thế bản 07 v4.0, phân biệt chức năng đã thực thi với nghiên cứu **PROPOSED / NOT_RUN**.

## 1. Mục đích và vị trí trong sản phẩm

Giải thích cần giúp người dùng biết nội dung nào được quan sát, vì sao cần kiểm tra thêm và điều gì chưa được xác minh. Trong năm trang User, bằng chứng xuất hiện ở Thẩm định và Phiếu đánh giá; lời khai bổ sung nằm ở trang Ngữ cảnh. Các trang Orchestrator, Trace, Tri thức và Phản hồi trong 17 trang Admin phục vụ kiểm tra cùng một hồ sơ. Chuyển không gian chỉ đổi góc nhìn demo, không tạo thêm một kết quả phân tích. [S1]

M0 hiện chạy quy tắc JavaScript. P1 được ghi là **demo_heuristic**, còn **calibrated_risk_score=null**. Màu cảnh báo, điểm trên 100 và các đoạn tô sáng không phải xác suất đã hiệu chỉnh, kết luận pháp lý hoặc xác nhận danh tính. M1–M3 và attribution của mô hình học máy chưa chạy. [S2, S4]

## 2. Phân biệt các loại căn cứ

| Loại căn cứ | Đang có ở v4.1 | Giới hạn cần trình bày |
|---|---|---|
| Quan sát trực tiếp | Đoạn văn hoặc URL khớp quy tắc, mã luật, vị trí và lý do. | Xác nhận đoạn đó xuất hiện; chưa xác nhận sự kiện ngoài thực tế. |
| Thông tin tự khai | Câu trả lời Có/Không/Chưa rõ và các lần sửa. | USER_REPORTED_UNVERIFIED; không thay bằng chứng gốc. |
| Hướng dẫn tham chiếu | Hai thẻ nguồn FTC và Investor.gov/SEC. | Hướng dẫn chung tại Hoa Kỳ; không xác minh giấy phép Việt Nam. |
| Attribution mô hình | feature_contributions để rỗng; phương pháp chưa tính. | Không dùng trọng số quy tắc hoặc fusion thay SHAP/attribution. |

Nguồn tham khảo và bằng chứng của ca được hiển thị riêng. **retrieved_precedents=[]** vì prototype chưa truy hồi hoặc đối sánh tiền lệ. Candidate tri thức được duyệt trong Admin cũng chưa tham gia runtime retrieval. Vì vậy, không được gọi một hướng dẫn đính kèm là “vụ việc tương đồng đã xác minh”. [S2, S3]

## 3. Bằng chứng phải trỏ đúng về bản nhập

Mỗi EvidenceSpan có span_id, rule_id, matched_text, start_idx, end_idx và source_field. Implementation dùng khoảng nửa mở [start_idx, end_idx), đếm theo Unicode code point; source_field xác định trường text hoặc url. Trước khi tô sáng, hàm hiển thị kiểm tra lát cắt nguồn phải bằng matched_text. Emoji không được làm lệch vị trí vì JavaScript đếm khác UTF-16. [S2]

Chuỗi đầu vào gốc được giữ trong bộ nhớ phiên; prototype chưa chuẩn hóa NFC rồi ánh xạ ngược. Nếu backend bổ sung chuẩn hóa, phải cung cấp mapping về nguồn thay vì tái sử dụng offset trên chuỗi đã biến đổi. Văn bản người dùng được escape khi render; không biến URL do người dùng nhập thành một liên kết được mở tự động.

Các khớp trong phủ định hoặc trích dẫn cảnh báo được đưa vào context_exclusions và loại khỏi điểm demo. Quy tắc ngữ cảnh này có giới hạn; một mẫu minh họa xử lý đúng không chứng minh hiểu được mọi lời nói gián tiếp. Cần giữ cả câu trước/sau để người xem đối chiếu.

Với OCR, source_quality độc lập với channel. Confidence thấp hoặc chưa biết, khi chưa được người dùng đối chiếu, dẫn tới ABSTAINED. Xác nhận đã đối chiếu vẫn có provenance tự khai. ASR giữ ADAPTER_NOT_VALIDATED trong demo. Không có upload ảnh, OCR hoặc ASR thật chạy trong HTML. [S2]

## 4. Diễn giải, nguồn và phiên bản

Tầng giải thích hiện dùng **DETERMINISTIC_FALLBACK**; khi include_explanation=false, trả **SKIPPED**. Số lệnh gửi LLM thực bằng 0. Phiếu nêu dấu hiệu, điều chưa biết, bước kiểm chứng và giới hạn; không báo KN_CACHE_HIT, độ tương đồng hoặc lời giải thích do LLM tạo khi các thành phần đó chưa chạy. [S2]

Nguồn FTC/SEC là hướng dẫn chung được nạp sẵn. Không suy từ tên miền, HTTPS, một thẻ nguồn hoặc câu trả lời của người dùng rằng tổ chức có giấy phép. Các mã nguồn legacy thiếu tài liệu đối chiếu không trở thành chứng cứ mới chỉ vì xuất hiện trong tài liệu cũ. [S1, S6]

Mỗi response giữ kb_version tại thời điểm phân tích. Sau khi Admin phát hành hoặc thu hồi candidate, giao diện và bản xuất thêm runtime_view cho biết snapshot lịch sử và phiên bản kho hiện tại. Overlay này không sửa response gốc, không khẳng định hồ sơ đã sử dụng candidate và không nói hai nguồn FTC/SEC đã bị thu hồi thực tế. [S3]

**PROPOSED:** khi có retrieval/LLM thật, từng phát biểu cụ thể phải trỏ tới evidence/source hỗ trợ đúng nghĩa. Kiểm ID nằm trong allowlist chưa đủ; cần kiểm nguồn còn hiệu lực, phạm vi áp dụng và nội dung phát biểu. Khi không có nguồn phù hợp, giữ giải thích giới hạn.

## 5. Giải thích cho người dùng và kiểm tra bởi Admin

Người dùng đi từ kết quả tới đoạn bằng chứng, bổ sung ngữ cảnh rồi xuất phiếu hoặc gửi phản hồi. P2 được trình bày là chỉ số riêng; đổi câu trả lời không sửa P1. Nếu sửa nội dung đầu vào, kết quả hiện tại hết hiệu lực cho bản nhập mới. Hồ sơ cũ vẫn được xem như snapshot có phiên bản. [S3]

Admin mở đúng request_id trong Orchestrator/Trace để xem lý do nhánh và I/O đã lược. **LOGICAL_FLOW_SNAPSHOT** được dựng từ response của evaluator, không phải distributed trace. Từng span có duration_ms=null và NOT_INSTRUMENTED; không chia thời gian toàn evaluator để tạo thời gian từng bước. Trace giải thích đường đi phần mềm, không thay bằng chứng chứng minh nội dung là lừa đảo.

Feedback chỉ cập nhật quy trình xem xét. Kết luận mô phỏng của Admin không viết lại điểm P1 và không tự trở thành ground truth. Bản xuất User có thể chứa nguyên văn đầu vào; bản xuất vận hành lược bỏ nội dung gốc, URL, tên tệp và ghi chú phản hồi tự do. [S3, S5]

## 6. Kiểm chứng và nghiên cứu tiếp theo

| Hạng mục | Bằng chứng hiện có | Phần còn phải thực hiện |
|---|---|---|
| Offset và render | Test Unicode, lát cắt và các ca giao diện trong báo cáo kiểm chứng. | Mở rộng corpus lỗi encoding, nhiều đoạn lặp và adapter thật. |
| P1/P2 và snapshot | Đã kiểm sửa câu trả lời, input revision và snapshot KB. | Kiểm concurrency, quyền chủ hồ sơ và TTL ở backend. |
| Grounding | Mẫu cố định, nguồn tách khỏi bằng chứng. | Rà nghĩa từng phát biểu của retrieval/LLM: NOT_RUN. |
| Faithfulness/khả dụng | Chưa có thí nghiệm mô hình hoặc người tham gia. | Attribution có đối chứng, đánh giá hiểu đúng: PROPOSED. |

Kiểm toán nghiên cứu cần có ca rủi ro, hợp lệ khó, trích dẫn, nguồn không phù hợp và thiếu dữ kiện. Hai người rà độc lập một phần mẫu, lưu nhãn supported/unsupported/contradicted/unclear rồi phân xử. Kiểm faithfulness phải so che đoạn quan trọng với đối chứng phù hợp; không gọi heatmap tự vẽ là kết quả XAI.

Kế hoạch kiểm toán 100 mẫu của v3 chưa phải số mẫu đã đánh giá. Báo tử số, mẫu số, phương pháp lấy mẫu và giới hạn; không tuyên bố “zero hallucination” từ kiểm thử hữu hạn. Báo cáo v4.1 hiện chứng minh hành vi phần mềm được mô tả, không đo hiệu quả phát hiện hay mức hiểu của người dùng thật. [S5]

## 7. Thay đổi so với v4.0 và nguồn đối chiếu

v4.1 bổ sung đường xem bằng chứng xuyên User/Admin, trace có provenance, feedback giữ P1, và overlay phiên bản KB. Các yêu cầu attribution, retrieval, LLM grounding và đánh giá người dùng vẫn là kế hoạch nghiên cứu; không được chuyển trạng thái thành hoàn thành chỉ nhờ có màn hình.

- **[S1]** [Hướng dẫn prototype User/Admin v4.1](../ENG01_Prototype_User_Admin_v4.1.md), mục 2–4 và 7.
- **[S2]** [Lõi prototype](../ENG01_Workbench_v4.1.html) (ZIP `prototype_src/base.html`): collectEvidence, highlightText, evaluate và EngineResponse.
- **[S3]** [Bridge User/Admin](../ENG01_Workbench_v4.1.html) (ZIP `prototype_src/bridge.js`): snapshotContext, xuất phiếu, phản hồi và điều hướng.
- **[S4]** [EngineResponse schema](../contracts/EngineResponse.schema.json), hợp đồng v4.0.
- **[S5]** [Báo cáo kiểm chứng v4.1](../validation/VALIDATION_REPORT.md), phạm vi và giới hạn.
- **[S6]** Thẻ hướng dẫn [FTC](https://consumer.ftc.gov/articles/investment-scams) và [Investor.gov/SEC](https://www.investor.gov/protect-your-investments/fraud/types-fraud/impersonation-schemes), được liệt kê trong registry nguồn.
