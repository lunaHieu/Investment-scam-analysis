# ENG01 v4.1 — Prototype User và Admin

**Ngày tài liệu:** 15/12/2026.
**Mục tiêu:** thiết kế lại prototype cho cả người dùng và người quản trị, bao phủ hành trình thẩm định nội dung đầu tư, giám sát vận hành, orchestrator, trace, AgentOps, mô hình, dữ liệu, tri thức, phát hành và phản hồi.
**Phạm vi:** ứng dụng HTML độc lập chạy trong trình duyệt; quy tắc thực thi cục bộ và workflow quản trị mô phỏng. Bộ Word/Markdown v4.1 đã được đồng bộ với prototype. Hợp đồng API và EngineResponse cốt lõi giữ v4.0 có chủ đích để bảo toàn tương thích; backend vẫn là đề xuất.

## 1. Cách sử dụng

Mở `ENG01_Workbench_v4.1.html` bằng trình duyệt hiện đại. Không cần Node, Python, khóa API hay máy chủ để dùng file đã đóng gói. Chọn **Người dùng** hoặc **Quản trị viên** tại **Không gian demo**. Đây là chuyển vai trò trong bản demo; không có xác thực tài khoản hay phân quyền máy chủ.

Phiên mới bắt đầu với dashboard trống. Để có dữ liệu, chọn tình huống trong phần thẩm định rồi thực hiện phân tích. Mỗi ca thực sự chạy quy tắc JavaScript tạo ra một bản kết quả và một hồ sơ vận hành. Kịch bản lỗi được kích hoạt riêng trong Admin; chúng thuộc cohort `scenario`, tách khỏi các ca được đánh giá bằng quy tắc.

Dữ liệu được giữ trong bộ nhớ tab, không đưa vào localStorage hay gửi qua mạng. Tải lại trang bắt đầu phiên mới. Muốn giữ hồ sơ, xuất tệp trước khi đóng tab. Bản xuất hồ sơ người dùng có thể chứa nội dung đã nhập; bản xuất vận hành được lược bỏ văn bản gốc, URL gốc và ghi chú phản hồi tự do.

## 2. Không gian User

| Màn hình | Nhiệm vụ | Tương tác chính |
|---|---|---|
| Kiểm tra lời mời | Nhập lời mời đầu tư, URL và nguồn nội dung | Tình huống mẫu; sửa đầu vào; kiểm giới hạn; phân tích; xem kết quả và bằng chứng. |
| Bổ sung ngữ cảnh | Làm rõ các dữ kiện chưa có trong nội dung | Tối đa ba câu; Có/Không/Chưa rõ; sửa; kết thúc sớm; xem chỉ số ngữ cảnh riêng. |
| Lịch sử kiểm tra | Quản lý những ca đã phân tích trong tab | Tìm kiếm, lọc, mở chi tiết, dùng lại đầu vào, xóa từng ca hoặc toàn bộ. |
| Phiếu đánh giá | Xem kết quả theo ca, xuất và yêu cầu thẩm duyệt | Xuất JSON/báo cáo; chọn loại phản hồi; theo dõi kết quả xử lý mô phỏng của Admin. |
| Hướng dẫn | Hiểu kết quả và giới hạn | Cách đọc P1/P2, ý nghĩa trạng thái, cách kiểm chứng độc lập, nguồn tham khảo. |

### Luồng người dùng

Nhập nội dung → phân tích → đọc kết luận ngắn → xem đoạn văn làm bằng chứng → bổ sung những điều chưa rõ → xuất hoặc gửi phản hồi.

P1 gắn với một phiên bản đầu vào. Sửa câu trả lời không sửa P1; sửa nội dung đầu vào làm kết quả hiện tại trở nên cũ và cần phân tích lại. P2 ghi riêng thông tin người dùng tự khai, loại trùng sự kiện; không cộng vào P1 và không phải xác suất lừa đảo. “Chưa rõ” không biến thành một dấu hiệu rủi ro hay xác nhận an toàn.

Mức `NO_STRONG_SIGNAL` có nghĩa chưa thấy dấu hiệu mạnh trong phần nội dung đã cung cấp. Trạng thái `ABSTAINED` thể hiện chưa đủ điều kiện kết luận; `OUT_OF_SCOPE` chỉ ca ngoài miền đầu tư. Cả ba trạng thái đều khác một kết luận xác nhận khoản đầu tư an toàn.

## 3. Không gian Admin

Các màn hình quản trị dùng chung dữ liệu phiên với User. Các nhóm được tổ chức theo công việc vận hành, phát triển tri thức/mô hình và quản trị.

| Module | Nội dung và thao tác |
|---|---|
| Tổng quan | Số ca trong tab, phân bố kết quả, hàng chờ phản hồi và các liên kết đi tới module liên quan. |
| Monitoring | Chọn cohort, xem mẫu số, phân bố trạng thái và thời gian evaluator trong trình duyệt; phân biệt những chỉ số chưa đo. |
| Orchestrator | Chọn ca, xem các bước nhận đầu vào, trích xuất, cổng chất lượng/phạm vi, P1, tri thức, kiểm chứng và diễn giải; chọn từng bước để xem lý do/I/O đã lược. |
| Trace log | Tìm/lọc ca, trạng thái và thành phần; xem phiên bản, sự kiện, snapshot bước xử lý; xuất log. |
| AgentOps | Theo dõi kiểm chứng, câu hỏi, lượt gửi LLM thực, ngân sách mô phỏng, fallback và các trường hợp lỗi. |
| Mô hình | M0 quy tắc đang chạy trong demo; kế hoạch M1 TF-IDF + Logistic Regression, M2 encoder, M3 hybrid; artifact và điều kiện phát hành còn thiếu. |
| Đánh giá | Tách kiểm thử phần mềm khỏi benchmark ML; mô tả metric, mẫu số, protocol và trạng thái chưa chạy. |
| Dữ liệu | Hợp đồng dữ liệu, provenance, split, trạng thái dữ liệu tổng hợp, lỗi chất lượng và điều kiện nghiệm thu. |
| Nguồn | Registry nguồn, nháp cục bộ, phạm vi và quyền; quét fixture và loại trùng trong mô phỏng, không crawl website. |
| Tri thức | Candidate, biên tập điều kiện/ví dụ/phản ví dụ, câu hỏi, kiểm tra cấu trúc nháp, duyệt/xuất bản/thu hồi trong tab. |
| Phát hành | Lịch sử phiên bản, snapshot, so sánh và xem trước bộ cũ; xuất dữ liệu phát hành để bàn giao. |
| Phản hồi | Nhận phản hồi từ User, lọc theo trạng thái, ghi kết luận và lý do; giữ nguyên P1 ban đầu. |
| Chính sách | Cấu hình mô phỏng timeout/diễn giải; lưu phiên bản mới; hồ sơ trước đó giữ cấu hình đã ghim. |
| Tích hợp MFI/API | Xem request/response canonical và nhánh include_explanation=false; xuất payload để triển khai backend sau. |
| Nhật ký quản trị | Các hành động phân tích, phản hồi, cấu hình, candidate và phát hành có mã tham chiếu. |
| Cài đặt | Phạm vi bộ nhớ, trạng thái tích hợp và thao tác xóa dữ liệu phiên. |
| Lô CSV | Nhập và kiểm từng dòng, phân tích cục bộ, mở ca của lô, xuất JSON/CSV có lỗi từng hàng. |

Màn hình có dữ liệu nghiên cứu `NOT_RUN` mô tả hợp đồng và điều kiện cần để phát triển. Nó không báo mô hình đã huấn luyện hoặc service đã triển khai. Các nút phụ thuộc backend/model thật được chặn kèm lý do.

## 4. Liên kết dữ liệu giữa các màn hình

```mermaid
flowchart TD
  U["User: phân tích một ca"] --> R["Hồ sơ và phiên bản đầu vào"]
  R --> P["Bằng chứng và P1"]
  R --> O["Orchestrator và trace"]
  R --> M["Monitoring trong tab"]
  P --> Q["Kiểm chứng: P2 riêng"]
  Q --> O
  R --> F["Phản hồi của người dùng"]
  F --> H["Admin: thẩm duyệt"]
  H --> A["Nhật ký quản trị"]
  H --> R
```

Liên kết quay lại hồ sơ chỉ cập nhật trạng thái xử lý phản hồi; không thay nhãn/điểm P1. Phản hồi cũng không trở thành dữ liệu huấn luyện hoặc ground truth tự động.

### Định danh

Một request có ID duy nhất và `input_revision`. Trace tham chiếu đúng ID đó. Lô CSV dùng ID của job kết hợp số dòng để tránh các lần chạy ghi đè lẫn nhau. Phiên bản quy tắc, schema, KB và cấu hình vận hành được ghim vào snapshot; thay cấu hình sau đó không sửa hồ sơ cũ.

### Hai loại trace

- `LOGICAL_FLOW_SNAPSHOT`: luồng logic được tái dựng từ phản hồi thực của quy tắc trong trình duyệt. Các sự kiện tương tác như phân tích và trả lời câu hỏi được ghi nhận trong tab. Từng span chưa có đo thời gian độc lập.
- `AUTHORED_SCENARIO`: kịch bản lỗi do người thiết kế viết để thử đường đi giao diện. Không có nhà cung cấp LLM, cơ sở dữ liệu hay dịch vụ mạng thật được gọi.

Không được dùng thời gian toàn hàm evaluator để chia giả thành thời gian từng bước. `duration_ms=null` luôn được hiển thị là chưa đo.

## 5. Monitoring: cách đọc đúng số liệu

| Chỉ tiêu | Đang thể hiện | Giới hạn |
|---|---|---|
| Số ca | Số bản đánh giá được ghi trong phiên và cohort đã chọn | Không phải traffic production hay số người dùng thực. |
| Trạng thái | Root status và decision status riêng | HIGH_RISK là kết quả sàng lọc, không phải lỗi thực thi. |
| p50/p95 browser | Phân vị của `performance.now()` quanh evaluator | Không phải độ trễ end-to-end, mạng, database, GPU hay SLO backend. |
| Số span | Snapshot bước logic thuộc các ca đang giữ | Không phải OpenTelemetry trace từ service. |
| Actual LLM sends | Bằng 0 trong bản offline | Lượt gửi trong kịch bản chỉ là `modeled_llm_sends`. |
| Feedback | Hàng chờ/đã xử lý do người dùng thao tác | Không chứng minh tỷ lệ đúng của model. |
| F1, AP, precision, recall, FPR, calibration, drift | Chưa đo nếu chưa có dữ liệu/predictions phù hợp | Không suy từ số ca demo hay tỷ lệ HIGH_RISK. |

Tất cả số đo được giới hạn theo dữ liệu đang giữ trong bộ nhớ. Kho lưu vận hành có hạn mức để tránh tăng vô hạn; khi vượt giới hạn, bản cũ và các liên kết trace của nó bị loại khỏi tập hiện tại. Đây là chính sách bộ nhớ của prototype, không phải retention backend.

## 6. Kịch bản orchestrator

| Kịch bản | Hành vi mong đợi | Không được diễn giải thành |
|---|---|---|
| Kho tri thức timeout | Nhánh suy giảm; trả hướng dẫn cố định | Kho dữ liệu thật đang lỗi. |
| LLM timeout sau SENT | Mô hình hóa đã tiêu một lượt gửi; không retry nhà cung cấp; fallback | LLM thật đã được gọi. |
| Đầu ra sai schema | Mô hình hóa validator chặn output rồi fallback | Đã kiểm thử provider/backend thật. |
| Nguồn thu hồi giữa phiên | Mô hình hóa chặn diễn giải có nguồn không còn hợp lệ | Nguồn FTC/SEC đã bị thu hồi thực tế. |
| MFI không diễn giải | include_explanation=false; 0 gửi thực và 0 gửi mô hình hóa | Một request mạng đã được gửi tới MFI. |

Nếu cấu hình mô phỏng tắt diễn giải, các lỗi phụ thuộc nhánh LLM không được tạo sự cố giả: kịch bản thể hiện `SKIPPED_BY_POLICY`. Kho tri thức lỗi vẫn là một nhánh suy giảm độc lập.

## 7. Tri thức, nguồn và phát hành

Nháp candidate không tự trở thành hướng dẫn hoạt động. Các bước biên tập, kiểm tra, duyệt, xuất bản và thu hồi có trạng thái riêng. Kiểm tra cấu trúc/độ nhất quán của nháp trong prototype không thay thế việc chuyên gia kiểm chứng nội dung hoặc benchmark semantic retrieval.

Nguồn FTC và Investor.gov là hướng dẫn phổ thông được ghi trong v4.0, có phạm vi Hoa Kỳ. Chúng không xác minh giấy phép tại Việt Nam và không phải tiền lệ đã được đối sánh với một ca của người dùng.

Các candidate từ mã quy tắc trong prototype chưa được dùng để huấn luyện hoặc tự thay trọng số P1. Thay đổi KB tạo version/audit cho luồng quản trị. Hồ sơ cũ hiển thị bản đã ghim và thông báo khi phiên bản hiện tại khác; không gắn nhãn nguồn mới cho kết quả cũ. Candidate bị thu hồi không được trình bày là đang hoạt động. Xem trước một release cũ không tự phục hồi candidate đã thu hồi.

## 8. Thiết kế kỹ thuật để tiếp tục phát triển

Ứng dụng được chia thành lõi thẩm định, cầu nối User/Admin, kho vận hành và renderer Admin. Bản phát hành cuối đóng gói tất cả thành một HTML để dễ mở; mã module và script đóng gói vẫn được cung cấp trong ZIP để tiếp tục chỉnh sửa.

- **Lõi thẩm định:** giữ schema `eng01-response.4.0`, luật và điều kiện chất lượng v4.0. `engine_version` cho biết prototype v4.1. Không đổi tên trường để làm vừa UI.
- **Kho vận hành:** bản sao dữ liệu có allowlist; không giữ nguyên văn nội dung/URL trong telemetry; kiểm request ID, revision, P1 và mã câu hỏi khi đồng bộ.
- **Bridge:** nối các thao tác hoàn thành của User vào kho vận hành; chuyển trang không chạy lại phân tích; nối xóa dữ liệu ở cả hai lớp.
- **Admin UI:** đọc snapshot, lọc/chọn và thao tác qua API cục bộ. Không trực tiếp sửa response P1.
- **Đóng gói:** HTML/CSS/JS buildless; không CDN, không khóa API, không fetch URL do người dùng nhập.

Bước triển khai backend tiếp theo là thay adapter bộ nhớ bằng API được xác thực, transaction/idempotency/ledger tại server, TTL và quyền truy cập theo chủ hồ sơ. Sau đó gắn model bundle thật cùng calibrator, schema, manifest và báo cáo đã kiểm tra. Chỉ khi các điều kiện đó hoàn tất mới có cơ sở bật các chức năng production.

## 9. Kịch bản trình diễn gợi ý

1. Mở tab mới, vào Admin Tổng quan: số ca bằng 0; các metric chưa đo giữ nguyên trạng thái chưa đo.
2. Chuyển User, nạp một mẫu mời đầu tư có cam kết lợi nhuận và phân tích.
3. Xem P1, đoạn bằng chứng và nguồn hướng dẫn; sang Bổ sung ngữ cảnh trả lời ba câu, thử sửa một câu.
4. Sang Phiếu đánh giá, gửi phản hồi và xuất hồ sơ khi cần.
5. Sang Admin: tìm đúng mã ca trong Trace log và Orchestrator, chọn từng bước để đọc lý do/I/O đã lược.
6. Mở Monitoring; số liệu chỉ phản ánh ca vừa chạy. Không đổi các metric ML chưa đo.
7. Vào Phản hồi, ghi kết luận thẩm duyệt; quay lại User để xem trạng thái xử lý, P1 vẫn như cũ.
8. Vào Orchestrator/AgentOps, chạy một kịch bản LLM timeout; kiểm cohort mô phỏng, actual sends=0 và modeled sends=1.
9. Tạo nháp tri thức, kiểm tra rồi duyệt/xuất bản mô phỏng; xem lịch sử phiên bản và thao tác thu hồi.
10. Thử CSV mẫu, mở một ca trong lô để thấy liên kết job–dòng–trace; xóa dữ liệu phiên sau khi đã xuất phần cần giữ.

Báo cáo kiểm thử đi kèm ghi rõ những thao tác đã chạy, những kiểm tra tự động và phạm vi chưa kiểm chứng. Không coi bản hướng dẫn này là biên bản nghiệm thu backend hoặc kết quả nghiên cứu.
