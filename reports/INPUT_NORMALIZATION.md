# Feature 001 — Source và chuẩn hóa đầu vào

Ngày 13/12/2026; branch `eng01-input-normalization`; base `ca2f268`.

## Sản phẩm

- Source/SourceInterval/NormalizedTextContext bất biến và schema JSON sinh từ Python; không thay schema AnalyzeRequest/EngineResponse/OpenAPI.
- Normalizer thuần NFC/whitespace, đếm code point/từ, mapping bảo thủ theo đơn vị chuẩn hóa về bản gốc, tương thích converter UTF-16 hiện có.
- URL riêng/nhúng có provenance từng occurrence và profile TEXT/TEXT_URL/URL_ONLY; không network, không risk score. Profile không phải capability của model.
- Validator URL chung nay từ chối host/percent escape/ký tự cấm sai cú pháp từng lọt qua urlsplit. Request/response schema giữ nguyên; input sai bị 422 thay vì 503 như trước. URL có cặp dấu bao giữ nguyên dấu câu bên trong.

Đặc tả và interface: [spec](../specs/001-input-normalization/spec.md), [plan](../specs/001-input-normalization/plan.md), [tasks](../specs/001-input-normalization/tasks.md).

## Bằng chứng kiểm thử

Môi trường Python dùng .venv đã có từ checkout gốc; PYTHONPATH trỏ `src` trong worktree. Không cài dependency.

| Kiểm tra | Kết quả |
| --- | --- |
| Baseline `pytest -q -m "not integration"` trước sửa | 73 passed, 20 deselected |
| RED `pytest -q tests/test_normalization.py` | ImportError: chưa có DTO/normalizer |
| GREEN vòng đầu | 47 passed; architecture guard PASS |
| Regression RED Unicode U+0F73 + schema export | 2 failed đúng nguyên nhân: tách sai starter trước canonical decomposition và exporter thiếu DTO mới |
| GREEN sau fix | 49 passed |
| Kiểm tra Unicode tổng hợp có seed 20261213 | 3.000 chuỗi khớp NFC/whitespace của thư viện chuẩn; không phải dữ liệu/đánh giá ML |
| Review độc lập | Không có Critical; 2 Important về URL syntax và dấu câu trong URL có dấu bao; không Minor |
| Regression RED hai finding | 20 failed tái hiện malformed embedded/separate URLs và mất dấu câu trong dấu bao |
| GREEN sau sửa finding | 95 passed khi chạy normalization + contract/API tests; architecture guard PASS |
| Full non-integration cuối | 149 passed, 20 deselected; gồm 76 test của feature |
| Architecture guard cuối | PASS |
| Schema | Hai schema Source/context mới; JSON Schema/OpenAPI khớp nguồn, wire cũ không đổi |
| Tracker/docs | Ba bảng Markdown đồng bộ CSV; liên kết nội bộ và evidence CORE-01 hợp lệ |

Không chạy DB integration/FE build vì không đổi DB/FE; 20 test integration bị deselect không phải PASS. Tests feature không tương đương PASS toàn bộ 58 ca ADD-03. Review bổ sung còn xác nhận URL IPv6 có hậu tố host sai bị từ chối bằng validator/parser hiện có; test hồi quy này đã pass trước khi cần thêm sửa đổi.

## Giới hạn và việc tiếp theo

Chưa nối API với normalizer, chưa có detector FIN/URL/model/Agent/KN hoàn chỉnh. Analyze vẫn trả 503 khi input hợp lệ. Chưa nghiệm thu scoring end-to-end, ML metrics hoặc adapter MFI đầy đủ. Mỗi khoảng normalize có thể trỏ cả cụm dấu tổ hợp; URL nhúng có quy ước dấu câu mơ hồ đã công bố trong spec, URL riêng giữ nguyên. Source và normalized context là dữ liệu tạm khi đưa vào runtime, phải tuân TTL, không log raw.

Tiếp theo: inference/service ports và orchestration Cổng 1 sau khi chốt feature spec; ML tiếp tục chờ người phụ trách bàn giao. Các detector cần source/config/test riêng trước khi bật.

## Change Ledger

| Tệp | Symbol/nội dung | Lý do |
| --- | --- | --- |
| `src/eng01/contracts/source.py`, facade | Source, SourceInterval, NormalizedTextContext | Contract nguồn gốc/mapping immutable |
| `src/eng01/contracts/schemas.py` | validate_url | Chặn URL sai cú pháp để không miễn Cổng 1 sai khi tích hợp sau này |
| `src/eng01/domain/normalization.py`, facade | normalize_text, original_span, normalize_request, NormalizedInput, UrlOccurrence | Chuẩn hóa và giữ provenance cục bộ |
| `src/eng01/export_contracts.py`, `contracts/Source.schema.json`, `contracts/NormalizedTextContext.schema.json` | export | Sinh DTO schema từ nguồn |
| `tests/test_normalization.py` | source/mapping/URL/export tests | Chứng minh Unicode, bounds, profile và wire compatibility |
| `specs/001-input-normalization/` | spec/plan/tasks | Chốt feature trước code và theo dõi kiểm chứng |
| `docs/CONTRACT_DECISIONS.md`, `docs/planning/BACKLOG.csv` và bản xem Markdown | quyết định 10–14, CORE-01 | Ghi phạm vi thực sự hoàn thành và phần còn chờ |
| `README.md`, `docs/NEXT_STEPS.md`, `docs/planning/README.md` | hiện trạng và thứ tự tiếp theo | Normalizer đã có; ML hoãn, ưu tiên công việc không ML |

## Quyết định và review scope

1. Thực hiện feature Source/normalizer trước, các module khác vẫn pending vì cần spec/interface riêng. Rủi ro còn lại: chưa có tích hợp runtime toàn hệ thống.
2. Mapping bảo thủ theo đơn vị NFC để không trỏ sai dấu tổ hợp; span nhỏ có thể highlight cả cụm dấu thay vì một code point.
3. Siết validator URL dùng chung là phụ thuộc cần thiết của has_url; các URL malformed từng được nhận sẽ bị từ chối. Không thay query/path/fragment của URL riêng hoặc có dấu bao khớp.
4. ML/detector accuracy/Cổng 1 tích hợp được reviewer để ngoài feature: chấp nhận hoãn theo phạm vi đã giao, không suy kết quả từ test inject. Adapter/ID MFI toàn cục tiếp tục chờ feature tích hợp. Báo cáo/backlog được kiểm tra bởi root trong lần verify tài liệu cuối. Dấu câu mơ hồ ở URL trần giữ quy ước đã công bố; cần dấu bao hoặc trường URL riêng nếu dấu câu cuối thuộc liên kết.
