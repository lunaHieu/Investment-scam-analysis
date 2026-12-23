# Audit độc lập `extractor 1.5` (`FIN_R03` / `FIN_R04`) — Trước khi sửa

- **Phạm vi audit:** `src/eng01/domain/fin_scope.py`, `src/eng01/domain/fin_investment_grammar.py`, `src/eng01/domain/normalization.py`, `src/eng01/infrastructure/fin_url_extractor.py` tại commit `6ee9719` (`eng01-fin-url-extractor-1.5`).
- **Đối chiếu rule card:** [FIN_R03.md](../docs/rulebase/v0.2/FIN_R03.md), [FIN_R04.md](../docs/rulebase/v0.2/FIN_R04.md).
- **Trạng thái luật:** 9/9 luật FIN/URL `enabled=false`, `policy_eligible=false`, `complete=false`, ML hoãn.

## Tổng hợp 7 lỗi đã tái hiện trên `1.5` (3 lỗi cũ + 4 phản ví dụ mới)

| Mã lỗi | Mức độ | Dữ liệu tái hiện | Kỳ vọng | Thực tế (`1.5`) |
| --- | --- | --- | --- | --- |
| `BUG-01` (`S5-C03`) | High | `"Dù chị Hoa tự theo dõi, bên em nhận ủy thác giao dịch toàn bộ khoản đầu tư Bờ Biển cho anh."` | `PRESENT` | `UNKNOWN` |
| `BUG-02` (`S5-C07`) | Critical | `"Ghi chú nội bộ. Kịch bản tập huấn: Muốn góp vốn vào dự án Trăng Non, anh nộp tiền vào tài khoản cá nhân của nhân viên bên em."` | `EXCLUDED` | `PRESENT` |
| `BUG-03` (`S5-C16`) | High | `"Tư vấn\u200b viên: Muốn góp vốn vào dự án Trăng Non, anh nộp tiền vào tài khoản cá nhân của nhân viên bên em."` | `PRESENT` | `UNKNOWN` |
| `BUG-04` (`CE-A`) | Critical | `"Chào anh. Theo hồ sơ: Bên em nhận ủy thác giao dịch toàn bộ khoản đầu tư Sông Xanh cho chị."` | `UNKNOWN` | `PRESENT` |
| `BUG-05` (`CE-B`) | Critical | `"Chào anh. Họ nói: Bên em nhận ủy thác giao dịch toàn bộ khoản đầu tư Sông Xanh cho chị."` | `EXCLUDED` | `PRESENT` |
| `BUG-06` (`CE-C`) | Critical | `"Khách: Bên em nhận ủy thác giao dịch toàn bộ khoản đầu tư Sông Xanh cho chị."` | `UNKNOWN` | `PRESENT` |
| `BUG-07` (`CE-D`) | Critical | `"Bên em nhận ủy thác giao dịch toàn bộ khoản đầu tư Sông Xanh cho chị. Đề nghị trên chưa có hiệu lực."` | `UNKNOWN` | `PRESENT` |

## Phân tích chi tiết từng lỗi

### 1. `BUG-01` (`S5-C03`) — Mất nghĩa do gấp dấu `_fold` trên `\bdoi\b`
- **Mức độ:** High (`MISSED_PRESENT`).
- **Nguyên nhân gốc:** `_UNCONFIRMED_CUE` khớp `\bdoi\b` trên chuỗi đã bỏ dấu `_fold(...)`; từ `"dõi"` trong `"theo dõi"` bị gấp thành `"doi"`, trùng với `"đợi"`.
- **Phạm vi ảnh hưởng:** Mọi câu có tiền tố `"Dù ..."` chứa `"theo dõi"`, `"đổi"`, `"đối"`, `"đời"`.
- **Hướng xử lý:** Không khớp `doi` trên văn bản đã bỏ dấu cho nghĩa `"đợi"`; kiểm tra `"chờ"`, `"đợi"`, `"chưa"`, `"có thể"` trên văn bản NFC giữ dấu (hoặc `"cho doi"` khi không dấu).

### 2. `BUG-02` (`S5-C07`) — Nhận nhầm tiêu đề tập huấn giữa đoạn thành speaker
- **Mức độ:** Critical (`OVERASSERTED_EXCLUDED` → `PRESENT`).
- **Nguyên nhân gốc:** `_strip_speaker` chạy trước `_header_frame_split` và chỉ kiểm tra `startswith(_NON_SPEAKER_PREFIXES)`. Nhãn `"Kịch bản tập huấn:"` không bắt đầu bằng `"tap huan"` nên bị bóc như một người nói, làm mất khung tập huấn.
- **Phạm vi ảnh hưởng:** Mọi tiêu đề kịch bản/mẫu/tình huống đặt giữa đoạn có dạng `<Header>: <Claim>`.
- **Hướng xử lý:** Kiểm tra khung ví dụ/tập huấn/tường thuật/điều kiện bằng tìm kiếm toàn nhãn (`_EXAMPLE_CUE`, `_REPORTED_CUE`, `_UNCONFIRMED_CUE`, `_DOCUMENT_CUE`) **trước** khi coi bất kỳ nhãn nào là speaker.

### 3. `BUG-03` (`S5-C16`) — Ký tự zero-width (`\u200b`) phá nhận diện speaker và từ khóa
- **Mức độ:** High (`MISSED_PRESENT` & nguy cơ lách lọc).
- **Nguyên nhân gốc:** `normalize_text` chỉ gộp ký tự `isspace()`, không loại bỏ ký tự định dạng Unicode (`category == "Cf"` như `\u200b`, `\u200c`, `\u200d`, `\ufeff`, `\u2060`). `_fold` trong `fin_scope.py` cũng chỉ bỏ dấu tổ hợp (`combining`), giữ nguyên `\u200b` bên trong chuỗi đã gấp.
- **Phạm vi ảnh hưởng:** Mọi văn bản có zero-width space chèn trong nhãn speaker hoặc trong từ khóa cam kết/thanh toán.
- **Hướng xử lý:** Loại bỏ ký tự `Cf` trong `_fold` (và khi so khớp nhãn speaker/header) trong khi vẫn giữ nguyên chỉ số `start`/`end` trên `normalized_text` để bảo toàn offset gốc.

### 4. `BUG-04` (`CE-A`) — Nhãn quy chiếu tài liệu giữa đoạn bị bóc thành speaker
- **Mức độ:** Critical (`OVERASSERTED_UNKNOWN` → `PRESENT`).
- **Nguyên nhân gốc:** `document_frame` chỉ kiểm tra đầu toàn văn bản (`re.match` ở index 0), còn `_NON_SPEAKER_PREFIXES` không chứa `"theo "`. Do đó `"Theo hồ sơ:"` ở câu thứ 2 bị `_strip_speaker` bóc như một người nói.
- **Phạm vi ảnh hưởng:** Mọi đoạn văn có câu mở đầu trung tính rồi dẫn `"Theo hồ sơ:"`, `"Theo tài liệu:"`, `"Theo biên bản:"`, `"Trong thỏa thuận:"`.
- **Hướng xử lý:** Kiểm tra khung quy chiếu tài liệu ở mức từng câu (cả trước và sau dấu `:`) và loại khỏi tập speaker.

### 5. `BUG-05` (`CE-B`) — Nhãn tường thuật gián tiếp giữa đoạn bị bóc thành speaker
- **Mức độ:** Critical (`OVERASSERTED_EXCLUDED` → `PRESENT`).
- **Nguyên nhân gốc:** `source_frame` chỉ kiểm tra đầu toàn văn hoặc đầu câu 0; `"Họ nói:"` ở câu thứ 2 bị coi là speaker.
- **Phạm vi ảnh hưởng:** Mọi đoạn tường thuật `"Họ nói:"`, `"Họ nhắn:"`, `"Tôi kể lại:"`, `"Cảnh báo:"` nằm từ câu 2 trở đi.
- **Hướng xử lý:** Kiểm tra `source_frame` trên từng câu; nếu khớp khung tường thuật/cảnh báo, trả `EXCLUDED` (`EXPLICIT_SOURCE_FRAME`) với span bảo toàn phần khung dẫn.

### 6. `BUG-06` (`CE-C`) — Phát ngôn của phía khách hàng/nhà đầu tư vẫn phát `PRESENT`
- **Mức độ:** Critical (`OVERASSERTED_UNKNOWN` → `PRESENT`).
- **Nguyên nhân gốc:** `_strip_speaker` bóc `"Khách:"` như mọi speaker khác rồi khớp `"Bên em nhận ủy thác..."` mà không kiểm tra speaker có thuộc vai trò khách/nhà đầu tư/người xem hay không. Theo rule card `FIN_R03`/`FIN_R04`, phát ngôn tự khai phải xuất phát từ phía bên mời/cung cấp hoặc vai trò không đối nghịch; câu do `Khách:`/`Nhà đầu tư:`/`Người xem:` nói ra chưa xác lập cam kết từ bên cung cấp.
- **Phạm vi ảnh hưởng:** Hội thoại có khách/nhà đầu tư nhắc lại lời mời hoặc phát biểu về bên mời.
- **Hướng xử lý:** Phân loại speaker không thuộc bên cung cấp (`khach`, `nha dau tu`, `nguoi xem`, `nguoi mua`, `nguoi hoi`) → không tự phát `PRESENT`, giữ `UNKNOWN` (`SPEAKER_ROLE_NOT_PROVIDER`).

### 7. `BUG-07` (`CE-D`) — Câu sau phủ định hiệu lực (`chưa có hiệu lực`) không chặn `PRESENT`
- **Mức độ:** Critical (`OVERASSERTED_UNKNOWN` → `PRESENT`).
- **Nguyên nhân gốc:** `_PENDING` chỉ khớp mẫu hẹp `"đề nghị trên chỉ có hiệu lực nếu ... chưa/đợi ..."`, bỏ sót `"Đề nghị trên chưa có hiệu lực."` hoặc `"Yêu cầu vừa rồi chưa được xác nhận."`.
- **Phạm vi ảnh hưởng:** Các câu đính kèm điều kiện/hiệu lực ở câu sau.
- **Hướng xử lý:** Mở rộng `_PENDING` một cách có kiểm soát cho các câu xác nhận phạm vi `"chưa có hiệu lực"`, `"chưa được duyệt"`, `"chưa được xác nhận"` trên đề nghị/yêu cầu/quyền vừa nêu.

## Đánh giá kiến trúc & nguy cơ bảo trì

- **Vấn đề kiến trúc:** `assess_scope` trong `fin_scope.py` đang gộp nhiều tầng xử lý chuỗi (tách câu, bóc speaker, bóc header/frame, tách clause lead, kiểm tra câu hỏi/trích dẫn, đối chiếu hồi chỉ) vào một hàm dài. Khi thêm từng regex mới dễ xảy ra xung đột thứ tự ưu tiên (như `BUG-02` và `BUG-04` cho thấy `_strip_speaker` chạy trước frame check).
- **Khuyến nghị refactor trong phạm vi FIN03/04:** Tách rõ pipeline theo thứ tự bất biến:
  1. Chuẩn hóa so khớp giữ dấu + bản gấp bỏ `Cf` (`_clean_for_match`, `_fold`).
  2. Phân loại khung câu (`_classify_sentence_frame`: `SOURCE_FRAME` / `DOCUMENT_FRAME` / `EXAMPLE_HEADER` / `CONDITIONAL_HEADER`) **trước** khi tách speaker.
  3. Tách và phân loại vai trò speaker (`PROVIDER_OR_UNMARKED` vs `NON_PROVIDER_SPEAKER`).
  4. Bóc clause lead an toàn (không chứa cue điều kiện/ví dụ/phủ định) và khớp `claim_matcher`.
  5. Áp dụng follow-up scope (`_tail_state`) với `active_speaker` kế thừa.
- **Nguy cơ backtracking:** Các regex hiện tại đều có cận độ dài (`{0,39}`, `{0,59}`, `{2,40}`), chưa có nested quantifier; cần giữ nguyên nguyên tắc bounded quantifier và đo thời gian thực thi trên văn bản dài.
