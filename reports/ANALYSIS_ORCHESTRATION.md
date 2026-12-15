# Feature 003 — Điều phối phân tích đơn

Ngày: 14/12/2026. Nhánh: `eng01-input-normalization`.

## Thay đổi và trạng thái

`AnalysisService` đã thay stub bằng luồng normalize → extract → Cổng 1 → capability → inference → decision policy → evidence/response. Extractor và inference là ports do application sở hữu. Bootstrap chỉ cấp engine version; không cài detector, tạo model giả hoặc phát hành score mặc định.

Cổng 1 có thể chạy không có model khi extractor đã kiểm tra đầy đủ ruleset được phê duyệt. Nếu extractor chưa sẵn sàng thì không suy ra “không có FIN/HIGH”. Production vẫn thiếu cả extractor và model, vì vậy hành vi mặc định tiếp tục là `503 MODEL_UNAVAILABLE`, health model/detector readiness=false. Guidance/success có điểm hiện được kiểm chứng qua harness, chưa phải demo end-to-end bằng artifact thật.

Service kiểm tra evidence khớp Source gốc và rulebase version, từ chối span ID hoặc rule/locator trùng. Profile không được model hỗ trợ bị từ chối trước predict. Score không bị clamp/coerce, HIGH không sửa xác suất, và lỗi dependency không phản chiếu input/exception qua HTTP. XAI tier 2 SKIPPED; attribution, precedent và P2 chưa có dữ liệu thực.

## Kiểm chứng

| Kiểm tra | Kết quả |
| --- | --- |
| RED trước triển khai | 37 test thất bại vì AnalysisService chưa có interface/orchestration |
| Targeted service/policy/API | 84 passed |
| Toàn bộ Python không DB | 266 passed, 20 integration tests deselected |
| Architecture guard | PASS; không đổi constraints hoặc allowlist |
| Export schema/OpenAPI | Không có diff nội dung trong `contracts/` |
| CSV/Markdown, links, diff và privacy | Ba bảng đồng bộ; không có link cục bộ hỏng hoặc định danh cá nhân đã phát hiện; diff đạt |

Các tests dùng extractor/inference tổng hợp chỉ nằm trong `tests/test_analysis_service.py`; normalizer, policy, DTO, service và HTTP adapter là code thật. Không đưa kết quả harness thành tỷ lệ chất lượng detector/model hoặc PASS các ca ADD-03. Không đổi DB/frontend nên không chạy kiểm thử tạo/drop DB hoặc build frontend trong feature này.

## Giới hạn và việc tiếp theo

- Detector FIN/URL, rule cards, nguồn/config/version và hard negatives còn phải triển khai và đánh giá riêng. `complete=True` là cam kết của adapter về ruleset được phê duyệt, không phải cờ để bật trực tiếp từ catalog.
- Artifact adapter phải kiểm chứng checksum/release/preprocessing/ngôn ngữ/positive-label/calibration và giữ manifest/artifact cố định suốt lượt. Chưa có loader, dataset/model bàn giao hay suy luận thật.
- Chưa persistence P1/TTL, runtime case, Agent/KN hoặc Workbench input/result. CORE-02/03/04/05 và BE-03 chưa được đóng toàn bộ.

## Constitution Check sau triển khai

I — PASS: thay đổi đúng orchestration luồng đơn, không thay ngưỡng/điểm số hoặc mở endpoint. II — PASS: ports/application, predicate/domain, HTTP mapping và bootstrap theo kiến trúc; guard đạt. III — PASS: không cài hoặc đổi dependency. IV — PASS: Python/architecture/export và kiểm tra tài liệu trong phạm vi đã chạy; không thay kiểm chứng artifact/DB còn ngoài phạm vi.

## Change Ledger

| Tệp | Symbol/thành phần | Tác động |
| --- | --- | --- |
| `src/eng01/application/ports.py` | ExtractionResult, RuleExtractor, CalibratedInference, lỗi use case | Interface nội bộ; không phải wire schema |
| `src/eng01/application/services.py` | AnalysisService.execute, _extract | Điều phối và validate evidence; không đọc DB/HTTP/artifact trực tiếp |
| `src/eng01/application/__init__.py` | Public errors | HTTP dùng facade |
| `src/eng01/domain/decision.py`, `__init__.py` | requires_more_context, decide | Dùng chung Cổng 1, giữ nguyên policy |
| `src/eng01/interfaces/http/app.py` | analyze | Map lỗi capability/dependency sang Problem |
| `src/eng01/bootstrap.py` | create_application | Cấp engine version, không cấp adapter giả |
| `tests/test_analysis_service.py` | 37 ca orchestration | Hai cổng, phiên bản/nguồn, lỗi và HTTP qua harness |
| `specs/003-analysis-orchestration/` | spec, plan, tasks | Phạm vi, tiêu chí và tiến độ |
| `docs/CONTRACT_DECISIONS.md`, `NEXT_STEPS.md`, `planning/BACKLOG.*` | Theo dõi | Phân biệt orchestration với runtime thật còn thiếu |
