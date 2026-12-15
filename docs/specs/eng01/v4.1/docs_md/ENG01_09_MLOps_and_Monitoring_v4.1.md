# ENG01 — MLOps, giám sát và phát hành

**Phiên bản tài liệu:** 4.1, ngày 15/12/2026. **Trạng thái:** vận hành demo trong bộ nhớ tab; hạ tầng phục vụ mô hình là **PROPOSED / NOT_RUN**. UI/engine v4.1 giữ hợp đồng phản hồi và bộ quy tắc tương thích v4.0. Tài liệu thay thế bản 09 v4.0.

## 1. Phạm vi đã triển khai

Năm trang User và 17 trang Admin cùng sử dụng dữ liệu phiên. Lõi tạo assessment; bridge ghi sự kiện; OpsStore giữ metadata đã lược nội dung; Admin hiển thị monitoring, model registry, kế hoạch đánh giá và phát hành tri thức. Dashboard bắt đầu trống, chỉ có dữ liệu sau thao tác. Chọn vai trò demo không tạo quyền truy cập máy chủ. [S1, S2]

| Mô hình | Trạng thái hiện tại | Bằng chứng được phép báo |
|---|---|---|
| M0 — quy tắc | Chạy JavaScript cục bộ. | Điểm heuristic, bằng chứng khớp và thời gian evaluator. |
| M1 — TF-IDF/LogReg | NOT_RUN. | Thiết kế ứng viên; chưa có metric hoặc bundle. |
| M2 — encoder classifier | NOT_RUN. | Thiết kế ứng viên; chưa huấn luyện. |
| M3 — hybrid/calibration | NOT_RUN. | Phương án nghiên cứu; chưa có xác suất hiệu chỉnh. |

Form Evaluation lưu **DRAFT_ONLY / SELF_DECLARED_PLAN_NOT_VERIFIED**. Nhập manifest, seed hoặc tích ô quyền dữ liệu chưa kiểm được artifact tương ứng. Không có training job, PostgreSQL, pipeline CI triển khai hay SLA production được chứng minh bởi các màn hình này. [S3]

## 2. Hai tập vận hành phải tách biệt

Cohort **session** gồm ca thực sự chạy evaluator trong trình duyệt. Ca lấy từ tình huống minh họa vẫn thuộc session, đồng thời có nhãn nguồn tổng hợp; đây không phải traffic người dùng thực. Cohort **scenario** gồm năm fault scenario được người thiết kế soạn, không chấm điểm nội dung. Chúng có AUTHORED_SCENARIO, elapsed_ms=null và số gửi provider thực bằng 0. [S2]

Bộ lọc cohort, cửa sổ thời gian và kb_version áp dụng chung cho KPI, bảng ca, mẫu số và bản xuất monitoring. Khi đổi bộ lọc phải đọc lại mẫu số. Tổng phiên chỉ đếm bản ghi còn giữ trong tab; xóa hồ sơ hoặc loại bản cũ làm tổng này thay đổi. Không diễn giải số ca demo thành lượng khách hàng, lưu lượng dịch vụ hoặc mức phổ biến lừa đảo.

## 3. Ý nghĩa chính xác của chỉ số

| Nhóm | Số liệu hiện có | Cách đọc và giới hạn |
|---|---|---|
| Trạng thái | Tổng ca, COMPLETED, DEGRADED, ERROR, ABSTAINED, OUT_OF_SCOPE. | HIGH_RISK là quyết định nội dung, không phải lỗi thực thi. |
| Thời gian | browser_p50_ms, browser_p95_ms, sample_size. | Chỉ toàn evaluator có timing_scope hợp lệ; thiếu mẫu trả null. |
| LLM | llm_actual_sends, llm_modeled_sends. | Thực luôn 0; lượt mô hình hóa chỉ dùng giải thích kịch bản. |
| Rà soát | Phản hồi OPEN/RESOLVED trong tập đã lọc. | Không phải nhãn xác nhận độ đúng của mô hình. |
| Hiệu quả | Accuracy, recall, precision, FPR, drift và grounding để null. | Chưa có nhãn/experiment; không suy từ số test đã qua. |

Thời gian dùng performance.now() quanh evaluator, có phạm vi **browser_demo_rules_only**. Nó không đo hàng đợi, mạng, OCR, vector database hoặc provider. Phân vị chỉ tính trên ca có thời gian số hợp lệ; sample_size khác tổng ca khi có bản không đo. Không thay null bằng 0 hoặc đưa scenario vào tập đo độ trễ. [S2]

Trace có tám bước logic dựng từ response, mang **LOGICAL_FLOW_SNAPSHOT** và provenance **RECONSTRUCTED_FROM_DEMO_RESPONSE**. Mỗi span có duration_ms=null, NOT_INSTRUMENTED. Sự kiện tương tác được ghi khi xảy ra, nhưng thời gian từng thành phần chưa được instrument. Không chia đều thời gian toàn evaluator để vẽ một trace có độ trễ giả.

## 4. Tri thức, chính sách và phát hành trong demo

Candidate đi qua PENDING_REVIEW, APPROVED, PUBLISHED và REVOKED; có nhánh REJECTED. Duyệt không đồng nghĩa phát hành. Publish/revoke tăng phiên bản kho. Regression chạy M0 trên hai ví dụ soạn sẵn, không phải benchmark; thay nội dung cần kiểm lại. Candidate hiện chưa tham gia scoring hoặc retrieval runtime. [S3, S4]

Trang Releases trình bày lịch sử và bản xem trước rollback; không đổi model pointer hay khôi phục dịch vụ. Mỗi response giữ phiên bản ban đầu. runtime_view báo kho hiện tại khác snapshot, không sửa P1 hoặc khẳng định hồ sơ từng dùng candidate bị thu hồi.

Cấu hình timeout, allow_explanation và review_required chỉ thuộc **SIMULATION_ONLY**. Nó áp dụng cho kịch bản sau đó, không sửa evaluator hoặc lịch sử. knowledge_timeout mô hình hóa suy giảm; llm_timeout, invalid_output, source_revoked mô hình hóa nhánh LLM khi được phép; mfi_zero giữ ngân sách 0. Khi tắt diễn giải, các nhánh lỗi phụ thuộc LLM được bỏ qua, không phát sinh sự cố giả. Incident kịch bản luôn có actual_outage=false. [S2]

## 5. Bundle và cổng phát hành thật — PROPOSED

Một bản model tương lai cần đi cùng tiền xử lý, feature schema, calibrator, threshold và policy tương thích. Thay thành phần phải tạo bundle mới và chạy lại kiểm tra phụ thuộc. KB/question bank có release riêng; assessment phải ghim các phiên bản đã dùng.

| Artifact | Metadata cần có | Cổng kiểm tra trước phát hành |
|---|---|---|
| Data/split | Revision, quyền, hashes, nhóm, partition, seed. | Không giao nhóm; không dùng dữ kiện thu sau P1. |
| Model | Code/environment, model, vectorizer, calibrator, thresholds. | Contract, parity, error slices, calibration và coverage. |
| Tri thức | Source revisions, quyền, hiệu lực, card/index hashes. | Chỉ bản phát hành; nguồn thu hồi bị chặn. |
| Policy/prompt | Version, gate, budget, fallback, bộ test. | P1 bất biến; MFI 0; giới hạn gửi được kiểm tại server. |
| Evaluation | Predictions, support, metric definitions, command và môi trường. | Truy ngược được bundle/split; test không dùng chọn ứng viên. |

Local dùng fixture; CI kiểm hợp đồng và state machine; staging đo bundle đóng băng; pilot cần quyền dữ liệu và người chịu trách nhiệm. Đây là lộ trình, chưa là hạ tầng có sẵn. Production cần auth, ownership, transaction/idempotency, ledger nguyên tử, TTL và kiểm lỗi thật. Một ứng viên không đạt cổng vẫn có thể giữ làm đối chứng nghiên cứu.

## 6. Dữ liệu, xóa và sự cố

OpsStore giới hạn 250 run, 3.000 event và 1.000 audit entry; đây là hạn mức bộ nhớ, không phải retention backend. Raw text/URL ở core để xem hồ sơ. Feedback có ghi chú tự do cục bộ; bản xuất vận hành loại các ghi chú, URL, nội dung gốc và tên tệp. Bản xuất User có thể chứa nội dung đã nhập và được cảnh báo trước hành động tải. [S2, S4]

Xóa telemetry khác xóa toàn bộ phiên. Xóa toàn bộ còn dọn core, lô CSV, cấu hình Admin, cache màn hình và liên kết hồ sơ. Tệp đã tải trên máy không bị xóa theo. Backend tương lai phải xác định retention theo mục đích, worker TTL, xử lý bản sao/index/cache và nghĩa vụ xóa khi restore; không tự coi hash là dữ liệu vô danh.

Rollback model chỉ áp dụng cho assessment mới; lịch sử giữ bundle cũ. Thu hồi nguồn phải còn hiệu lực cả khi quay về release trước. Các lỗi ghi đè P1, truy cập chéo hoặc gửi LLM lần hai cần chặn nhánh liên quan và lưu bằng chứng sự cố thực tế. Không dựng outage hoặc báo tiết kiệm chi phí từ kịch bản mô phỏng.

## 7. Kiểm chứng, thay đổi phiên bản và nguồn

Báo cáo v4.1 ghi kiểm phần mềm, schema và các luồng trình duyệt đã thực hiện. Nó không chứng nhận tải, đa người dùng, bảo mật đầy đủ hoặc hiệu quả ML. Đo recall/FPR trực tuyến cần nhãn xác nhận; drift không nhãn chỉ là dấu hiệu cần điều tra. [S5]

So với v4.0, tài liệu bổ sung shared state, cohort, mẫu số, trace không có thời gian thành phần, registry và phát hành demo. Yêu cầu MLOps/backend tiếp tục giữ trạng thái PROPOSED; chỉ đổi sang hoàn thành khi có artifact và kết quả tái lập.

- **[S1]** [Hướng dẫn User/Admin v4.1](../ENG01_Prototype_User_Admin_v4.1.md), mục 2–7.
- **[S2]** [OpsStore](../ENG01_Workbench_v4.1.html) (ZIP `prototype_src/ops-store.js`): metrics, selectRuns, makeSpans, simulate, exportSnapshot và hạn mức.
- **[S3]** [Admin](../ENG01_Workbench_v4.1.html) (ZIP `prototype_src/admin.js`): models, evaluation, monitoring, releases và policy.
- **[S4]** [Bridge](../ENG01_Workbench_v4.1.html) (ZIP `prototype_src/bridge.js`): candidate lifecycle, snapshotContext, xóa hồ sơ/phiên.
- **[S5]** [Báo cáo kiểm chứng v4.1](../validation/VALIDATION_REPORT.md), phạm vi và giới hạn.
