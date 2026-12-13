# Chạy ENG01 local

Ngày setup: 13/12/2026. Thực hiện từ thư mục eng01, không phải thư mục tài liệu bên ngoài.

## Địa chỉ

| Thành phần | Địa chỉ |
| --- | --- |
| Frontend React/TypeScript | http://127.0.0.1:5173 |
| Backend API và Swagger | http://127.0.0.1:8001/docs |
| Health | http://127.0.0.1:8001/api/v1/scam/health |
| PostgreSQL riêng của ENG01 | 127.0.0.1:55432; database eng01_dev; runtime user eng01_app |

Password runtime ngẫu nhiên nằm trong .env; credential migration/maintenance/review/admin ở file riêng, đều không commit hoặc đưa vào frontend. Compose dùng .env.db-admin. Database cũ PostgreSQL 13 trên máy được giữ nguyên. PostgreSQL mới chỉ publish trên loopback và dùng volume riêng eng01-local_eng01_postgres.

## Lệnh chính

```powershell
# Lần đầu hoặc khi cập nhật dependency lock:
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 setup

# Tạo/chạy DB, áp dụng migration, chạy BE + FE nền:
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 up

# Kiểm thử backend + PostgreSQL thật + build frontend:
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 check -DatabaseTests

# Xem tiến trình và readiness:
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 status

# Dừng các dịch vụ của dự án, giữ volume/database:
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/dev.ps1 down
```

ExecutionPolicy Bypass chỉ áp dụng cho process PowerShell của lệnh, không sửa policy toàn máy. Khi tạo môi trường mới mà py -3.12 chưa có, truyền -PythonExecutable với đường dẫn Python 3.12 cụ thể cho lệnh setup.

Docker Desktop cần Linux engine đang chạy. Script dùng cấu hình Docker riêng trong reports/local/docker-client, không chạm credentials toàn máy. Registry image hiện công khai và được pin digest trong infrastructure/images.lock.json. Đây là cách tránh lỗi docker-credential-desktop trên đường dẫn log hiện tại của máy. Không cần docker login cho image này.

Nếu muốn chạy BE/FE khi DB tạm dừng, dùng up -SkipDatabase; doctor/UI sẽ báo DB chưa sẵn sàng. down -SkipDatabase chỉ dừng BE/FE. Script không dừng các tiến trình khác chiếm cổng và không xóa volume. Không dùng docker compose down -v trừ khi chủ động muốn xóa toàn bộ database local.

## Migration và dữ liệu

Migration Alembic hiện có 15 bảng nghiệp vụ, extension vector, full-text GIN, bảo vệ P1/P2, lineage, phiên/revision và release tri thức. Không seed dữ liệu nghiệp vụ giả. Kiểm thử dùng transaction rollback hoặc DB test riêng tự tạo/xóa. Chi tiết tại docs/DATABASE.md.

Đã có retention worker cho nguồn/feature tạm và repository giao dịch xác minh. Pipeline ghi yêu cầu phân tích đầy đủ, Agent chọn câu hỏi/tính P2 và Knowledge service vẫn cần phát triển. Worker hiện không thay thế chính sách lưu/xóa metadata, backup và media sau này.

Đã chuẩn bị stack ML CPU cho baseline thống kê. Chưa cài framework deep learning/CUDA hoặc tải checkpoint encoder; cần chọn cấu hình sau khi rà soát dữ liệu. Dataset CSV còn chưa được thu nhận thành công, xem reports/acquisition_status.json.

## Bảo toàn môi trường

- setup không ghi đè .env đã có; không đổi password sau khi volume đã được khởi tạo nếu chưa đổi password trong database.
- requirements.lock.txt và frontend/package-lock.json khóa dependency đã kiểm tra.
- Ranh giới module và profile dependency nằm docs/ARCHITECTURE.md; dev.ps1 check chạy architecture guard trước pytest/build. CLI cũ và endpoint giữ nguyên.
- Health kiểm tra database/extension/migration thật; model/rules/KN vẫn chưa sẵn sàng.
- Logs và PID nằm reports/local; không commit .env, node_modules, raw data hoặc model binary.
- Script up kiểm tra process đã quản lý và port trước khi chạy. down chỉ dừng PID còn khớp project path, command marker và thời điểm tạo.
