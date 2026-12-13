# Feature 001 — Source và chuẩn hóa đầu vào

Ngày: 13/12/2026. Branch: `eng01-input-normalization`.
Phạm vi được giao: bắt đầu kế hoạch ENG01, tạm hoãn ML.
Nguồn: ADD-01 §4.1, ADD-02 §5, ARC-01 và constitution hiện có.

## Kịch bản và tiêu chí chấp nhận

1. **P1 — Chuẩn hóa giữ nguồn:** Với text tiếng Việt tổ hợp, emoji và whitespace, tạo NFC, trim và gộp whitespace thành một dấu cách; đếm từ theo split whitespace và ký tự theo code point. Source luôn giữ chuỗi gốc.
2. **P1 — Bằng chứng:** Một khoảng không rỗng trên normalized_text chuyển về khoảng bao phủ đúng đơn vị chuẩn hóa trên Source gốc. `source[start:end]` là matched_text để truyền converter UTF-16 hiện có. Không dùng offset normalized trực tiếp cho UI/MFI.
3. **P1 — URL:** Nhận URL hợp lệ ở trường riêng hoặc trích từ text; giữ source_id, khoảng và giá trị gốc cho từng lần xuất hiện. Không fetch/DNS, không suy ra rủi ro từ URL, không xóa query/fragment/path hoặc gộp mất provenance.
4. **P2 — Profile:** Có text + URL hợp lệ (kể cả URL nhúng) là TEXT_URL; text không URL là TEXT; chỉ trường URL là URL_ONLY. Profile là dạng input, không tuyên bố model đã hỗ trợ.

## Quy tắc mapping

Mỗi code point chuẩn hóa có một khoảng nguồn `[start,end)` không rỗng. Các ký tự được NFC cùng nhau (starter và dấu tổ hợp, hoặc Hangul Jamo có thể ghép) là một đơn vị: toàn bộ ký tự đầu ra của đơn vị cùng trỏ về khoảng nguồn của đơn vị đó. Khoảng có thể trùng nhau; không giả định mapping một-một hay các start tăng nghiêm ngặt khi Unicode biến đổi. Whitespace bị gộp trỏ về toàn bộ run gốc. Phần trim không tạo ký tự mapping.

Ánh xạ một span trả khoảng bao phủ min(start)..max(end) của các đơn vị liên quan. Đây là khoảng bảo thủ, có thể bao gồm dấu tổ hợp khác thuộc cùng đơn vị; không bịa vị trí chính xác hơn. Các phần tử bool/float, khoảng âm/rỗng/quá biên đều bị từ chối.

## Quy tắc trích URL

Nhận HTTP(S) không phân biệt hoa thường, có biên từ, kết thúc tại whitespace hoặc dấu bao `< > " ' backtick`. Với URL có cặp dấu bao khớp `<...>`, dấu nháy hoặc backtick, giữ nguyên toàn bộ nội dung URL bên trong, kể cả dấu câu cuối path/query/fragment. Với URL trần trong câu văn, bỏ dấu chấm/phẩy/chấm phẩy/chấm than ở cuối token và dấu `) ] }` đóng không cân bằng theo quy ước trích xuất. Không bỏ `?` hoặc thay URL trong Source. Dấu câu cuối URL trần có thể mơ hồ; trường URL riêng giữ nguyên toàn bộ giá trị đã validate. Mỗi candidate phải qua `contracts.validate_url`; candidate không hợp lệ bị bỏ qua và không miễn Cổng 1. Candidate trên 2.048 code point không được cắt để biến thành URL hợp lệ.

Validator dùng local parse cộng kiểm tra host IDNA/IPv6, percent escape hợp lệ và ký tự cấm/control, không DNS. Giữ chuỗi gốc sau validation, không biến IDNA hoặc percent decoding dùng để kiểm tra host thành canonical URL phát hành. Thay đổi này chủ động từ chối các URL sai trước đây lọt qua urlsplit; AnalyzeRequest/Source/embedded extraction dùng cùng quy tắc.

## Đối tượng và interface

- `Source(source_id: str, kind: TEXT|URL, content: str)`: immutable, strict extra fields, text tối đa 10.000; URL tối đa 2.048 và validate HTTP(S).
- `SourceInterval(start: int, end: int)`: strict integer, `0 <= start < end`.
- `NormalizedTextContext(source: Source, normalized_text: str, original_intervals: tuple[SourceInterval,...], word_count: int, char_count: int)`: Source TEXT; counts và số interval khớp output, mọi khoảng nằm trong nguồn. Có thể biểu diễn nguồn toàn whitespace với output rỗng; AnalyzeRequest vẫn từ chối text trắng.
- `normalize_text(source: Source) -> NormalizedTextContext` và `original_span(context, start: int, end: int) -> SourceInterval`: public facade domain.
- `normalize_request(request: AnalyzeRequest) -> NormalizedInput`: dataclass immutable thuộc domain, `sources`, `text_context`, `urls`, `profile`; `has_url` là bool suy từ urls.
- `UrlOccurrence(source_id: str, value: str, start: int, end: int)`: dataclass immutable do normalizer tạo; mỗi occurrence trỏ đúng substring của Source. Source IDs `text`/`url` có phạm vi một lượt, chưa phải ID toàn cục của MFI.

## Ngoài phạm vi đợt này

Không train/tải dataset, không bật detector FIN/URL, không nạp artifact hay sửa API analyze/EngineResponse, không đổi DB/FE/dependency. Inference port cần feature tiếp theo khi chốt input runtime; không đoán interface model trong feature chuẩn hóa. Unit tests mới không thay nghiệm thu model hoặc tích hợp MFI toàn bộ.

## Kiểm chứng

Test NFC tiếng Việt, Hangul Jamo, dấu tổ hợp nhiều/thứ tự khác nhau, emoji, Unicode whitespace/CRLF, trim, span sai, source/interval sai, text 10.000 và URL 2.048, ba profile, URL riêng/nhúng/lặp/không hợp lệ và provenance. Chạy toàn bộ non-integration tests, architecture guard, export schema và kiểm tra docs/CSV. Không cần DB/FE build vì không đổi DB/FE.
