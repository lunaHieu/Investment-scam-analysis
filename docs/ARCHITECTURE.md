# Kiến trúc và ranh giới module ENG01

**Cập nhật kế hoạch 17/12/2026:** [Lộ trình hoàn thiện bốn khối đang chờ duyệt. Giữ luồng đã duyệt; tài liệu kế hoạch không xác nhận embedding/LLM hoặc toàn bộ scenario runtime đã được triển khai.](planning/AI_AGENT_DELIVERY_PLAN.md)


Quyết định ARC-01, phiên bản eng01-boundaries-1.0, ngày 13/12/2026. Áp dụng trong một repo ENG01. Các quy tắc nghiệp vụ tiếp tục theo ADD-01/02/03; thay đổi này tổ chức mã nguồn và chiều phụ thuộc, không đổi ngưỡng, thang điểm hoặc hợp đồng MFI.

## 1. Kiểu tổ chức

[Kiến trúc prototype v4.1](specs/eng01/v4.1/ENG01_04_Architecture_v4.1.html) mô tả 22 màn hình dùng chung trạng thái trong một tab. Khi nối dịch vụ, application điều phối assessment và kiểm quyền theo hồ sơ, infrastructure thực hiện lưu trữ và ghi telemetry qua port. Frontend hiển thị kết quả được phép xem. Tách quyền xuất phiếu có dữ liệu nguồn khỏi quyền xuất trace đã lược nội dung. [Ánh xạ sang backlog](specs/eng01/v4.1/README.md).

ENG01 dùng modular monolith: một codebase có các module được kiểm soát, backend chạy một ứng dụng. Frontend là một ứng dụng riêng; PostgreSQL là một dịch vụ riêng; MLOps chạy ngoại tuyến bằng lệnh riêng. Một repo không đồng nghĩa một process, một môi trường phụ thuộc hoặc một gói phát hành duy nhất.

Hạn chế số lớp ở mức cần thiết: domain chứa policy; application tổ chức use case và định nghĩa port; infrastructure hiện thực I/O; interfaces chuyển HTTP thành lời gọi use case. bootstrap là composition root, chọn và nối các thành phần cụ thể. Các domain nhỏ được dùng trực tiếp; chưa dựng event bus, service discovery hoặc chia nhiều microservice cho ENG01.

## 2. Bản đồ mã nguồn

```text
eng01/
├── frontend/                       ứng dụng React/TypeScript
├── src/eng01/
│   ├── contracts/                  DTO/schema chung, public facade
│   ├── rulebase/                   định nghĩa/config FIN, URL, CTX và policy version
│   ├── domain/                     quyết định nghiệp vụ thuần
│   ├── agent/                      ranh giới xác minh/P2, chưa triển khai
│   ├── knowledge/                  ranh giới kiểm tra nguồn/mẫu, chưa triển khai
│   ├── application/                use case và ports
│   ├── infrastructure/             PostgreSQL, config; inference/provider adapter sau này
│   ├── interfaces/http/            HTTP validation/serialization/error mapping
│   ├── integrations/mfi/           công cụ tương thích MFI; adapter đầy đủ chưa có
│   ├── mlops/                      acquisition/training/evaluation ngoại tuyến
│   ├── bootstrap.py                composition root
│   ├── api.py                      ASGI entry point giữ ổn định
│   ├── doctor.py                   CLI kiểm tra môi trường
│   └── export_contracts.py         sinh schema/OpenAPI
├── contracts/                      JSON Schema/OpenAPI sinh tự động
├── architecture/constraints.json   chính sách import có thể kiểm tra bằng máy
├── migrations/                     thay đổi schema PostgreSQL qua Alembic
├── requirements/                  lock theo profile khi resolve
├── scripts/                        wrapper lệnh/setup, không chứa thuật toán
├── tests/                          kiểm thử module, kiến trúc và integration
├── data/                           dữ liệu/manifest; raw không commit
├── artifacts/                      model/calibrator phát hành; binary không commit
└── docs/, reports/, infrastructure/ tài liệu, minh chứng và cấu hình triển khai
```

Hai thư mục contracts có vai trò khác nhau: src/eng01/contracts là nguồn Python; contracts ở root là file sinh để đối chiếu tích hợp. Không sửa tay file sinh để giải quyết khác biệt; sửa schema nguồn rồi chạy export và kiểm thử. infrastructure ở root giữ image lock/triển khai, còn src/eng01/infrastructure chứa adapter kỹ thuật Python.

## 3. Chiều phụ thuộc được phép

| Module | Có thể dùng | Không được làm |
| --- | --- | --- |
| contracts | Pydantic và thư viện chuẩn phục vụ schema/parse | Import HTTP, DB, domain, model hoặc training |
| rulebase | contracts và thư viện chuẩn | Gọi DB/LLM, tính xác suất hoặc ghi P1 |
| domain | contracts, public Rulebase | Import FastAPI, SQLAlchemy, provider hoặc MLOps |
| agent | contracts, domain, Rulebase | Sửa P1, truy cập DB/provider trực tiếp |
| knowledge | contracts | Chấm điểm, tự tải nguồn hoặc gọi LLM trực tiếp |
| application | contracts, domain, Rulebase, agent, knowledge; các port do nó sở hữu | Import concrete DB/HTTP/provider hoặc offline MLOps |
| infrastructure | Các port/use case contract, domain và module nghiệp vụ cần cho adapter | Import interfaces/ASGI hoặc code training ngoại tuyến |
| interfaces | application public facade, contracts | Tự chấm điểm, import PostgreSQL/model implementation trực tiếp |
| integrations | contracts; thư viện chuẩn cho mapping | Recompute P1/P2, điều khiển DB hoặc import MLOps |
| mlops | contracts, domain/Rulebase public khi cần tái sử dụng xử lý thuần | Import API/application/DB vận hành để huấn luyện |
| bootstrap/CLI | Module cụ thể được liệt kê trong constraints | Đặt thuật toán nghiệp vụ vào entry point hoặc bỏ qua guard |

Module import module khác qua facade công khai, ví dụ from eng01.domain import decide. Không import eng01.domain.decision từ application hoặc interfaces. Chi tiết implementation có thể thay đổi trong module mà không kéo theo việc sửa mọi caller.

HTTP adapter chỉ biết use case. Với readiness, application nhận DatabaseReadinessProbe; bootstrap truyền adapter check_database đã cấu hình. Vì vậy unit test application có thể dùng probe giả mà không khởi động FastAPI/PostgreSQL. Database và provider không trở thành dependency của business policy.

Agent/Knowledge xử lý state/chính sách thuần khi được triển khai. Application điều phối đọc/ghi hoặc provider qua ports rồi truyền dữ kiện cho các module này; không tạo chu trình bằng cách để agent import application hoặc infrastructure.

## 4. Quyền sở hữu dữ liệu và quyết định

| Đối tượng | Nơi quản lý | Quy tắc |
| --- | --- | --- |
| Schema wire | contracts; HTTP dùng schema đó | Một nguồn Python, bản JSON được sinh |
| Định nghĩa/cấu hình luật | rulebase | Có source/version/maturity; enabled không đồng nghĩa đã đánh giá chất lượng |
| Quyết định P1 | domain, được application điều phối | Điểm từ artifact hợp lệ; policy không nâng số điểm theo luật |
| Bản ghi P1 và phiên xác minh | infrastructure PostgreSQL qua port/application | Trigger/schema hỗ trợ invariant; nghiệp vụ vẫn cần tests/service |
| Fact và P2 | agent cùng application khi triển khai | Không ghi đè P1; không tạo P2 cho ABSTAINED |
| KN/template/candidate | knowledge policy, infrastructure I/O | Duyệt và version trước publish; LLM không sửa score |
| Artifact huấn luyện | mlops tạo, runtime inference adapter đọc | Manifest/hash/model/preprocessing/calibration version phải khớp |
| UI state | frontend | Không tự tính risk score hoặc dùng giá trị fixture thay model |

Migrations vẫn tập trung ở root vì backend hiện dùng chung một database. Điều đó không cho phép các service tùy tiện ghi bảng của nhau. Khi thêm repository, đặt nó trong infrastructure và chỉ đưa port cần thiết cho use case. Chưa xây các repository nghiệp vụ thì không tuyên bố đã kiểm soát truy cập bảng ở tầng service.

## 5. Ranh giới runtime và MLOps

ML library không đồng nghĩa training code. Backend M1 sau này có thể cần scikit-learn/joblib để nạp và suy luận artifact; adapter đó nằm trong infrastructure. Backend không import eng01.mlops, không chạy fit/train, không đọc raw training data hoặc sử dụng notebook.

Các profile trong pyproject.toml:

| Profile | Mục đích |
| --- | --- |
| Base | Contracts/Pydantic |
| api + postgres | HTTP runtime và PostgreSQL/Alembic/config |
| inference-sklearn | Thêm runtime framework cho artifact M1 khi có model thật |
| ml | Công cụ baseline ngoại tuyến; dependency có thể tăng theo nhu cầu training |
| dev | Công cụ test |

Môi trường .venv hiện tại là môi trường phát triển tổng hợp, đã có cả runtime và ML CPU. requirements.lock.txt giữ snapshot môi trường này; các lock riêng trong requirements được resolve cho Windows/Python 3.12. Khi đóng gói Linux/container cần resolve/test tương ứng, không coi lock Windows là bằng chứng mọi platform đã chạy được.

Các lệnh chạy từ project root. Nếu cài wheel và chạy ở thư mục khác, cấu hình ENG01_PROJECT_ROOT trỏ tới workspace/config mong muốn; không suy đường dẫn .env/data từ vị trí file trong site-packages. Production có thể cấp cấu hình bằng environment thay vì .env.

Ví dụ một môi trường backend riêng có thể cài .[api,postgres] và chỉ thêm inference-sklearn khi release yêu cầu. Một môi trường MLOps riêng cài .[ml]. Không cần tách repo hoặc copy mã để thực hiện cách cài này. Runtime vẫn chưa có artifact thật nên không phát hành risk score.

## 6. Frontend và tích hợp MFI

Frontend chỉ giao tiếp qua HTTP; source import phải nằm trong frontend hoặc package JS đã khai báo. Không import Python, raw data, checkpoint hoặc bí mật từ thư mục ngoài frontend. Việc sinh type TypeScript từ schema nếu cần phải có script/version rõ, không đọc các file backend trực tiếp khi chạy UI.

MFI gọi backend ENG01 đã phát hành. Frontend ENG01, script training và raw dataset không phải thành phần cần đưa vào hệ thống MFI. integrations/mfi hiện chỉ có converter offset; đây là vị trí kiểm tra tương thích, không chứng minh adapter đầy đủ đã hoàn thành. Theo ADD-02, phép chuyển EngineResponse sang AnalysisChannel và việc giữ metadata riêng phải được nghiệm thu trước khi tuyên bố tích hợp.

## 7. Kiểm soát tự động

```powershell
.\.venv\Scripts\python.exe -m eng01.architecture_check
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 check -DatabaseTests
```

Checker đọc architecture/constraints.json và AST Python, kiểm tra dependency matrix, import xuyên vào implementation private, module chưa được phân loại, dependency bên thứ ba, I/O trực tiếp trong các lớp thuần và dynamic import thông dụng. Checker cũng kiểm tra import tương đối của TypeScript không thoát khỏi frontend. dev.ps1 check chạy guard trước pytest/build.

Kiểm thử kiến trúc có ca âm để chứng minh các import sai bị chặn, ca dương cho inference library hợp lệ trong infrastructure, và ca khởi động API khi mọi import eng01.mlops bị chặn. Đây là guardrail kiến trúc cho mã hợp tác, không phải sandbox chống mã cố ý lách kiểm tra hoặc thay thế code review.

Khi thêm một module nghiệp vụ hoặc dependency mới: xác định owner, public facade, chiều gọi, port/I/O, profile dependency và tests trước; cập nhật constraints cùng lý do trong quyết định kiến trúc. Không tạo utils/shared chứa lẫn logic chỉ để tránh quy tắc. Nếu thực sự cần đổi ranh giới, thay đổi phải được xem xét như một quyết định thiết kế, không đơn thuần thêm exception cho import đang lỗi.

## 8. Phạm vi đã hoàn thành

Đã chuyển mã hiện có vào đúng lớp, tách composition/HTTP/use case/adapter, đưa acquisition về MLOps, giữ entry point ASGI và command wrapper ổn định, thêm guard và profile dependency. Không đổi schema PostgreSQL hoặc ngưỡng quyết định trong lần này.

Agent/Knowledge chưa hoàn chỉnh tổng quát; [CORE023](../reports/CORE_023_ACCEPTANCE.md) đã nối bộ kiểm ngữ cảnh tất định qua application AgentPort, không có I/O trong agent hay quyền ghi điểm. [CORE024](../reports/CORE_024_ACCEPTANCE.md) bổ sung enrichment KN qua application/KnowledgeRetriever; reference_context riêng, không vào CaseInput evidence hay KnPort.verify, không thay gates/risk. Đường CORE vẫn opt-in, chưa nối LLM/connector xác minh; đã có repository phiên giao dịch, release tri thức ở DB và worker thu hồi payload tạm. Model/extractors/frontend phân tích đầy đủ/adapter MFI còn phải triển khai. Cấu trúc thư mục và tests không tự tạo ra những capability đó. Xem docs/DATABASE.md cho hardening DB và reports/ARCHITECTURE_VALIDATION.md cho lần tổ chức mã.
