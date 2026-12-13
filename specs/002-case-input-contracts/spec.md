# Feature 002 — Case input contracts

Ngày: 13/12/2026. Branch: `eng01-input-normalization`. Baseline: [ADD-04](../../docs/baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md), ADD-01/02/03 và ARC-01. Đây là bước nền B0, chưa triển khai case API/DB/rules/score hoặc mở lại training.

## Mục tiêu và khả năng tái sử dụng

Nhận một snapshot hồ sơ qua DTO thuần có nguồn, message, event và snapshot website dạng text. Dùng nguyên `Source`/normalizer hiện có cho từng Source; không đổi AnalyzeRequest/EngineResponse hoặc schema MFI, không gom nguồn làm mất offset. Policy và DB hiện có chưa cần sửa trong feature này; case persistence/mapping phải làm feature sau.

## Kịch bản chấp nhận

1. Một text hoặc URL có thể đứng riêng trong `sources`, không bắt tạo message/event. Nguồn giữ nguyên code point/content, chuẩn hóa bằng `normalize_text(source)` khi cần.
2. Nhiều message/event/snapshot tham chiếu nguồn có thật trong cùng case. Message và text snapshot phải trỏ TEXT; declared URL phải trỏ URL. Input không được chứa official verification/score/expected labels.
3. Thời gian UNKNOWN không có date/datetime. DATE chỉ có ngày; INSTANT chỉ có datetime có timezone. Thứ tự list được giữ nguyên, không tự suy ra chronological order.
4. Event là observation do người dùng tự khai hoặc mô phỏng. Event dựa trên bất kỳ Source SIMULATED nào phải mang SIMULATED; nguồn thật và mock vẫn giữ provenance riêng. Case dùng thuộc tính tổng hợp để biết có dữ liệu mô phỏng, không tự coi là verified.
5. Tham chiếu lạ, ID trùng, nhiều nguồn lách tổng text budget hoặc vượt cardinality bị từ chối, không cắt ngầm.

## DTO và giá trị chính xác

Tất cả kế thừa Contract (frozen, extra=forbid). ID là ASCII `[A-Za-z0-9][A-Za-z0-9_.:-]*`, tối đa 160 ký tự. Source hiện có không đổi; chỉ wrapper case kiểm tra ID theo quy ước này.

- `CaseTime(precision='UNKNOWN'|'DATE'|'INSTANT', on_date: date|None, at: AwareDatetime|None)`. Default UNKNOWN; DATE yêu cầu on_date và at=None; INSTANT yêu cầu at và on_date=None. Không tự đổi DATE thành midnight. Không nhận epoch number/bool hoặc epoch string làm thời gian. DATE string chỉ YYYY-MM-DD; INSTANT string dùng timezone Z hoặc +/-HH:MM. Offset timezone phải theo phút nguyên để JSON round-trip không đổi instant, kể cả datetime-object input; offset có giây hoặc phần lẻ bị từ chối trước khi parser có thể làm mất chúng.
- `CaseSource(source: Source, provenance='USER_PROVIDED'|'USER_REPORTED'|'REFERENCE'|'SIMULATED')`. Wrapper giữ content và ID nguồn. REFERENCE có thể biểu diễn ở boundary nội bộ nhưng CaseInput từ người dùng phải từ chối; reference/check chính thức đi từ Knowledge service, không do client tự phong.
- `CaseMessage(message_id, source_id, speaker: str|None=None, occurred: CaseTime=UNKNOWN)`. Speaker không trắng nếu có, tối đa 160; source TEXT.
- `CaseEvent(event_id, kind, source_ids, provenance='USER_REPORTED'|'SIMULATED', occurred=UNKNOWN, amount: Decimal|None=None, currency: str|None=None)`. kind thuộc INVESTMENT_CLAIM, DEPOSIT_REQUESTED, DEPOSIT_REPORTED, WITHDRAWAL_REQUESTED, WITHDRAWAL_BLOCKED_REPORTED, ADDITIONAL_FEE_REQUIRED. source_ids có 1–16 ID khác nhau. amount/currency cùng có hoặc cùng vắng; amount hữu hạn >0 theo Decimal(24,8), tối đa 16 chữ số phần nguyên và 8 chữ số thập phân; currency là unit code bắt đầu bằng chữ cái A–Z, tổng 3–10 ký tự chữ hoa/số. Đây là grammar transport, không chứng nhận ISO/tài sản hợp pháp, không chuyển đổi tiền; mã bắt đầu bằng số chưa được hỗ trợ trong MVP.
- `CaseWebSnapshot(snapshot_id, text_source_id, url_source_id: str|None=None)`. Đây là snapshot text đã được nộp/extract, không phải raw HTML parser/fetch. Metadata mapping về HTML sẽ có feature import riêng; không đổi Source.kind thành HTML.
- `CaseInput(schema_version='case-input-0.1.0', case_id, revision=1, sources, messages=(), events=(), web_snapshots=())`. Revision strict integer ≥1 chỉ biểu diễn input snapshot, chưa là quyền update/authorization hoặc kiểm tra revision DB. `has_simulated_data: bool` là property từ nguồn/event, không cho client gán.

Giới hạn MVP: 1–64 sources; ≤50 messages; ≤50 events; ≤10 web_snapshots; ≤16 Source URL; tổng TEXT raw của sources ≤10.000 code point; từng URL ≤2.048 theo Source. Một source dùng nhiều chỗ chỉ tính một lần. Tất cả source IDs duy nhất; message/event/snapshot IDs duy nhất trong namespace node. ID source và node là hai namespace riêng. Không reject nguồn TEXT chỉ vì chưa có message (hỗ trợ luồng đơn).

## Relation boundary chốt ở B0

Relation là output của extractor/application, không phải client-supplied truth trong CaseInput. Feature sau tạo `CaseObservation`/`CaseRelation` với loại quan hệ, node IDs hai đầu, Source/span evidence và trạng thái SUPPORTED/INSUFFICIENT_CONTEXT; provenance SIMULATED lan truyền từ evidence, không có trường calibrated_probability cho relation. Thiếu time chỉ chặn khẳng định temporal cần time, không chặn predicate điều kiện rõ trong một câu. Chưa tạo model output hoặc endpoint cho relation ở feature input này.

## Giữ nguyên và ngoài phạm vi

Không sửa Source/normalizer, decision policy, DB/TTL, AnalyzeRequest/EngineResponse, API, frontend, training, detector hoặc dependency. Không có endpoint case mới, không chấp nhận case fields ở endpoint analyze cũ. CaseTime là event time khai báo, recorded/received time sau này do application/server cấp. P1/P2/LLM budget theo ADD-04 không được suy từ việc validate DTO thành công.

## Kiểm chứng

Kiểm thử cardinality/tổng text/URL limits, unknown/aware time, source/node duplicates, dangling references, source-kind mismatch, mixed provenance và official-verification injection; Decimal invalid/missing currency; frozen/extra fields; reuse normalizer với emoji/combining marks. Export CaseInput JSON Schema từ Python và chứng minh schema wire cũ không đổi. Chạy non-integration suite và architecture guard; không cần DB/FE tests vì không đổi các phần đó.
