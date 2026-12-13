# Kiểm tra ranh giới kiến trúc ENG01

Ngày 13/12/2026; quyết định ARC-01; constraints eng01-boundaries-1.0.

## Thay đổi đã áp dụng

- Chuyển schema sang contracts, decision policy sang domain, PostgreSQL/config sang infrastructure, HTTP sang interfaces/http và acquisition sang mlops.
- Tách HealthService/AnalysisService trong application. Database readiness là port được bootstrap nối với PostgreSQL adapter; HTTP không import database trực tiếp.
- Rulebase cung cấp config policy bất biến qua facade; domain không tự đọc JSON implementation của module khác.
- Converter UTF-16 nằm integrations/mfi; command acquisition và ASGI entry point cũ vẫn dùng được qua wrapper mỏng.
- Khai báo Agent/Knowledge là ranh giới dự kiến, chưa có implementation. Tách profile api/postgres/inference-sklearn/ml/dev và lock runtime/mlops riêng.

## Bằng chứng

1. Architecture guard đạt cho toàn bộ Python source và frontend imports. Guard kiểm tra dependency matrix không có chu trình, facade/private import, third-party dependency, I/O trong lớp thuần và dynamic import thông dụng. Ca âm xác nhận import sai bị từ chối.
2. 79 kiểm thử runtime đạt, gồm policy/contract/API/offset/acquisition, architecture và PostgreSQL thật. Kiểm thử subprocess chặn import eng01.mlops vẫn khởi tạo được API/OpenAPI.
3. pip check đạt, frontend TypeScript/production build đạt. Dependency resolver tạo runtime profile không có scikit-learn/joblib/pandas; inference-sklearn là profile bổ sung khi artifact thật cần framework này. Không có tuyên bố backend suy luận tương lai không cần ML library.
4. Wheel build đạt; kiểm tra package có module đã chuyển và JSON Rulebase, không giữ module policy.py cũ. Đây là kiểm tra wheel, chưa phải Docker image backend đã nghiệm thu.
5. Dừng/khởi động lại dịch vụ local đạt. API và frontend proxy trả health thật: PostgreSQL ready, model chưa ready. Endpoint analyze và schema OpenAPI 3.1.0 được giữ; không đổi schema database/policy version trong lần tổ chức mã này.
6. 14 tài liệu gốc giữ nguyên checksum. Backlog chỉ cập nhật đường dẫn và minh chứng; các ca nghiệm thu ADD-03 chưa chạy không bị đổi thành PASS.

## Giới hạn

Static import guard là quy tắc kiến trúc cho code hợp tác, không phải security sandbox. Agent/Knowledge, artifact inference thật, extractor, TTL worker và adapter MFI đầy đủ vẫn chưa triển khai. Phân tách module không phải bằng chứng các capability này đã tồn tại. Các lock theo profile được resolve cho Windows/Python 3.12; chưa kiểm thử mọi platform.
