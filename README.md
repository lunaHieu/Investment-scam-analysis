> B12.01–03 đã kiểm chạy thử nội bộ trên `74e2bf4`. 60/60 ca bắt buộc đạt, phiên 20 phút kết thúc PAUSED. Luật, classifier, dense index và LLM giữ tắt. Chất lượng AI, người dùng thật và production còn cổng riêng. [Báo cáo B12](reports/B12_IMPLEMENTATION.md). Các mốc bên dưới giữ làm lịch sử đối chiếu.

# ENG01

**B11 · 22/12/2026:** [Ứng viên phần mềm nội bộ đã kiểm trên commit163bffd](reports/B11_IMPLEMENTATION.md), gồm User/Admin, CORE/Agent, DB, phục hồi và pipeline CI cục bộ. Luật, classifier, dense index và LLM vẫn tắt; CI từ xa, chất lượng model và receiver MFI thật chưa được chứng nhận. Các mốc nền bên dưới được giữ để đối chiếu lịch sử.

**B00 17/12/2026:** [Kế hoạch bốn khối đã duyệt; gói quyết định/ngưỡng B00 chờ duyệt.](docs/planning/B00_DECISION_PACKAGE.md)


Codebase ENG01 ENG01 từ 13/12/2026. Xem [thiết kế v4.1 và ánh xạ 22 màn hình](docs/specs/eng01/v4.1/README.md), [Workbench ngoại tuyến](docs/specs/eng01/v4.1/ENG01_Workbench_v4.1.html) và [thứ tự triển khai](docs/NEXT_STEPS.md). Dịch vụ áp dụng các quyết định đã duyệt theo ENG01 v3.0 và ADD-01–04. [Mục lục tài liệu](docs/README.md).

## Mốc nền ngày 13/12/2026

- Môi trường Python riêng, cấu trúc package, dependency lock và kiểm thử.
- Schema input, EngineResponse, RuleMatch và ModelManifest; OpenAPI xuất từ ứng dụng thật.
- Decision policy đúng ADD-01, kiểm tra điểm biên và phân biệt thiếu model với ABSTAINED.
- Rulebase: định nghĩa FIN/URL/CTX có phiên bản; detector đang DEFINITION_ONLY, chưa bật.
- Source/normalizer thuần: NFC, gộp whitespace, mapping về bản gốc và URL riêng/nhúng có provenance; chưa nối vào API. Xem [kiểm chứng](reports/INPUT_NORMALIZATION.md).
- CaseInput contract/schema độc lập: message/event/snapshot với giới hạn, provenance và thời gian UNKNOWN/DATE/INSTANT; chưa có case API/DB/UI. Xem [kiểm chứng và tái sử dụng nền tảng](reports/CASE_INPUT_CONTRACTS.md).
- API health/analyze khung. Analyze trả 503 MODEL_UNAVAILABLE cho input hợp lệ; không có điểm giả.
- Công cụ lấy đúng Mendeley V2, kiểm tra checksum và thống kê sơ bộ; chưa train hoặc chấp nhận split của publisher.
- Setup local: PostgreSQL 17/pgvector riêng, 15 bảng nghiệp vụ, frontend React/TypeScript và script quản lý BE/FE/DB/retention. Xem docs/LOCAL_SETUP.md và [thiết kế DB](docs/DATABASE.md).
- Kiến trúc modular monolith có dependency guard: xem [ranh giới module](docs/ARCHITECTURE.md). API, nghiệp vụ, PostgreSQL và MLOps được tách rõ; dev.ps1 check kiểm tra import trước khi chạy test.

## Chạy trên Windows PowerShell

Từ thư mục eng01, dùng Python 3.12:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 setup
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 up
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 check -DatabaseTests
```

Mở http://127.0.0.1:5173 để xem Workbench và http://127.0.0.1:8001/docs để xem API. Dùng dev.ps1 down để dừng; volume được giữ lại. Docker Desktop cần chạy Linux engine. Không bật provider LLM hoặc truy cập URL người dùng gửi ở chặng này.

Lấy dữ liệu từ nguồn công khai (khoảng 9,45 MB), không train:

```powershell
.\.venv\Scripts\python.exe scripts/acquire_mendeley.py
```

Giữ raw data trong data/raw, không commit dữ liệu vào Git. acquisition manifest và báo cáo chỉ chứa metadata/thống kê, không chứa từng mẫu raw. Giấy phép nguồn và yêu cầu ghi công nằm trong acquisition manifest; quyền dữ liệu bên thứ ba cần được đối chiếu khi dùng.

## Cấu trúc

| Nơi | Trách nhiệm |
| --- | --- |
| src/eng01/contracts/; contracts/ | Schema nguồn và bản JSON/OpenAPI sinh tự động |
| src/eng01/rulebase/ | Danh mục FIN/URL/CTX và policy có phiên bản |
| src/eng01/domain/ | Quyết định thuần từ tín hiệu và điểm đã có; không tạo xác suất |
| src/eng01/application/ | Use cases và ports, tách HTTP và concrete I/O |
| src/eng01/infrastructure/ | Adapter PostgreSQL/config; inference/provider sau này |
| src/eng01/interfaces/http/ | HTTP validation/serialization/error mapping |
| src/eng01/bootstrap.py; api.py | Composition root và ASGI entry point |
| src/eng01/mlops/; scripts/ | Xử lý dữ liệu ngoại tuyến và command wrapper |
| src/eng01/agent/; knowledge/ | Chính sách Agent và KN; context runtime và KN tham chiếu giới hạn tại CORE024 |
| src/eng01/integrations/mfi/ | Công cụ tương thích, chưa phải adapter đầy đủ |
| architecture/ | Quy tắc phụ thuộc được kiểm tra tự động |
| tests/ | Policy/schema/offset/API/rulebase integrity |
| reports/; docs/ | Kết quả kiểm tra và quyết định triển khai |
| artifacts/ | Model/calibrator khi đã được huấn luyện; hiện chưa có |

Hiện trạng CORE cập nhật tại [CORE024](reports/CORE_024_ACCEPTANCE.md): đã có phiên PostgreSQL/HTTP nội bộ, giao diện hồ sơ/timeline và Agent kiểm ngữ cảnh tất định giới hạn theo khoản, có KN tham chiếu tách khỏi bằng chứng xác minh vụ việc. API thử,9 luật và ML thật giữ tắt mặc định; chưa có LLM hay connector xác minh độc lập. ML do Anti phụ trách riêng; kết quả kiểm phần mềm không phải chất lượng gian lận trên kênh thật. Các phần chưa hoàn tất theo [NEXT_STEPS](docs/NEXT_STEPS.md).
