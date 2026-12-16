# ENG01 v4.1 · Từ prototype đến hệ thống ENG01

Ngày nhập 16/12/2026, bản nguồn `2026-12-15-complete-01`. [Mở Workbench ngoại tuyến](ENG01_Workbench_v4.1.html) · [Xem 9 hành trình](ENG01_05_UI_Workflow_v4.1.html) · [Tra 22 màn hình](ENG01_04_Architecture_Explorer_v4.1.html) · [Đọc thứ tự triển khai của repo](../../../NEXT_STEPS.md)

Để xem một lượt xuyên suốt, mở Workbench trong trình duyệt, chọn mẫu lời mời, xem căn cứ rồi gửi phản hồi từ phiếu. Chuyển sang Admin để xử lý phản hồi và trở lại phiếu ban đầu. Trạng thái chỉ tồn tại trong tab. Điểm M0 do luật minh họa tạo ra. Màn hình Admin mô phỏng vai trò và các nhánh xử lý. Mọi số đo ghi trong [báo cáo nguồn](validation/VALIDATION_REPORT.md) thuộc phạm vi prototype.

## Đọc theo nhiệm vụ

| Nhiệm vụ | Tài liệu |
| --- | --- |
| Chốt phạm vi, kế hoạch và hợp đồng | [00 Thay đổi](ENG01_00_Nang_cap_va_Huong_phat_trien_v4.1.md) · [01 PRD](docs_md/ENG01_01_PRD_v4.1.md) · [02 PID](docs_md/ENG01_02_PID_v4.1.md) · [03 Protocol](docs_md/ENG01_03_Core_Features_and_Protocol_v4.1.md) |
| Thiết kế luồng User/Admin | [04 Kiến trúc](ENG01_04_Architecture_v4.1.html) · [05 Workflow](ENG01_05_UI_Workflow_v4.1.html) · [13 UI](docs_md/ENG01_13_UI_Prototype_Spec_v4.1.md) · [Hướng dẫn](ENG01_Prototype_User_Admin_v4.1.md) |
| Đánh giá dữ liệu và mô hình | [06 ML](docs_md/ENG01_06_Data_and_ML_Experiment_v4.1.md) · [07 XAI](docs_md/ENG01_07_XAI_and_Evidence_v4.1.md) · [14 Câu hỏi nghiên cứu](docs_md/ENG01_14_Research_Questions_and_Contribution_v4.1.md) |
| Điều phối và vận hành | [08 Agent](docs_md/ENG01_08_Agent_and_Orchestrator_v4.1.md) · [09 MLOps](docs_md/ENG01_09_MLOps_and_Monitoring_v4.1.md) · [10 AgentOps](docs_md/ENG01_10_AgentOps_and_Evaluation_v4.1.md) · [12 Tri thức](docs_md/ENG01_12_Knowledge_Update_v4.1.md) |
| Kiểm tra mức hoàn thiện | [11 Nghiệm thu](docs_md/ENG01_11_Testing_and_Acceptance_v4.1.md) · [15 Ma trận prototype](specs/ENG01_15_Module_Coverage_v4.1.md) · [16 Backlog nguồn](specs/ENG01_16_Implementation_Backlog_v4.1.md) |
| Chuẩn bị demo và phát hành | [17 Trace](specs/ENG01_17_Observability_and_Trace_Contract_v4.1.md) · [18 Vận hành](specs/ENG01_18_Deployment_and_Operations_Plan_v4.1.md) · [19 Kịch bản demo](specs/ENG01_19_Demo_Runbook_v4.1.md) |

## Áp dụng vào repo

V4.1 là bản thiết kế mới cho User/Admin, kiểm thử và nghiên cứu. Các ràng buộc đã duyệt ở [ADD-01](../../../baseline/01_QUYET_DINH_THONG_NHAT.md), [ADD-02](../../../baseline/02_HOP_DONG_TICH_HOP.md) và [ADD-04](../../../baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md) tiếp tục chi phối dịch vụ. [Quyết định hợp đồng](../../../CONTRACT_DECISIONS.md) ghi các điểm cần xử lý trước khi đổi phiên bản.

| Trong gói v4.1 | Cách dùng trong ENG01 |
| --- | --- |
| [OpenAPI thiết kế 4.0.0](ENG01_OpenAPI_v4.0.json), [EngineResponse 4.0](contracts/EngineResponse.schema.json), [SQL tham chiếu](contracts/postgresql_schema_v4.0.sql.md) | Dùng làm mẫu đối chiếu trường dữ liệu. Schema Python và migration trong repo quyết định giao thức và cấu trúc đang chạy. |
| [OperationsSnapshot](contracts/OperationsSnapshot.schema.v4.1.json) và [snapshot mẫu](examples/operations_snapshot.synthetic.json) | Kiểm nguồn lượt chạy, lược dữ liệu, bộ lọc, số mẫu và giá trị chưa đo. Tránh trộn số đo trong trình duyệt với độ trễ dịch vụ. |
| [10 ca demo](examples/demo_cases.csv) và [registry thí nghiệm](contracts/experiment_registry.json) | Dùng ca tổng hợp để kiểm luồng. M0 là luật, M1 là baseline, M2 là encoder, M3 là fusion tương ứng M4 Hybrid trong PID cũ. Ghi cả phiên bản và phương pháp khi so kết quả. |
| RQ1–RQ6 | RQ1/3/6 cần đánh giá phân loại, calibration và đổi nguồn trên dữ liệu thật. RQ2 chờ baseline trước khi so DL. RQ4 so A0–A3 trên cùng P1 và dữ kiện tương ứng. RQ5 đo truy xuất, thu hồi và số lượt gửi thật. |

## Đối chiếu 22 màn hình với backlog đang làm

Mã trong cột phải thuộc [backlog repo](../../../planning/BACKLOG.md). Mã trùng ở tài liệu 16 chỉ có nghĩa trong gói nguồn. Ví dụ BE-02 của ZIP nói về quyền, còn BE-02 của repo là migration và repository. Phần quyền theo hồ sơ được giao cho BE-08.

| Màn hình nguồn | Việc cần kiểm trong dịch vụ | Mã repo |
| --- | --- | --- |
| U01 Kiểm tra lời mời | Lỗi, Cổng 1, locator gốc, đánh dấu kết quả cũ khi sửa input | BE-11, FE-02, CORE-05 |
| U02 Bổ sung ngữ cảnh | Sửa hoặc dừng hỏi, P2 theo fact hiện hành | BE-05, AGK-02, FE-05 |
| U03 Phiếu đánh giá | Chủ phiếu xem kết luận đúng revision | BE-09, FE-06 |
| U04 Lịch sử | Quyền đọc/xóa, hết hạn nguồn, tách batch | BE-08, BE-06, FE-06 |
| U05 Hướng dẫn | Giải thích giới hạn, thao tác bàn phím | FE-06, VAL-06 |
| A01 Tổng quan | Phạm vi đo, số lượt, trạng thái rỗng | BE-10, FE-07 |
| A02 Monitoring | Bộ lọc thống nhất với export | BE-10, FE-07 |
| A03 Orchestrator | Bước thực sự chạy, lý do dừng | BE-11, BE-10 |
| A04 Trace | Liên kết yêu cầu, phiên bản và bước cha | BE-10, FE-07 |
| A05 AgentOps | Ngân sách thử, số gửi thực và fallback | AGK-05, BE-10 |
| A06 Batch | Định danh lô/dòng, lỗi cục bộ, xuất CSV an toàn | BE-04, FE-03 |
| A07 Model registry | Hash artifact, phạm vi hỗ trợ | FND-03, CORE-03, FE-04 |
| A08 Thí nghiệm | Phân biệt kế hoạch và run có bằng chứng | VAL-03, FE-04 |
| A09 Quản lý lô dữ liệu | Quyền, checksum và nguồn nhãn | MLO-01, MLO-07 |
| A10 Nguồn | Giới hạn sử dụng và chống trùng | MLO-07, AGK-03 |
| A11 Tri thức | Sửa nội dung làm mất hiệu lực lần kiểm trước | AGK-06 |
| A12 Phát hành | Tương thích bundle và diễn tập khôi phục | VAL-07, AGK-06 |
| A13 Rà soát | OPEN → RESOLVED có lý do, xử lý xung đột | BE-09, FE-06 |
| A14 Chính sách | Ghim phiên bản và giữ lịch sử | FND-03, VAL-07 |
| A15 MFI | Kiểm mapping, UTF-16 và tắt LLM cục bộ | INT-01, INT-02 |
| A16 Nhật ký | Giới hạn người đọc và dữ liệu được xuất | BE-08, BE-10, FE-07 |
| A17 Riêng tư | TTL, quyền xóa và xuất metadata | BE-06, BE-08, FE-07 |

## Nguồn và phạm vi nhập

[Manifest v4.1](IMPORT_MANIFEST.json) ghi hash ZIP, nguồn và bản làm việc. Đã kiểm 94 mục có trong SHA256SUMS. Nhập 39 tệp phục vụ tra cứu, gồm Markdown nguồn của 12 tài liệu Word và bốn HTML nguyên bản. PRD đã ẩn danh, liên kết đến mã prototype trỏ về Workbench đóng gói, SQL được bọc trong Markdown. Tên tệp dạng chữ trong tài liệu nguồn tham chiếu cấu trúc ZIP. Bản Word, mã dựng, script và các báo cáo chi tiết khác nằm trong ZIP gốc.
