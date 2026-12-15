# ENG01 — AgentOps và đánh giá trải nghiệm

**Phiên bản tài liệu:** 4.1, ngày 15/12/2026. **Trạng thái:** thao tác User/Admin và kiểm thử phần mềm đã triển khai trong prototype; thí nghiệm Agent, LLM và người tham gia là **PROPOSED / NOT_RUN**. UI v4.1 tiếp tục tương thích EngineResponse v4.0. Tài liệu thay thế bản 10 v4.0.

## 1. Câu hỏi đánh giá và ba loại bằng chứng

Agent có giúp người dùng hiểu dấu hiệu, bổ sung thông tin còn thiếu và chọn cách kiểm chứng phù hợp hay không? Hội thoại dài hơn hoặc nhiều câu trả lời hơn chưa chứng minh lợi ích. Mục tiêu là hiểu đúng căn cứ và giới hạn, kể cả khi kết quả phải từ chối kết luận.

v4.1 có năm trang User, 17 trang Admin và dữ liệu phiên chung. Người dùng đi từ Thẩm định tới Ngữ cảnh, Phiếu và Phản hồi; Admin xem cùng request trong Orchestrator, Trace hoặc hàng chờ rà soát. “Agent” hiện là bộ chọn câu hỏi xác định, không có provider LLM. [S1, S2]

| Loại bằng chứng | Hiện trạng | Được kết luận |
|---|---|---|
| Kiểm phần mềm | Test lõi/Ops/schema và các luồng trình duyệt được ghi trong báo cáo. | Hành vi đã kiểm trong môi trường, bộ ca đó. |
| Fault scenario | Năm đường đi do người thiết kế soạn. | Cách UI biểu diễn nhánh và ngân sách mô phỏng. |
| Thực nghiệm nghiên cứu | Chưa có artifact mô hình hoặc người tham gia. | NOT_RUN; chưa có mức hữu ích hay hiệu quả phát hiện. |

Không cộng số test đã qua thành accuracy. Không dùng số phản hồi đã xử lý làm số ca gán nhãn đúng. Mỗi loại bằng chứng cần mẫu số, phương pháp và phạm vi riêng. [S5]

## 2. Biến thể đối chứng — PROPOSED

P1, nội dung đầu vào và bằng chứng phải giữ nguyên khi so cùng ca. Nếu thay điểm hoặc hành động do lời diễn đạt, đó là sai khác triển khai cần kiểm tra. P2 vẫn là chỉ số ngữ cảnh riêng, không tạo xác suất cuối.

| Mã | Thành phần | Trạng thái và câu hỏi nghiên cứu |
|---|---|---|
| A0 | P1, bằng chứng, hướng dẫn theo mẫu. | Có hành vi tương ứng trong UI; experiment NOT_RUN. |
| A1 | A0 và tối đa ba câu thích ứng xác định. | UI có hỏi/sửa/dừng; đo giá trị ngữ cảnh chưa thực hiện. |
| A2 | A1 và mẫu tri thức có điều kiện. | PROPOSED; candidate đã duyệt chưa là runtime retrieval. |
| A3 | A2; cho diễn giải một lần khi MISS đủ điều kiện. | PROPOSED; đo lợi ích diễn đạt, giữ điểm và căn cứ. |

Hai thẻ FTC/SEC nạp sẵn không chứng minh A2 đã triển khai. Để tách hiệu ứng, dùng replay cùng facts, thứ tự và điều kiện; loại bỏ từng thành phần có đối chứng. Không so A3 có thêm dữ kiện với A0 ít dữ kiện rồi quy chênh lệch cho LLM. Tập kiểm thử hướng dẫn phải tách khỏi mẫu dùng để xây kho.

## 3. AgentOps và ngân sách hiện tại

Trong mọi ca offline, **actual_llm_sends=0**. Session thực sự chạy M0; scenario chỉ mô hình hóa luồng. Budget hiển thị limit không phải số lần đã gửi. Kịch bản có modeled_llm_sends là minh họa, không được tính token, hóa đơn hoặc tiết kiệm chi phí. MFI dùng include_explanation=false và ngân sách 0. [S2, S3]

| Kịch bản | Điều được minh họa | Giới hạn kiểm chứng |
|---|---|---|
| knowledge_timeout | Suy giảm và fallback khi kho lỗi. | Không có kho mạng thật bị timeout. |
| llm_timeout | Một SENT mô hình hóa, không retry. | Chưa kiểm provider hoặc ledger đồng thời. |
| invalid_output | Chặn đầu ra sai cấu trúc. | Không có output LLM thật trong phiên. |
| source_revoked | Chặn nguồn thu hồi theo kịch bản. | Không khẳng định FTC/SEC đã bị thu hồi. |
| mfi_zero | Bỏ tầng giải thích, giữ ngân sách 0. | Preview hợp đồng; không gọi MFI qua HTTP. |

Ba kịch bản phụ thuộc LLM chỉ mô hình hóa một lượt khi allow_explanation bật. Tắt nhánh này tạo SKIPPED_BY_POLICY, không tạo outage giả. Các incident mô phỏng có actual_outage=false. Cấu hình policy chỉ áp dụng scenario sau đó, không đổi P1 hoặc evaluator. [S3]

Trace session là **LOGICAL_FLOW_SNAPSHOT** dựng lại từ response; từng span NOT_INSTRUMENTED, duration_ms=null. Chỉ toàn evaluator có thời gian trình duyệt. Vì vậy, chưa thể dùng biểu đồ này để công bố độ trễ từng agent hoặc P95 của dịch vụ.

## 4. Rubric và chỉ số cần thu thập

Tập ca nghiên cứu cần lời mời rủi ro, hợp lệ khó, phủ định/trích dẫn, URL-only, thiếu dữ kiện, OCR thấp, ngoài phạm vi, câu trả lời sửa và dừng sớm. Mỗi ca cần nguồn gốc, bằng chứng chuẩn, điều không được khẳng định và bước kiểm chứng chấp nhận được.

| Tiêu chí | Tử số/mẫu số hoặc cách chấm | Hiện trạng |
|---|---|---|
| Câu hỏi hữu ích | Câu bổ sung thông tin có ích / câu đã hỏi; tách câu được trả lời. | Cần người rà; NOT_RUN. |
| Lặp dữ kiện | Câu hỏi lại fact đã có / câu chủ động. | Kiểm cấu trúc có; đánh giá ngữ nghĩa chưa chạy. |
| Grounding/phạm vi | Phát biểu unsupported hoặc sai phạm vi / phát biểu được rà. | Không suy từ source ID; cần rà nghĩa. |
| Hiểu và hành động | Số ca sai→đúng, đúng→sai; báo cặp và mẫu số. | Nghiên cứu người dùng NOT_RUN. |
| Kiểm soát/effort | Hoàn thành, sửa, dừng, thời gian tác vụ, hiểu P1/P2. | UI có thao tác; chưa có mẫu người dùng. |
| Invariant gửi/P1 | Assessment vi phạm / assessment được kiểm. | Test demo có; backend ledger chưa chạy. |

Hai người rà độc lập một phần mẫu, lưu reason code và phân xử bất đồng. Một trích dẫn có ID hợp lệ nhưng diễn đạt sai nguồn vẫn là lỗi. Đánh giá retrieval về sau phải báo MATCH precision cùng coverage, hit@k trên các ca có đáp án trong kho và MISS riêng; hiện các chỉ số này chưa được đo.

Ngưỡng nghiên cứu cần đăng ký sau pilot rubric, trước test chính. Điều kiện kỹ thuật như P1 bất biến, giới hạn ba câu, nguồn thu hồi và one-call phải đạt trên bộ kiểm bắt buộc; điều đó không chứng minh rủi ro ngoài thực tế bằng 0.

## 5. Phản hồi và quy trình nhãn

User chọn FALSE_POSITIVE, MISSED_SIGNAL, NEEDS_CONTEXT, EXPLANATION_ISSUE, DATA_QUALITY hoặc OTHER. Feedback chuyển OPEN→RESOLVED; Admin lưu CONFIRMED_SIGNAL, NEEDS_CONTEXT, NO_STRONG_SIGNAL hoặc OUT_OF_SCOPE. Kết luận được lưu riêng, không viết lại P1, score hay bằng chứng. Reviewer là demo_operator, chưa phải chuyên gia độc lập được xác thực. [S2, S3]

Ghi chú tối đa 500 ký tự là lời khai tự nguyện trong tab. Ops export lược ghi chú; User report có thể chứa đầu vào. Nếu dùng phản hồi cho nghiên cứu sau này, cần quyền sử dụng, khử dữ liệu riêng, quy tắc nhãn, người rà và kiểm bất đồng. Không tự đưa hàng chờ này vào tập train hoặc tính precision.

## 6. Nghiên cứu khả dụng và đo provider — PROPOSED

Kế hoạch thăm dò 12–20 người dùng tình huống hư cấu để tìm lỗi giao diện và hiểu nhầm; chưa đủ kết luận giảm thiệt hại tài chính trong dân số. Cần đồng thuận, quyền rút lui, kế hoạch lưu/xóa dữ liệu; không yêu cầu mật khẩu, OTP hoặc thông tin tài chính cá nhân.

Đảo thứ tự biến thể, chia ca tương đương, ghi thiết bị và mức quen công nghệ. Tác vụ gồm tìm đoạn bằng chứng, nhận biết hướng dẫn chung, sửa UNKNOWN, dừng hỏi đáp và nhận ra snapshot cũ sau thay đầu vào. Ghi hành động và lý do, không chỉ hỏi “có hữu ích không”. Chưa tuyển người hoặc có phê duyệt nghiên cứu trong gói này.

Khi gắn provider thật, đo actual sends, tokens, chi phí có căn cứ, timeout và latency theo cùng môi trường/concurrency. Kiểm gửi đồng thời, lỗi sau SENT, nguồn thu hồi khi chờ và ownership tại backend. Budget mô phỏng đúng chưa thay cho các kiểm này.

## 7. Thay đổi v4.1 và nguồn đối chiếu

v4.1 bổ sung vòng User→feedback→Admin, ledger phân biệt actual/modeled, cohort tách biệt và trace có provenance. Báo cáo hiện xác nhận phần mềm theo phạm vi đã ghi; không chứng nhận generalization, trải nghiệm nhóm mục tiêu hoặc tác dụng của LLM. Kết quả paired, trích dẫn người tham gia và metric nghiên cứu chỉ được bổ sung từ dữ liệu thật. [S5]

- **[S1]** [Hướng dẫn User/Admin v4.1](../ENG01_Prototype_User_Admin_v4.1.md), luồng demo và giới hạn.
- **[S2]** [Bridge](../ENG01_Workbench_v4.1.html) (ZIP `prototype_src/bridge.js`): hỏi đáp, báo cáo, feedback và xuất dữ liệu.
- **[S3]** [OpsStore](../ENG01_Workbench_v4.1.html) (ZIP `prototype_src/ops-store.js`): simulate, syncVerification, review, resolveReview, metrics.
- **[S4]** [Admin](../ENG01_Workbench_v4.1.html) (ZIP `prototype_src/admin.js`): AgentOps, kế hoạch Evaluation và xử lý phản hồi.
- **[S5]** [Báo cáo kiểm chứng v4.1](../validation/VALIDATION_REPORT.md), evidence hiện hành và phần NOT_RUN.
