# ENG01 — Đặc tả sản phẩm v4.1

## 1. Mục tiêu và trạng thái sản phẩm

ENG01 hỗ trợ đọc lời mời đầu tư, chỉ ra dấu hiệu cần kiểm chứng và giúp người dùng chọn bước đối chiếu độc lập. Đơn vị phân tích là một bản nội dung tại một thời điểm, có định danh và phiên bản đầu vào. Bản v4.1 mở rộng workbench thành hành trình User–Admin liên thông, đồng thời giữ đề tài nghiên cứu về cảnh báo và giải thích rủi ro lừa đảo đầu tư trực tuyến.

Tác giả và hướng dẫn đã ẩn danh theo vai trò ENG01 và người rà soát. Việc ghi lại thông tin tác giả không hàm ý phê duyệt bản nâng cấp. Tài liệu này thay PRD v4.0 về phạm vi prototype; không biến thiết kế backend thành chức năng đã triển khai.

Sản phẩm hiện có là `ENG01_Workbench_v4.1.html`, mở trực tiếp trong trình duyệt. Quy tắc M0 chạy bằng JavaScript; dữ liệu ở bộ nhớ tab. Không cần máy chủ hoặc API key để dùng bản đóng gói. Model M1–M3, calibration, cơ sở dữ liệu, xác thực và provider LLM chưa được triển khai trong HTML. Hợp đồng `ENG01_OpenAPI_v4.0.json` và schema phản hồi v4.0 được giữ để tương thích.

## 2. Người dùng và không gian làm việc

| Nhóm | Nhiệm vụ | Kết quả cần nhận |
|---|---|---|
| Người nhận lời mời | Kiểm tra nội dung, bổ sung ngữ cảnh, xem phiếu và gửi phản hồi. | Dấu hiệu có vị trí, điều còn thiếu, giới hạn và bước kiểm chứng. |
| Người phân tích | Theo đúng request từ kết quả đến trace và phản hồi. | Bản chụp có phiên bản; không lẫn dữ kiện tự khai với quan sát. |
| Người quản trị tri thức | Soạn mẫu, chạy phản ví dụ, duyệt, phát hành và thu hồi. | Vòng đời có trạng thái, nguồn và lịch sử thao tác. |
| Nhóm nghiên cứu/tích hợp | Chuẩn bị dữ liệu, thí nghiệm và API. | Điều kiện nghiệm thu, cấu hình có thể xuất và trạng thái NOT_RUN rõ ràng. |

Không gian User có năm trang: Kiểm tra lời mời, Bổ sung ngữ cảnh, Phiếu đánh giá, Lịch sử kiểm tra và Hướng dẫn. Admin có 17 trang: Tổng quan, Monitoring, Orchestrator, Trace, AgentOps, Mô hình, Đánh giá, Dữ liệu, Nguồn, Tri thức, Phát hành, Phản hồi, Chính sách, Tích hợp, Nhật ký, Cài đặt và Lô CSV. Bộ chuyển User/Admin tổ chức công việc trong cùng tab; chưa phải đăng nhập hoặc phân quyền máy chủ.

## 3. Phạm vi tổng quát hóa

“Tổng quát hơn” được hiểu theo loại hình đầu tư, kênh, chất lượng đầu vào, chiến dịch và thời gian. Chứng khoán, quỹ, forex, tài sản số hoặc góp vốn là bối cảnh; tên loại tài sản không tự tạo nhãn lừa đảo. Nhóm mẫu nghiên cứu gồm guaranteed_return, broker_impersonation, investment_app, advance_withdrawal_fee, pyramid_referral và coercive_urgency. Các nhãn này có thể đồng thời xuất hiện; M0 hiện chỉ minh họa một phần qua luật quan sát.

Nhãn nghiên cứu scam/non_scam/unknown được quản lý riêng. Unknown không trở thành negative. ENG01 ưu tiên văn bản tiếng Việt và URL được phân tích cấu trúc cục bộ; không tự mở website. OCR/ASR là văn bản đã trích xuất có khai báo chất lượng, không phải model nhận dạng chạy trong prototype. Phát triển ngôn ngữ hoặc adapter mới cần bộ đánh giá riêng.

ENG02 phụ trách phishing từ URL/trang; ENG03 phụ trách tính xác thực media. Điểm của các engine không tự có cùng ý nghĩa xác suất. Ca vận đơn, tuyển dụng hoặc dịch vụ không có ngữ cảnh đầu tư cần trạng thái ngoài phạm vi khi đủ căn cứ; nội dung quá thiếu trả chưa đủ cơ sở. ENG01 không xác nhận giấy phép, thực hiện chuyển tiền hoặc đề xuất mua tài sản.

## 4. Yêu cầu chức năng và phạm vi nghiệm thu

| Mã | Yêu cầu và phần đã có trong prototype | Phần cần triển khai tiếp |
|---|---|---|
| FR-01 | Kiểm nội dung, URL, kênh, revision và chất lượng nguồn. | Adapter được kiểm định; provenance đầy đủ. |
| FR-02 | M0 tạo P1 demo bất biến theo đầu vào. | M1–M3 và calibrator có artifact. |
| FR-03 | Đoạn bằng chứng, loại trừ ngữ cảnh, nguồn hướng dẫn riêng. | Attribution model và retrieval có đánh giá. |
| FR-04 | Gate thiếu dữ liệu, OCR và ngoài phạm vi. | Kiểm định OOD/ngôn ngữ và ngưỡng thật. |
| FR-05 | Tối đa ba câu, sửa câu trả lời, P2 riêng. | Chủ phiên, đồng thời và tiếp tục qua thiết bị. |
| FR-06 | Diễn giải xác định; LLM thật bằng 0. | Retrieval, nguồn đã duyệt, ledger tối đa một lần gửi. |
| FR-07 | Preview request/response và nhánh MFI. | API có auth, transaction và idempotency server. |
| FR-08 | Phiếu, lịch sử, xuất, xóa và vô hiệu kết quả cũ. | Retention và quyền truy cập bền vững. |
| FR-09 | Source draft, fixture ingest, KB editor/regression và lifecycle. | Quyền duyệt độc lập, kho dùng thật và thu hồi runtime. |
| FR-10 | CSV cục bộ; lỗi từng dòng; ID job–dòng; xuất JSON/CSV. | Job backend, quota và vòng đời tệp. |
| FR-11 | Monitoring, trace, AgentOps và kế hoạch đánh giá. | Đo chất lượng model, tải, drift và vận hành thật. |

Các mã nghiệm thu AC-01–AC-16 của tài liệu kiểm thử tiếp tục truy vết đến FR tương ứng. Số màn hình không thay thế điều kiện hoạt động: một ca phải nối được User, hồ sơ, Ops và phản hồi mà không ghi lại điểm P1.

## 5. Ý nghĩa kết quả và dữ liệu dùng chung

Trong demo, `score_type=demo_heuristic`, `heuristic_score` là chỉ số quy tắc và `calibrated_risk_score=null`. NO_STRONG_SIGNAL chỉ nói chưa thấy dấu hiệu mạnh trong nội dung đã đọc; WARNING/HIGH_RISK yêu cầu kiểm chứng theo bằng chứng. ABSTAINED, OUT_OF_SCOPE và ERROR không được gộp thành kết quả âm tính. Không dùng nhãn SAFE hoặc xác nhận pháp lý từ một miền quen thuộc.

P2 là `heuristic_context_index` từ thông tin tự khai. UNKNOWN không cộng điểm; dấu hiệu đã có trong P1 không được tính lại. Sửa câu trả lời tính lại P2, không sửa P1. Phản hồi User tạo hàng chờ Admin; kết luận xử lý quay lại phiếu, vẫn giữ nguyên assessment gốc và chưa là ground truth.

Core giữ nội dung và snapshot; bridge nối thao tác với OpsStore; Admin đọc snapshot qua API cục bộ. Monitoring lọc cohort, thời gian và KB version với cùng mẫu số. `session` gồm lượt evaluator đã chạy, kể cả nội dung mẫu được gắn cờ; `scenario` là kịch bản điều phối riêng. Logical trace tái dựng từ response không phải trace dịch vụ; từng span có `duration_ms=null`. p50/p95 chỉ phản ánh evaluator trong trình duyệt.

## 6. Tri thức, riêng tư và ranh giới phát hành

Nguồn được quản lý bằng cấu hình tự khai trong tab. Quét fixture không crawl URL và không biến ví dụ tự viết thành nội dung của nguồn. Candidate có điều kiện, ví dụ dương và phản ví dụ; regression chạy M0 trên các ví dụ ấy. PASS chỉ kiểm hành vi cục bộ, chưa chứng minh độ đúng tri thức hoặc khả năng tổng quát hóa.

APPROVED khác PUBLISHED; phát hành/thu hồi tạo phiên bản quản trị cho lượt sau. Candidate chưa được dùng trong runtime retrieval hoặc huấn luyện. Snapshot cũ giữ phiên bản; rollback chỉ là preview bất hoạt. Actual LLM sends luôn bằng 0; modeled sends trong AgentOps được hiển thị riêng.

Dữ liệu mất khi tải lại trang. Bản xuất hồ sơ/batch/API preview có thể chứa đầu vào; bản xuất vận hành loại văn bản, URL, tên tệp và ghi chú phản hồi tự do. Xóa toàn bộ phiên khác xóa riêng telemetry; tệp đã tải không bị thu hồi theo thao tác xóa trong tab.

## 7. Điều kiện hoàn thành và thay đổi phiên bản

Prototype đạt yêu cầu khi các luồng liên thông, trạng thái biên, export và purge có kiểm thử; giới hạn mô phỏng luôn nhìn thấy. Nghiên cứu cần dữ liệu có quyền, split nhóm/thời gian, prediction và báo cáo; backend cần kiểm thử quyền, đồng thời, ledger và retention. Số 16.202 bản ghi và benchmark 838 mẫu từ v3 vẫn là LEGACY_UNVERIFIED. Không dùng chúng hoặc ca demo để công bố chất lượng mới.

Changelog v4.1: thay năm khu v4.0 bằng hai không gian 5 User/17 Admin; thêm OpsStore và phản hồi hai chiều; bổ sung source/KB editor, monitoring có bộ lọc và release preview; giữ schema v4.0 tương thích.

Nguồn nội bộ: `ENG01_Prototype_User_Admin_v4.1.md`, mục 2–8; `prototype_src/bridge.js`, USER_PAGES, navigate, purgeSession; `prototype_src/ops-store.js`, recordAnalysis, metrics, review; `prototype_src/admin.js`, pages và render; `validation/VALIDATION_REPORT.md`.
