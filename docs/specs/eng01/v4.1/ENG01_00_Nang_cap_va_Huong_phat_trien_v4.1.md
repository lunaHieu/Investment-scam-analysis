# ENG01 v4.1 — Gói đầy đủ khớp prototype và đề xuất phát triển

## Kết quả bàn giao

Folder này thống nhất prototype 5 trang User, 17 trang Admin với bộ tài liệu phát triển. So với gói User_Admin_Full trước đó, 12 tài liệu Word/Markdown đã được sửa nội dung lên v4.1; ba trang kiến trúc/workflow được cập nhật; thêm coverage, backlog, observability contract, runbook và tài liệu vận hành.

HTML chính giữ đúng mã đã kiểm chứng. Không thay luật, ngưỡng, điểm hoặc schema của evaluator chỉ để đồng bộ số phiên bản tài liệu.

## Nội dung mới và vị trí

| Nội dung | Vị trí |
|---|---|
| Prototype User/Admin | ENG01_Workbench_v4.1.html |
| PRD, PID, protocol, ML, XAI, orchestrator, MLOps, AgentOps, testing, KB, UI, research | 12 DOCX ở gốc và 12 bản nguồn trong docs_md/ |
| Kiến trúc, Explorer 22 module, walkthrough 9 hành trình | Ba HTML số 04/05 ở gốc |
| Đối chiếu đề xuất → màn hình → source → test | specs/ENG01_15_Module_Coverage_v4.1.md và coverage CSV |
| Kế hoạch triển khai có phụ thuộc và gate | specs/ENG01_16_Implementation_Backlog_v4.1.md |
| Trace/monitoring/export và API vận hành dự kiến | specs/ENG01_17_Observability_and_Trace_Contract_v4.1.md |
| Môi trường, deployment gate và bảo trì package | specs/ENG01_18_Deployment_and_Operations_Plan_v4.1.md |
| Demo từng bước | specs/ENG01_19_Demo_Runbook_v4.1.md |
| Schema/export vận hành minh họa | contracts/OperationsSnapshot.schema.v4.1.json và examples/operations_*.synthetic.json |
| Mã nguồn và builder | prototype_src/ và tools/ |

## Tương thích có chủ đích

UI/tài liệu/mapping mang v4.1. EngineResponse giữ schema_version=eng01-response.4.0, OpenAPI core version 4.0.0 và SQL thiết kế v4.0 vì payload nghiệp vụ chưa thay đổi. Các yêu cầu API vận hành mới được ghi ở spec đề xuất, chưa giả làm endpoint đang chạy. Version matrix là yêu cầu phát triển, không phải các file bị bỏ quên.

## Giới hạn vẫn giữ nguyên

- M0 JavaScript là quy tắc minh họa; M1–M3, calibration và metrics ML chưa chạy.
- P1 bất biến theo revision, P2 riêng; feedback không tự là ground truth.
- Actual LLM sends bằng 0; scenario và số gửi mô hình hóa tách riêng.
- Span là snapshot logic, chưa có thời gian từng service hoặc distributed tracing.
- Candidate KB chưa vào retrieval; rollback chỉ preview.
- Dữ liệu nằm trong tab; User/Admin selector chưa phải phân quyền server.

## Thứ tự đọc đề nghị

Mở README và prototype trước. Dùng ma trận coverage để kiểm đủ mục. Đọc PRD/PID để nắm mục tiêu và giai đoạn; protocol/orchestrator/XAI để giữ ranh giới; ML/research để chuẩn bị thực nghiệm; MLOps/AgentOps/testing/KB để triển khai có kiểm chứng. Backlog là danh sách công việc tiếp theo, không phải danh sách đã hoàn thành.

## Kiểm chứng bản đóng gói

validation/VALIDATION_REPORT.md mô tả các phép kiểm tra prototype hiện có. validation/COMPLETE_PACKAGE_REPORT.md mô tả riêng lần đồng bộ tài liệu và đóng gói này. Hash của HTML chính cho biết ứng dụng không đổi; manifest ghi hash mọi file trong release, trừ chính manifest và SHA256SUMS. Không coi thêm tài liệu là thêm kết quả thực nghiệm.
