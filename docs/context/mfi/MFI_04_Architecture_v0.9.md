# MFI_04_Architecture_v0.9

> Bản chuyển Markdown ngày 13/12/2026 từ `MFI_04_Architecture_v0.9.html`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `0c7e9dfef6af3193a9457368d524509b23e4d0b251f43a9592fcb76b12f22ef0`.

[Phụ lục đầy đủ dữ liệu/mã nhúng và sơ đồ](<MFI_04_Architecture_v0.9_embedded.md>)

**Phạm vi v0.9:** Agent V2 tập trung, KN-First, ngân sách 0–1 lần LLM/analysis_id và duyệt kb_candidates là yêu cầu thiết kế cam kết v0.9. COMMITTED_V09 không đồng nghĩa đã triển khai hoặc nghiệm thu. Prototype chỉ mô phỏng cục bộ. Feedback opt-in (CaseFeedback) là phần mở rộng P2 riêng; P2 Shadow là tên điểm ngữ cảnh, không phải mức ưu tiên phạm vi.

**Trạng thái theo từng khối:** CLIENT CÓ MÃ = hiện có client; CHỈ FIXTURE = mô phỏng; MỚI HỢP ĐỒNG = chưa chứng minh dịch vụ; ĐỀ XUẤT P2 = hướng phát triển; CHƯA CÓ MINH CHỨNG = chưa xác nhận huấn luyện/triển khai. SYNC/ASYNC và P0/P1/P2 là thiết kế, không phải tiến độ. [Báo cáo G1–G5 và minh chứng đóng góp](<MFI_02_PID_v0.9.md>).

### T-shaped: tầm nhìn, phiên bản và dự án

TẦM NHÌN SẢN PHẨM

#### Rộng theo nhu cầu

Đầu vào, tình huống và hành trình người dùng có thể vượt ba core hiện tại. Nhận tệp, trích nội dung và phân tích chuyên biệt là ba mức khác nhau.

PHẠM VI PHIÊN BẢN

#### Cam kết có giới hạn

Ba miền đầu tư, URL/HTML tĩnh và video; ảnh qua OCR P1. Audio/document độc lập chưa cam kết. Đặc tả không đồng nghĩa đã triển khai.

BA KHÓA LUẬN

#### Độc lập và có bàn giao

Mỗi track theo kế hoạch dự án và thực nghiệm riêng; tích hợp dùng chung theo PID. Không giao toàn bộ tầm nhìn sản phẩm cho từng thành viên dự án.

PRD §1.1/§4.1 · PID §3.1/§8.1 · Core Features §4.1 và Phụ lục A.6. Chiều sâu phải có so sánh đóng góp; số mô hình hoặc định dạng không tự chứng minh chất lượng.

[PRD](<MFI_01_PRD_v0.9.md>)[PID](<MFI_02_PID_v0.9.md>)[Core Features](<MFI_03_Core_Features_v0.9.md>)[Architecture](<MFI_04_Architecture_v0.9.md>)[UI Workflow](<MFI_05_UI_Workflow_v0.9.md>)[Prototype](<MFI_06_Prototype_v0.9.md>)

### Quy ước thống nhất v0.9

Bản hợp nhất để rà soát G0. Trang này giải thích thiết kế; dùng [Prototype](<MFI_06_Prototype_v0.9.md>) để trình diễn UI; API dưới đây là contract tích hợp riêng. Sơ đồ và điểm mẫu không phải kết quả mô hình thật.

**P0:** Scope, trạng thái/bất định, snapshot/revision/TTL, ưu tiên tổng hợp đúng và liên kết bằng chứng tối thiểu cho H1. **P1:** OCR được rà soát, đối chiếu hai chiều nâng cao và hoàn thiện tích hợp đủ ba lõi. **P2:** hành vi và xuất hồ sơ mở rộng, chưa triển khai.

`AnalysisSnapshot`: analysis_id, scope, revision, done, expires_at, channels[3], sources, triage, verification_actions. ABSTAINED không có score_type/score/priority; không cộng điểm giữa các lõi. HTML hiện vật được giữ theo Source chuẩn hóa LF và hiển thị như chữ; không dựng DOM hay tải tài nguyên. Brier Score nằm trong hồ sơ đánh giá mô hình.

Thiếu tiếng: VISUAL_ONLY và audio=NOT_EVALUATED. Hỏng hình nhưng tiếng dùng được: AUDIO_ONLY và audio=EVALUATED. Hai trường hợp đều có forgery_category=null. RAM TTL ≤10 phút; hủy theo dõi chỉ dừng client. H1 A/B là chế độ diễn tập, thu chính thức cần giao thức đã duyệt.

18 ca cùng mã trong đặc tả và Acceptance

| Ca | Nội dung | Mức bằng chứng |
| --- | --- | --- |
| CASE-01 | Đa kênh phối hợp | Snapshot fixture |
| CASE-02 | Lời mời thiếu căn cứ | Snapshot fixture |
| CASE-03 | HTML lỗi hoặc trống, hạ cấp B3 → B1 | Snapshot fixture |
| CASE-04 | B3 có biểu mẫu trên tên miền chưa từng thấy | Snapshot fixture |
| CASE-05 | Video mất tiếng và nén mờ | Snapshot fixture |
| CASE-06 | Thông báo bảo trì lành tính | Snapshot fixture |
| CASE-07 | OCR đọc poster (ca bổ sung) | Snapshot fixture |
| CASE-08 | Chạy baseline B0 | Snapshot fixture |
| CASE-09 | Video lỗi sau tiếp nhận | Snapshot fixture |
| CASE-10 | OCR ảnh mờ không đọc được chữ (UNAVAILABLE) | OCR / kế hoạch / metadata |
| CASE-11 | Video hỏng luồng hình, hạ cấp AUDIO_ONLY (ENG-03) | Snapshot fixture |
| CASE-12 | Kiểm thử âm tính hợp đồng API, ranh giới Scope &amp; PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô) (422/413/404/503) | OCR / kế hoạch / metadata |
| CASE-13 | Sổ bằng chứng triển khai và mẫu báo cáo G1–G5 | OCR / kế hoạch / metadata |
| CASE-14 | Agent v0.9 kiểm chứng thích ứng khi chưa đủ ngữ cảnh | Snapshot fixture |
| CASE-15 | KN-First v0.9 ngân sách LLM, idempotency và fallback | OCR / kế hoạch / metadata |
| CASE-16 | Provenance và URL trùng giữa chat, OCR | OCR / kế hoạch / metadata |
| CASE-17 | Feedback được cách ly, duyệt release và rollback | OCR / kế hoạch / metadata |
| CASE-18 | Giao thức H1: định vị bằng chứng và chống báo nhầm | OCR / kế hoạch / metadata |


Header 

MFI



AI SECURITY / MFI-01 · C4 MODEL, ORCHESTRATOR & XAI FORENSICS



## Architecture Explorer v0.9



Kiến trúc Hệ thống, Điều phối MFI & Giải thích Rủi ro Lừa đảo Đa phương thức (v0.9)



C4 Levels 1–3 · Scope · Orchestrator · RAM TTL
In / Xuất PDF sơ đồ




4 Key Architecture Summary Stats 

**C4 Levels 1 → 3**
Ngữ cảnh · Runtime · Orchestrator · 3 Lõi ENG01



**Sync vs. Async**
Kết quả từng kênh · POST/GET snapshot



**Orchestrator 3 Tầng**
Điều phối hiện tại · quan hệ mục tiêu · TTL



**6 Mẫu Thiết kế**
Router · Scatter-Gather · Bulkhead · Sandbox



5 Multi-View Navigation Tabs 


Main Interactive Workspace: SVG Graph + Sticky Spec Inspector 

### 





−
100%
+
Vừa khung




**Nhãn trong sơ đồ nguồn**




Tác nhân (Actors)
Lõi ENG01 theo kế hoạch dự án cần xác nhận
Mở rộng & Điều phối MFI
Design Patterns, An toàn & Registry
Luồng đồng bộ (Sync)
Bất đồng bộ / MFI
Hạ cấp / Frozen Weights




Sơ đồ mô tả quan hệ thiết kế. Nhãn mức bằng chứng trên mỗi khối cho biết phần có mã, fixture, hợp đồng hoặc đề xuất; bấm khối để xem căn cứ và người phụ trách đề xuất.



Interactive Decision Walkthrough Simulator 

Interactive walkthrough



### Mô phỏng luồng định tuyến, Orchestrator & xử lý tình huống biên



Kiểm tra cách hệ thống áp dụng Scope-Driven Strategy, Scatter-Gather, Bulkhead Async Worker và máy trạng thái hạ cấp an toàn theo đặc tả MFI-03 v0.9.




Ca chuẩn v0.9CASE-01 — Đa kênh phối hợpCASE-02 — Lời mời thiếu căn cứCASE-03 — HTML lỗi hoặc trống, hạ cấp B3 → B1CASE-04 — B3 có biểu mẫu trên tên miền chưa từng thấyCASE-05 — Video mất tiếng và nén mờCASE-06 — Thông báo bảo trì lành tínhCASE-07 — OCR đọc poster (ca bổ sung)CASE-08 — Chạy baseline B0CASE-09 — Video lỗi sau tiếp nhậnCASE-10 — OCR ảnh mờ không đọc được chữ (UNAVAILABLE)CASE-11 — Video hỏng luồng hình, hạ cấp AUDIO_ONLY (ENG-03)CASE-12 — Kiểm thử âm tính hợp đồng API, ranh giới Scope & PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô) (422/413/404/503)CASE-13 — Sổ bằng chứng triển khai và mẫu báo cáo G1–G5CASE-14 — Agent v0.9 kiểm chứng thích ứng khi chưa đủ ngữ cảnhCASE-15 — KN-First v0.9 ngân sách LLM, idempotency và fallbackCASE-16 — Provenance và URL trùng giữa chat, OCRCASE-17 — Feedback được cách ly, duyệt release và rollbackCASE-18 — Giao thức H1: định vị bằng chứng và chống báo nhầm

Luồng kỳ vọng từ Acceptance; không chạy backend/mô hình. Mở Prototype để thử giao diện mô phỏng; contract API cần kiểm thử tích hợp riêng.



Technical Footnotes 

#### Kiến trúc C4 và các mẫu thiết kế (v0.9)



Thiết kế v0.9 trình bày **C4 Levels 1–3** cùng **6 mẫu thiết kế hệ thống** đặc thù cho MFI-01: *Scope-Driven Strategy* (khóa ranh giới ENG01 vs. MFI), *Scatter-Gather & URL Parallel Router*, *Non-Intrusive Triage Matrix* (không cộng gộp điểm), *Hybrid Sync/Async + Progressive UI*, *Bulkhead Isolation & giới hạn hàng đợi (circuit breaker là phương án nâng cao)* và *Parser tĩnh không egress*.



#### Tài liệu đối chiếu & Nguyên tắc bất biến



`MFI_01_PRD_v0.9.docx` · `MFI_02_PID_v0.9.docx` · `MFI_03_Core_Features_v0.9.docx` · `MFI_04_Architecture_v0.9.html`.



Nguyên tắc khoa học: Tách biệt *Xác suất đã hiệu chỉnh* (ENG-01) khỏi *Điểm nghi vấn* (ENG-02/03); thiếu dữ liệu không mặc định là an toàn (`missing ≠ false`); Grad-CAM luôn kèm lưu ý giới hạn kỹ thuật.







### Điều phối, liên kết và hỗ trợ xác minh

Hiện có đặc tả routing, snapshot, bảo toàn kết quả và khử trùng nguồn. Chưa chứng minh tương quan ngữ nghĩa hoặc giải quyết mâu thuẫn. Mục tiêu liên kết cần nguồn/evidence có định vị, loại quan hệ, provenance, phạm vi và trạng thái xác minh; chỉ cùng lượt không đủ gộp thực thể.

Khác điểm giữa đầu tư và phishing không mặc định mâu thuẫn vì đánh giá khác vấn đề. Dấu hiệu deepfake không xác nhận lời mời là lừa đảo. Tách model confidence, evidence quality và risk severity; không cộng/trung bình ba điểm.

Quan hệ mục tiêu theo Architecture — Quan hệ bằng chứng/Core Features §4.1; kiến trúc extension chỉ chốt sau duyệt use case. Mọi quyết định mới vẫn TARGET_NOT_COMMITTED; không thêm endpoint hoặc graph database trong lần sửa này.

### Bộ v0.9 — đúng sáu tệp

PRD quản lý giá trị/phạm vi; PID quản lý thực hiện; Core Features quản lý hành vi, nghiên cứu ở Phụ lục A và nghiệm thu ở Phụ lục B. Architecture chứa cấu trúc, contract/API, trạng thái và vận hành. UI Workflow và Prototype là HTML độc lập, đã nhúng sơ đồ/dữ liệu cần thiết.

Không cần index, JSON, SVG hoặc PDF rời. Bản thảo giữ ba lớp phạm vi và sáu rủi ro thiết kế; năng lực mục tiêu chưa phải triển khai đã nghiệm thu.

### Contract kỹ thuật và quan hệ bằng chứng

#### 1. Vai trò và tương thích

Tài liệu này tập hợp chi tiết kỹ thuật được chuyển khỏi PID và Core Features. OpenAPI nhúng trong Architecture là nguồn chuẩn cho cấu trúc wire/schema; tài liệu này giải thích invariant và vận hành contract. Architecture Explorer là nguồn cấu trúc hệ thống. V0.8 là tái cấu trúc tài liệu, không bổ sung endpoint, không đổi cấu trúc request trực tiếp của ba lõi, không xác nhận có backend mới.

#### 2. Contract và các thực thể

2.1. Bảng hợp đồng thực thể cốt lõi (Core Entities & Invariants)

| Entity | Trường dữ liệu chính | Quy tắc bất biến (Invariants) |
| --- | --- | --- |
| AnalysisRequest | scope, text, url, static_html, phishing_mode, video | Kiểm tra trường theo Scope. HTML cần URL. Video hợp nhất dùng Base64. Dữ liệu OCR được rà soát riêng. |
| ScamResult (ENG-01) | AnalysisChannel với engine ENG-01, status, score_type, score, evidence[], attributions[] | COMPLETED/DEGRADED dùng calibrated_probability. ABSTAINED: score_type/score/priority/threshold=null và evidence/attributions=[]. |
| PhishingResult (ENG-02) | AnalysisChannel với engine ENG-02, mode (B0/B1/B3), score, threshold, evidence[], attributions[] | Dùng suspicion_score. B3 thiếu HTML hoặc lỗi giải mã thì trả B1/DEGRADED khi URL hợp lệ. |
| DeepfakeResult (ENG-03) | AnalysisChannel với engine ENG-03, mode, audio, forgery_category, evidence[], warnings[] | VISUAL_ONLY: audio NOT_EVALUATED; AUDIO_ONLY: audio EVALUATED; cả hai nhãn tổ hợp null. AUDIO_VISUAL mới có nhãn bốn nhóm khi đã đánh giá đủ. |
| AnalysisSnapshot (MFI) | analysis_id, scope, revision, done, expires_at, channels[3], sources, triage, verification_actions | Đúng ba engine, ID duy nhất và tham chiếu hợp lệ. done tương đương hết kênh chạy. Ưu tiên lấy mức cao nhất; không tính trùng nguồn. |

2.2. Danh mục Endpoints FastAPI & Quy tắc định tuyến Scope

| Method &amp; Endpoint | Phân hệ phụ trách | Scope hợp lệ | Chức năng &amp; Quy tắc điều phối |
| --- | --- | --- | --- |
| POST /api/v1/scam/analyze | ENG-01 (ENG01) | eng01, nckh | Nhận văn bản hoặc URL. Trả AnalysisChannel của ENG-01. |
| POST /api/v1/phishing/analyze | ENG-02 (ENG02) | eng02, nckh | Nhận URL, HTML tĩnh tùy chọn và B0/B1/B3. Trả AnalysisChannel của ENG-02. |
| POST /api/v1/deepfake/analyze | ENG-03 (ENG03) | eng03, nckh | Nhận video MP4/MOV dạng multipart/form-data. Trả AnalysisChannel của ENG-03. |
| POST /api/v1/analyze | Orchestrator (MFI) | nckh, eng01, eng02, eng03 | Nhận AnalysisRequest; trả 202 và AnalysisSnapshot đầy đủ. Location và Retry-After: 1. Có thể done=true nếu mọi kênh đã kết thúc. |
| GET /api/v1/analyze/{analysis_id} | Orchestrator | Tất cả | 200 snapshot đầy đủ; 404 nếu không có mã hoặc hết hạn. Không gia hạn TTL khi GET. |
| POST /api/v1/ocr | Adapter OCR (P1) | nckh | JSON OcrRequest gồm scope=nckh và ImageInput Base64. 200 OcrResult; người dùng sửa và áp dụng trước phân tích. |

2.3. Ví dụ hợp đồng — Endpoint ENG-01: POST /api/v1/scam/analyze (Investment Scam)

| Ví dụ request /api/v1/scam/analyze (JSON)<br>{<br>"scope": "eng01",<br>"text": "Cam kết lợi nhuận cố định 18% mỗi tháng. Vui lòng chuyển tiền vào tài khoản cá nhân để giữ suất."<br>}<br>Response đầy đủ: AnalysisChannel ENG-01 trong CASE-01.snapshot.channels của Core Features — Phụ lục B.<br>ABSTAINED: score_type, score, priority, threshold đều null; evidence/attributions rỗng. Brier Score thuộc hồ sơ đánh giá mô hình. |
| --- |

2.4. Ví dụ hợp đồng — Endpoint ENG-02: POST /api/v1/phishing/analyze (Phishing Web)

| Ví dụ request /api/v1/phishing/analyze (JSON)<br>{<br>"scope": "eng02",<br>"url": "https://ngan-hang-mau.example/bao-tri",<br>"static_html": "&lt;html&gt;\n&lt;body&gt;Thông báo bảo trì hệ thống.&lt;/body&gt;\n&lt;/html&gt;",<br>"phishing_mode": "B3"<br>}<br>Response đầy đủ: AnalysisChannel ENG-02 trong CASE-06.snapshot.channels của Core Features — Phụ lục B.<br>CASE-03 kiểm tra B3 → B1. CASE-04 kiểm tra biểu mẫu HTML và liên kết bằng chứng. |
| --- |

2.5. Ví dụ hợp đồng — Endpoint ENG-03: POST /api/v1/deepfake/analyze (Deepfake AV)

| Ví dụ /api/v1/deepfake/analyze (multipart/form-data)<br>scope = eng03<br>video = tệp MP4/MOV thực tế, &lt;=30 MiB và &lt;=30 giây.<br>Response đầy đủ: AnalysisChannel ENG-03 trong CASE-05.snapshot.channels của Core Features — Phụ lục B.<br>CASE-11: AUDIO_ONLY; CASE-09: không giải mã được. Không dùng request_template chưa gắn media để gọi backend. |
| --- |

2.6. Ví dụ hợp đồng — Endpoint Hợp nhất MFI: POST /api/v1/analyze

| Ví dụ request /api/v1/analyze (JSON)<br>{<br>"scope": "nckh",<br>"text": "Cam kết lợi nhuận cố định 18% mỗi tháng. Vui lòng chuyển tiền vào tài khoản cá nhân để giữ suất.",<br>"url": "https://kiem-tra-tai-khoan.example/xac-minh"<br>}<br>HTTP 202 phải trả AnalysisSnapshot đầy đủ theo Architecture — Contract/API.<br>Snapshot đủ ba kênh và nguồn tham chiếu: xem CASE-01.early_snapshot/snapshot trong Core Features — Phụ lục B (cần gắn video thật để tái hiện toàn ca).<br>GET /api/v1/analyze/{analysis_id}: 200; không tồn tại/hết hạn:404. Chỉ nhận revision mới hơn, dừng khi done=true hoặc hết hạn. |
| --- |

#### 3. Giới hạn, vòng đời và an toàn

Hiệu năng & Bất đồng bộ: p95 đề xuất ≤ 1,5 giây cho văn bản/URL/HTML và ≤ 5 giây cho video. Ghi phần cứng, điều kiện và mốc đo. Client tích hợp dự kiến đọc snapshot mỗi giây cho đến khi done=true hoặc lượt hết hạn; prototype UI chưa thực hiện polling API.

Bảo mật: HTML hiện vật luôn hiển thị bằng textContent; parser không có egress. Loopback, ưu tiên cùng origin; chỉ cho phép CORS tới origin Workbench cụ thể, không mở wildcard hoặc file:// cho triển khai thật. Cache-Control: no-store. Không log/lưu đĩa hiện vật; RAM TTL <=10 phút. Kiểm chứng vòng đời media và cấu hình hệ điều hành ở G4.

Khả năng tái lập (Reproducibility): Khóa phiên bản mô hình, ngưỡng quyết định τ và bộ kịch bản kiểm thử chuẩn để kết quả nhất quán giữa các lần chạy demo.

POST /api/v1/analyze trả 202, Location trỏ mã lượt và Retry-After: 1; snapshot có thể done=true nếu xử lý xong ngay. GET trả nguyên khối; client chỉ cập nhật revision mới hơn, chỉ có một request polling đang chạy, bỏ mọi phản hồi sai mã/Scope. Hủy theo dõi không hủy job server.

text <=12.000 ký tự; url <=2.048; static_html <=250.000. Đếm theo Unicode code point. Vị trí văn bản dùng UTF-16 [start,end), HTML chuẩn hóa LF và số dòng từ 1. Ảnh <=5 MiB; video <=30 MiB, <=30 giây. Base64 kiểm tra cú pháp, MIME thực và byte sau giải mã. HTTP body tối đa 48 MiB; vượt giới hạn byte/body trả 413, sai nội dung/thời lượng/Scope trả 422.

400 JSON/multipart lỗi; 404 mã lượt không tồn tại/hết hạn; 413 vượt dung lượng; 422 dữ liệu/Scope không hợp lệ; 503 hết năng lực trước tiếp nhận. Problem có code, message, detail; mọi phản hồi no-store. Một kênh lỗi sau tiếp nhận được phản ánh qua status, các kênh khác tiếp tục.

expires_at không đổi trong một lượt và <=10 phút từ lúc nhận. Hết hạn phải thu hồi hiện vật/snapshot và dừng worker. Bản triển khai ban đầu single-worker RAM; mở rộng nhiều worker cần thiết kế bộ nhớ tạm chung và TTL trước triển khai. Không tự thêm Redis hay lưu bền vững vào bản này.

source_id, evidence_id, attribution_id duy nhất; evidence trỏ đúng Source, attribution trỏ đúng evidence. Không sửa HTML gốc rồi giữ locator cũ. Triage chỉ trỏ evidence tồn tại, không lặp source_id. Ngưỡng phân LOW/MEDIUM/HIGH do hồ sơ từng lõi chốt trên validation; fixture không đặt ngưỡng sản xuất.

Bản triển khai cục bộ và các giới hạn trên phải được kiểm thử trên backend thật. Mục tiêu p95 là đề xuất kế thừa, không phải kết quả đo. Các yêu cầu chức năng về dữ liệu thiếu/lỗi xem Core Features §3; không tự suy từ schema rằng các nhánh mô hình đã được bàn giao.

#### 4. LLM tùy chọn — kiểm soát ngân sách và lỗi

CF12, cam kết thiết kế v0.9: KN-First + 0–1 lần LLM/analysis_id ở ORC-02; chỉ bật trên backend sau kiểm thử và cấu hình provider. Thiếu kênh không làm phát sinh bằng chứng hoặc điểm giả; dùng các kênh hợp lệ hiện có. Ngân sách tối đa một lần thử mỗi analysis_id, tính cả timeout/lỗi/hủy; polling, bấm lại, đổi góc nhìn hoặc revision không tạo ngân sách mới. Trên server phải đặt chỗ nguyên tử theo khóa phiên, có idempotency và cache gắn revision/fingerprint; không retry ngầm. Nếu revision đổi sau khi đã dùng ngân sách thì dùng fallback cho ngữ cảnh mới.

LLM chỉ sắp xếp/chọn template lời khuyên đã duyệt, trả AdviceDraft theo schema đóng và evidence_ids thật. Renderer dùng câu cố định của template; không nhận câu tự do, điểm mới, nguồn mới hoặc kết luận pháp lý từ LLM. Hiện vật là dữ liệu không tin cậy, không phải lệnh; không đưa raw URL/HTML/video hay dữ liệu định danh tới dịch vụ ngoài. Với ranh giới local hiện tại, provider ngoài mạng không được bật mặc định.

Timeout hoặc hủy tác vụ (đề xuất timeout 1 giây, cần chốt theo ngân sách p95), lỗi provider, circuit open, ID/template lạ, sai schema, sai evidence hoặc hết ngân sách đều chuyển sang template tĩnh. Fallback không làm hỏng snapshot và không sửa kết quả lõi. Nếu LLM nằm trên đường tới hạn, p95 tổng phải gồm thời gian chờ và được đo; không mặc định giữ mục tiêu cũ.

Architecture — Danh mục lỗi tập trung code, phân loại lỗi bắt buộc và suy giảm tùy chọn. Log chỉ giữ mã lỗi, phiên bản/policy và số lần thử, không hiện vật. Client preview chỉ kiểm tra chính sách với provider giả; giới hạn phải được thực thi ở server thật trước nghiệm thu.

Áp dụng nguyên tắc 0–1 call + fallback FIN-19 như người dùng đã cung cấp; không khẳng định đã đối chiếu toàn bộ tài liệu FIN-19. Các kiểm soát giảm nguy cơ phát sinh thông tin không có căn cứ, không tạo bảo đảm tuyệt đối “không hallucination”.

#### 5. Adapter mỏng và provenance

Giữ nguyên DirectScamRequest, DirectPhishingRequest, DirectDeepfakeRequest và AnalysisChannel của ba lõi. Adapter OCR/nguồn mới chỉ chuẩn hóa về text, url, static_html hoặc media hợp lệ; không thay kiến trúc lõi, không tạo thang điểm hay rulebase mới. Phân tích HTML dùng đúng Source chuẩn hóa LF như v0.6.

Contract kế thừa từ v0.7 có source_provenance tùy chọn trong envelope AnalysisRequest ở Scope nckh và trong Source. Giá trị có thể gồm raw_text, pasted_url, static_html, uploaded_video, ocr_extracted, user_edited_ocr. Đây là nguồn do client/adapter khai báo, không phải xác minh danh tính hoặc nội dung; trường này không được đưa vào core input/feature vector. Chỉ cho key của hiện vật có trong request, ENG01 riêng không nhận metadata MFI.

Cùng URL trong chat và ảnh OCR dùng chung source_id trong một analysis; Source hợp các origin, hai kênh vẫn giữ bằng chứng riêng nhưng triage chỉ dẫn một lần cho nguồn đó. Chuẩn hóa bảo thủ: scheme/host lowercase, bỏ port mặc định; giữ scheme http/https, path case, query/thứ tự và fragment. Không tự xóa tracking params, gộp www/subdomain hoặc coi hai trang khác nhau là một nguồn. So sánh/dedup không truy cập mạng.

Client v0.9 gửi provenance sau khi OCR được sửa và áp dụng; chỉnh tay phải cập nhật origin. Backend v0.9 kiểm tra metadata và quản lý source_id; server v0.6 có thể từ chối trường mới bằng 422. Vì thế nâng tầng điều phối lên contract v0.9 trước tích hợp; không đổi contract trực tiếp của các lõi.

#### 6. Các hành vi kỹ thuật cần khớp Core Features

CF01: đổi Scope/góc nhìn hoặc hủy theo dõi phải abort request client, dừng polling, xóa snapshot và bỏ phản hồi đến muộn. Hủy theo dõi không hủy job server; TTL vẫn áp dụng. Các trường persona_mode và điều kiện H1 là trạng thái giao diện, không gửi trong request phân tích.

CF02: khi COMPLETED/DEGRADED, ENG-01 dùng calibrated_probability. ABSTAINED có score_type/score/priority/threshold=null và evidence/attributions rỗng. Brier Score là chỉ số đánh giá phiên bản, không phải điểm của hiện vật.

CF03–CF04: B0 là quy tắc URL, B1 là mô hình URL, B3 dùng URL và HTML tĩnh. B0/B1 không suy luận từ HTML. HTML chuẩn hóa LF là Source định vị; không sửa nguồn rồi giữ locator cũ. B3 thiếu/lỗi HTML nhưng URL hợp lệ chuyển B1/DEGRADED; vượt giới hạn request vẫn trả lỗi theo contract.

CF05–CF06: VISUAL_ONLY có audio=NOT_EVALUATED; AUDIO_ONLY có audio=EVALUATED; cả hai DEGRADED và forgery_category=null. Chỉ AUDIO_VISUAL đã đánh giá đủ hai luồng mới có nhãn bốn nhóm. Không có luồng hợp lệ thì ERROR/UNAVAILABLE và không sinh điểm. Chỉ chạy nhánh đơn mô thức khi lõi bàn giao hỗ trợ.

CF07: văn bản dùng UTF-16 [start_char,end_char), HTML line từ 1 trên Source LF, video tính giây. Attribution phải trỏ Evidence và Source có thật; thiếu neo thì không bật liên kết. Không bắt buộc trường shap_values/dom_stats ngoài schema.

CF08: OCR endpoint riêng trả OcrResult; UNAVAILABLE bắt buộc text="", urls=[] và ocr_confidence=null. Không tạo snapshot phân tích khi chưa có nội dung được áp dụng. Chỉnh bản trích phải cập nhật origin.

CF09: snapshot có đúng ba engine; dùng mức cao nhất của kênh COMPLETED/DEGRADED để xếp ưu tiên, không cộng điểm. Mỗi source_id chỉ dẫn một evidence trong triage. Khi chưa có kết quả hợp lệ và còn chạy: PENDING; đã xong: INSUFFICIENT_EVIDENCE. Chỉ một kênh được nộp không bị phạt vì thiếu hai kênh khác.

FactObservation/ContextReview/AdviceDraft thuộc COMMITTED_V09; CaseFeedback opt-in giữ PROPOSED_P2. Contract bổ sung POST /api/v1/verify/start, /api/v1/verify/answer và /api/v1/explanations; chưa có minh chứng backend nghiệm thu. Metadata MFI không trở thành đặc trưng lõi. Error Catalog phân loại lỗi bắt buộc và suy giảm tùy chọn; kiểm soát server thật phải được nghiệm thu riêng.

#### 8. Ranh giới mở rộng quan hệ bằng chứng

Contract hiện tại hỗ trợ Source/Evidence/Attribution, provenance, kết quả kênh và tổng hợp ưu tiên; chưa có mô hình wire tổng quát cho quan hệ ngữ nghĩa, xác minh thực thể hoặc xử lý mâu thuẫn. Contract v0.9 bổ sung endpoint xác minh/giải thích; các quan hệ ngữ nghĩa tổng quát vẫn chưa có endpoint. Mô tả mục tiêu dưới đây là đầu vào thiết kế, chưa phải schema hoặc endpoint có thể gọi.

| Mức tích hợp | Phạm vi và trạng thái |
| --- | --- |
| Điều phối | Chọn kênh theo Scope/đầu vào, xử lý độc lập, snapshot và tổng hợp không cộng điểm; đã có đặc tả, triển khai theo registry. |
| Liên kết bằng chứng | Dedup/provenance hiện có là nền tảng; quan hệ nguồn, tuyên bố và thực thể cần căn cứ riêng. Liên kết ngữ nghĩa tổng quát: TARGET_NOT_COMMITTED. |
| Hỗ trợ xác minh theo quan hệ | Giải thích căn cứ hỗ trợ/đối lập, quan hệ chưa chắc và dữ kiện cần bổ sung. Không ghi đè lõi; năng lực mới cần quyết định phạm vi và đánh giá. |

Khi thiết kế extension được duyệt, cần biểu diễn được nguồn đích/nguồn gốc hoặc evidence IDs, loại quan hệ, căn cứ/vị trí, người hoặc thành phần tạo quan hệ, phiên bản, phạm vi/thời điểm và trạng thái xác minh. Không yêu cầu graph database hay mô hình mới chỉ để lưu quan hệ; lựa chọn kiến trúc sau khi có use case và yêu cầu đã chốt.

Quan hệ “cùng URL”, “được trích từ”, “đề cập đến”, “hỗ trợ” và “mâu thuẫn” có ý nghĩa khác nhau. Chỉ cùng lượt hoặc chuỗi tên giống nhau không đủ gộp thực thể. URL xuất hiện trong text là liên kết có thể truy vết, chưa xác minh chủ sở hữu hay người đại diện. Giữ locator/provenance và tránh dùng bản dẫn xuất như nguồn xác nhận độc lập.

Model confidence phải gắn phương pháp/thang đo/miền đánh giá; evidence quality phải nêu chất lượng, thiếu sót và xác minh nguồn; risk severity phải nêu hậu quả/ngữ cảnh. Không tạo số mới từ trường score hiện có để thay cả ba. Nếu chưa có định nghĩa hoặc bằng chứng, hiển thị chưa đánh giá thay vì suy diễn hoặc gán giá trị giả.

Phân tích form action, tài nguyên ngoài hoặc dấu redirect chỉ dựa trên URL/HTML tĩnh đã cung cấp; không chạy script, follow redirect hoặc tải website sống. Phát hiện sâu mới và quan hệ audio-visual theo thời gian phải có artifact/giao thức đã bàn giao trước khi công bố. Nâng schema cần quy tắc tương thích, phiên bản và ca kiểm thử mới được duyệt; chưa có extension trong prototype thì không hiển thị như capability thật.

### Feedback và phát hành có kiểm duyệt

#### 1. Phạm vi và quyền quyết định

Duyệt/publish kb_candidates từ KN-First là cam kết thiết kế v0.9; feedback opt-in của người dùng là P2. Chưa có minh chứng dịch vụ cập nhật hoặc MLOps thật trong hồ sơ. CF13 quản lý hành vi opt-in và xuất phiếu; tài liệu này quản lý quy trình sau tiếp nhận. Vai trò được xác nhận theo PID §9; không tự gán quyền xuất bản hoặc coi bản thảo là release đã duyệt.

#### 2. Tiếp nhận, cách ly và phát hành có kiểm duyệt

CF13, P2: thu phản hồi báo nhầm/bỏ sót bằng cơ chế opt-in riêng. Mặc định không lưu hoặc gửi. Phiếu CaseFeedback chỉ xuất metadata sau xác nhận: analysis_id, loại phản hồi, model_versions, reference_release_id nếu biết, consent_to_export và review_status=QUARANTINED_UNREVIEWED. Không raw text, URL, HTML, ảnh/video, mã OTP, danh tính hoặc ghi chú tự do trong phiếu mặc định.

Phiếu là nghi vấn cần rà soát, không phải nhãn ground truth và không tự vào train/validation/test. Muốn giữ mẫu hiện vật để tái hiện phải có đồng ý riêng, quyền sử dụng, quy trình khử định danh và kho cách ly với thời hạn lưu được duyệt. Vòng đời phản hồi có chủ đích này tách khỏi TTL 10 phút của hiện vật phân tích; không âm thầm biến session thành kho lưu lâu dài.

Pipeline v0.9 cho kb_candidates (nguồn feedback opt-in chỉ bật ở P2): tiếp nhận → cách ly → người rà soát xác minh nhãn/nguồn → loại trùng thực thể/miền/chủ thể và đối chiếu tập test khóa → tạo candidate dataset/reference release → kiểm tra quyền dữ liệu, schema, lỗi nhãn và poisoning → người có thẩm quyền duyệt → phát hành manifest/checksum/version → theo dõi và rollback. Người chuẩn bị và người phê duyệt phải khác nhau; log ghi quyết định và bằng chứng.

SEC/IAPD là nguồn tham chiếu cần thẩm định phiên bản/quyền dùng. Cập nhật dùng snapshot từ nguồn chính thức đã được duyệt, không tự crawl hoặc cập nhật từ lời khai người dùng. Manifest ghi nguồn, ngày lấy, quyền sử dụng, checksum, schema, diff số bản ghi, release trước, reviewer và trạng thái duyệt; không phát hành nếu thiếu minh chứng. NOT_FOUND không đồng nghĩa không được cấp phép hoặc lừa đảo.

Không dùng test khóa để chọn candidate, ngưỡng hay đánh giá lại sau mỗi feedback. Duy trì holdout độc lập và manifest chia tập; feedback trùng test chỉ ghi nhận cho giám sát, không trộn vào huấn luyện. Quyền đọc/ghi kho feedback, quyền duyệt release và xuất bản phải tách nhau.

Rollback: chọn manifest trước đã biết tốt, kiểm tra checksum, chuyển active release nguyên tử, xóa cache tham chiếu liên quan và chạy smoke test. Ghi lý do, người duyệt, release mới/cũ; giữ candidate lỗi trong cách ly để điều tra. Không sửa lại snapshot cũ thành kết quả của release mới. Đây là cam kết thiết kế v0.9 cho candidate tri thức; chưa có minh chứng dịch vụ cập nhật hay MLOps thực tế trong bộ bàn giao.

Tham chiếu: CaseFeedback trong OpenAPI; CF13/AT29/CASE-17 trong Core Features/Acceptance; Architecture — Mẫu release giữ DRAFT_NOT_RELEASED cho tới khi có quyết định duyệt và minh chứng thực tế.

OpenAPI chuẩn — nhúng trong Architecture

```text
{
"openapi": "3.1.0",
"info": {
"title": "MFI-01 — Rà soát rủi ro lừa đảo đa phương thức",
"version": "0.9.0",
"description": "Bản hợp nhất v0.9 để rà soát G0. Hợp đồng đề xuất; không phải backend hay kết quả thực nghiệm. Client tích hợp dự kiến dùng AnalysisSnapshot; prototype giao diện hiện tại chỉ mô phỏng cục bộ, không kết nối API. Xem đặc tả MFI-03 và bộ nghiệm thu cùng phiên bản. Contract kế thừa v0.7 bổ sung provenance; v0.9 giữ contract phân tích hiện có và bổ sung contract Agent/KN-First. Provenance ở envelope MFI; ba hợp đồng lõi độc lập giữ nguyên. Agent V2/KN-First là contract thiết kế cam kết v0.9 với /verify/start, /verify/answer, /explanations; chưa có minh chứng backend nghiệm thu. CaseFeedback opt-in vẫn là đề xuất P2. Các schema không được tham chiếu bởi paths không phải API đã mở."
},
"servers": [
{
"url": "http://127.0.0.1:8000",
"description": "Local loopback sandbox (single-worker in-memory PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô))"
}
],
"tags": [
{
"name": "Workbench",
"description": "Luồng điều phối đa kênh và phân quyền Scope (POST 202 + GET polling theo analysis_id)."
},
{
"name": "OCR (MFI Only)",
"description": "Cầu nối PaddleOCR (ADP-03) trích xuất văn bản và URL từ ảnh chụp màn hình/poster để người dùng rà soát trước khi phân tích."
},
{
"name": "ENG01 Independent",
"description": "Ba endpoint chạy độc lập giữ nguyên ranh giới, thang đo và mô hình lõi của 03 Dự án."
}
],
"paths": {
"/api/v1/ocr": {
"post": {
"tags": [
"OCR (MFI Only)"
],
"operationId": "extractOcr",
"summary": "Trích xuất văn bản & URL từ ảnh để người dùng rà soát trong Scope nckh (ADP-03 / CF08)",
"description": "Chỉ khả dụng trong phạm vi MFI. Kết quả trích xuất được trả về Workbench để người dùng xác nhận/chỉnh sửa trước khi gọi /api/v1/analyze. Ảnh mờ không đọc được chữ trả status=UNAVAILABLE và không tự suy diễn.",
"requestBody": {
"required": true,
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/OcrRequest"
}
}
}
},
"responses": {
"200": {
"description": "Bản trích xuất để người dùng rà soát hoặc trạng thái không trích xuất được nội dung văn bản từ ảnh.",
"headers": {
"Cache-Control": {
"schema": {
"type": "string",
"const": "no-store"
},
"description": "Không cache dữ liệu lượt hoặc lỗi."
}
},
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/OcrResult"
}
}
}
},
"400": {
"description": "JSON hoặc multipart không đọc được.",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/Problem"
}
}
},
"headers": {
"Cache-Control": {
"schema": {
"type": "string",
"const": "no-store"
}
}
}
},
"413": {
"$ref": "#/components/responses/PayloadTooLarge413"
},
"422": {
"$ref": "#/components/responses/UnprocessableEntity422"
},
"503": {
"$ref": "#/components/responses/ServiceUnavailable503"
}
}
}
},
"/api/v1/analyze": {
"post": {
"tags": [
"Workbench"
],
"operationId": "createAnalysis",
"summary": "Tạo lượt phân tích theo Scope (Hybrid Sync Fast-Path + Async Bulkhead Worker)",
"description": "Xác thực Scope-Driven Strategy tại cổng tiếp nhận. Các kênh nhẹ (ENG-01, ENG-02) có thể trả ngay kết quả sớm trong snapshot 202; kênh video nặng (ENG-03) chạy nền trên Bulkhead Worker Pool và được cập nhật dần qua GET /api/v1/analyze/{analysis_id}.",
"requestBody": {
"required": true,
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/AnalysisRequest"
}
}
}
},
"responses": {
"202": {
"description": "Đã tiếp nhận lượt phân tích. Snapshot ban đầu có thể chứa kết quả Pha 1 (Sync Fast-Path).",
"headers": {
"Cache-Control": {
"schema": {
"type": "string",
"const": "no-store"
},
"description": "Không cache dữ liệu lượt hoặc lỗi."
},
"Location": {
"$ref": "#/components/headers/AnalysisLocation"
},
"Retry-After": {
"$ref": "#/components/headers/PollRetryAfter"
}
},
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/AnalysisSnapshot"
}
}
}
},
"400": {
"description": "JSON hoặc multipart không đọc được.",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/Problem"
}
}
},
"headers": {
"Cache-Control": {
"schema": {
"type": "string",
"const": "no-store"
}
}
}
},
"413": {
"$ref": "#/components/responses/PayloadTooLarge413"
},
"422": {
"$ref": "#/components/responses/UnprocessableEntity422"
},
"503": {
"$ref": "#/components/responses/ServiceUnavailable503"
}
}
}
},
"/api/v1/analyze/{analysis_id}": {
"get": {
"tags": [
"Workbench"
],
"operationId": "getAnalysis",
"summary": "Lấy snapshot hiện tại theo mã lượt phân tích",
"description": "Workbench polling định kỳ (mặc định mỗi 1 giây) theo revision và dừng khi done=true hoặc lượt hết hạn TTL trên PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô) (tối đa 10 phút theo expires_at).",
"parameters": [
{
"name": "analysis_id",
"in": "path",
"required": true,
"description": "Mã định danh lượt phân tích tạm thời trên PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô).",
"schema": {
"type": "string",
"pattern": "^[A-Za-z0-9_-]{1,80}$"
}
}
],
"responses": {
"200": {
"description": "Snapshot hiện tại của lượt phân tích. Dừng polling khi done=true.",
"headers": {
"Cache-Control": {
"schema": {
"type": "string",
"const": "no-store"
},
"description": "Không cache dữ liệu lượt hoặc lỗi."
}
},
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/AnalysisSnapshot"
}
}
}
},
"404": {
"$ref": "#/components/responses/NotFound404"
},
"503": {
"$ref": "#/components/responses/ServiceUnavailable503"
}
}
}
},
"/api/v1/scam/analyze": {
"post": {
"tags": [
"ENG01 Independent"
],
"operationId": "analyzeScam",
"summary": "Phân tích độc lập ENG01 1 — Investment Scam (ENG-01 · ENG01)",
"description": "Vận hành độc lập qua ADP-01 (tự xử lý văn bản và đặc trưng URL cơ bản khi scope=eng01, không phụ thuộc ADP-02). Xuất xác suất đã hiệu chỉnh (calibrated_probability) hoặc ABSTAINED với score=null.",
"requestBody": {
"required": true,
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/DirectScamRequest"
}
}
}
},
"responses": {
"200": {
"description": "Kết quả kênh ENG-01.",
"headers": {
"Cache-Control": {
"schema": {
"type": "string",
"const": "no-store"
},
"description": "Không cache dữ liệu lượt hoặc lỗi."
}
},
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/AnalysisChannel"
}
}
}
},
"400": {
"description": "JSON hoặc multipart không đọc được.",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/Problem"
}
}
},
"headers": {
"Cache-Control": {
"schema": {
"type": "string",
"const": "no-store"
}
}
}
},
"413": {
"$ref": "#/components/responses/PayloadTooLarge413"
},
"422": {
"$ref": "#/components/responses/UnprocessableEntity422"
},
"503": {
"$ref": "#/components/responses/ServiceUnavailable503"
}
}
}
},
"/api/v1/phishing/analyze": {
"post": {
"tags": [
"ENG01 Independent"
],
"operationId": "analyzePhishing",
"summary": "Phân tích độc lập ENG01 2 — Phishing Web Tĩnh (ENG-02 · ENG02)",
"description": "Phân tích URL và HTML tĩnh trong Zero-Trust Sandbox DOM (BeautifulSoup/lxml + nh3, không mở URL sống, không chạy JS). Hỗ trợ chế độ B0/B1/B3 và tự động hạ cấp an toàn B3 → B1 (status=DEGRADED) khi thiếu/lỗi HTML.",
"requestBody": {
"required": true,
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/DirectPhishingRequest"
}
}
}
},
"responses": {
"200": {
"description": "Kết quả kênh ENG-02.",
"headers": {
"Cache-Control": {
"schema": {
"type": "string",
"const": "no-store"
},
"description": "Không cache dữ liệu lượt hoặc lỗi."
}
},
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/AnalysisChannel"
}
}
}
},
"400": {
"description": "JSON hoặc multipart không đọc được.",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/Problem"
}
}
},
"headers": {
"Cache-Control": {
"schema": {
"type": "string",
"const": "no-store"
}
}
}
},
"413": {
"$ref": "#/components/responses/PayloadTooLarge413"
},
"422": {
"$ref": "#/components/responses/UnprocessableEntity422"
},
"503": {
"$ref": "#/components/responses/ServiceUnavailable503"
}
}
}
},
"/api/v1/deepfake/analyze": {
"post": {
"tags": [
"ENG01 Independent"
],
"operationId": "analyzeDeepfake",
"summary": "Phân tích độc lập ENG01 3 — Deepfake Hình–Tiếng (ENG-03 · ENG03)",
"description": "Nhận tệp video ngắn qua multipart/form-data. Hỗ trợ AUDIO_VISUAL (4 nhóm FakeAVCeleb), tự động hạ cấp VISUAL_ONLY (audio=NOT_EVALUATED, forgery_category=null) khi mất luồng tiếng và gắn cảnh báo nén mờ nếu chất lượng thấp.",
"requestBody": {
"required": true,
"content": {
"multipart/form-data": {
"schema": {
"$ref": "#/components/schemas/DirectDeepfakeRequest"
},
"encoding": {
"video": {
"contentType": "video/mp4, video/quicktime"
}
}
}
}
},
"responses": {
"200": {
"description": "Kết quả kênh ENG-03.",
"headers": {
"Cache-Control": {
"schema": {
"type": "string",
"const": "no-store"
},
"description": "Không cache dữ liệu lượt hoặc lỗi."
}
},
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/AnalysisChannel"
}
}
}
},
"400": {
"description": "JSON hoặc multipart không đọc được.",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/Problem"
}
}
},
"headers": {
"Cache-Control": {
"schema": {
"type": "string",
"const": "no-store"
}
}
}
},
"413": {
"$ref": "#/components/responses/PayloadTooLarge413"
},
"422": {
"$ref": "#/components/responses/UnprocessableEntity422"
},
"503": {
"$ref": "#/components/responses/ServiceUnavailable503"
}
}
}
},
"/api/v1/verify/start": {
"post": {
"operationId": "startUnifiedVerification",
"summary": "Mở phiên Agent V2 tập trung",
"description": "Chỉ Scope nckh. Đọc candidate_questions từ các Engine, namespace theo engine_id + ctx_rule_id, khử trùng theo fact/question_id đã duyệt. Chọn tối đa 3 câu; EARLY_STOP nếu không có câu phù hợp. Không gọi LLM. Cùng idempotency_key và payload trả cùng phiên; key trùng payload khác trả 409.",
"x-maturity": "COMMITTED_V09",
"requestBody": {
"required": true,
"content": {
"application/json": {
"schema": {
"type": "object",
"additionalProperties": false,
"properties": {
"analysis_id": {
"type": "string",
"minLength": 1
},
"idempotency_key": {
"type": "string",
"minLength": 1
}
},
"required": [
"analysis_id",
"idempotency_key"
]
}
}
}
},
"responses": {
"200": {
"description": "Kết quả contract thiết kế v0.9; cần kiểm thử backend trước nghiệm thu.",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/VerificationSession"
}
}
}
},
"404": {
"description": "Không tồn tại hoặc hết TTL."
},
"409": {
"description": "Revision cũ hoặc yêu cầu trùng khác payload."
},
"422": {
"description": "Sai Scope, câu hỏi, câu trả lời hoặc nội dung."
},
"503": {
"description": "Dịch vụ chưa sẵn sàng."
}
}
}
},
"/api/v1/verify/answer": {
"post": {
"operationId": "answerUnifiedVerification",
"summary": "Ghi nhận trả lời và cập nhật P2 Shadow",
"description": "Server xác thực analysis/session/source/question và revision; tối đa 3 câu khác nhau, không cộng lại đáp án lặp. Map fact về đúng từng Engine; dùng luật/trọng số versioned của Engine để tính min(1,max(P1,P1+sum_delta)). Không ghi đè P1; không gọi LLM. ABSTAINED không có điểm giữ P2=null/không thêm vào p2_shadow_by_engine; chỉ bổ sung hướng dẫn.",
"x-maturity": "COMMITTED_V09",
"requestBody": {
"required": true,
"content": {
"application/json": {
"schema": {
"type": "object",
"additionalProperties": false,
"properties": {
"analysis_id": {
"type": "string",
"minLength": 1
},
"idempotency_key": {
"type": "string",
"minLength": 1
},
"session_id": {
"type": "string"
},
"expected_revision": {
"type": "integer",
"minimum": 1
},
"observation": {
"$ref": "#/components/schemas/FactObservation"
}
},
"required": [
"analysis_id",
"idempotency_key",
"session_id",
"expected_revision",
"observation"
]
}
}
}
},
"responses": {
"200": {
"description": "Kết quả contract thiết kế v0.9; cần kiểm thử backend trước nghiệm thu.",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/VerificationSession"
}
}
}
},
"404": {
"description": "Không tồn tại hoặc hết TTL."
},
"409": {
"description": "Revision cũ hoặc yêu cầu trùng khác payload."
},
"422": {
"description": "Sai Scope, câu hỏi, câu trả lời hoặc nội dung."
},
"503": {
"description": "Dịch vụ chưa sẵn sàng."
}
}
}
},
"/api/v1/explanations": {
"post": {
"operationId": "buildGroundedExplanation",
"summary": "KN-First và giải thích liên kênh ORC-02",
"description": "Chỉ Scope nckh và bằng chứng hợp lệ. KN HIT dùng mẫu đã duyệt (0 LLM); MISS đặt chỗ ngân sách nguyên tử tối đa 1 lần thử/analysis_id, tính cả lỗi/timeout/hủy; không retry ngầm. Engine luôn include_explanation=false. Validate schema/whitelist/evidence_ids; lỗi dùng template fallback. Revision đổi sau khi dùng ngân sách thì fallback. Chỉ ghi candidate đã khử PII ở PENDING_REVIEW; duyệt/publish/rollback ngoại tuyến có người duyệt, không tự học. Các phản hồi Cache-Control:no-store; quyền đọc gắn phiên; không mở provider ngoài mạng mặc định.",
"x-maturity": "COMMITTED_V09",
"requestBody": {
"required": true,
"content": {
"application/json": {
"schema": {
"type": "object",
"additionalProperties": false,
"properties": {
"analysis_id": {
"type": "string",
"minLength": 1
},
"idempotency_key": {
"type": "string",
"minLength": 1
},
"expected_revision": {
"type": "integer",
"minimum": 1
}
},
"required": [
"analysis_id",
"idempotency_key",
"expected_revision"
]
}
}
}
},
"responses": {
"200": {
"description": "Kết quả contract thiết kế v0.9; cần kiểm thử backend trước nghiệm thu.",
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/GroundedExplanation"
}
}
}
},
"404": {
"description": "Không tồn tại hoặc hết TTL."
},
"409": {
"description": "Revision cũ hoặc yêu cầu trùng khác payload."
},
"422": {
"description": "Sai Scope, câu hỏi, câu trả lời hoặc nội dung."
},
"503": {
"description": "Dịch vụ chưa sẵn sàng."
}
}
}
}
},
"components": {
"headers": {
"NoStoreCacheControl": {
"description": "Không lưu phản hồi chứa hiện vật/kết quả rà soát vào bất kỳ bộ nhớ đệm nào.",
"schema": {
"type": "string",
"const": "no-store"
}
},
"AnalysisLocation": {
"description": "Đường dẫn polling snapshot theo mã lượt vừa tạo.",
"schema": {
"type": "string",
"pattern": "^/api/v1/analyze/[A-Za-z0-9_-]{1,80}$"
}
},
"PollRetryAfter": {
"description": "Chu kỳ gợi ý (giây) cho Workbench polling GET /api/v1/analyze/{analysis_id}.",
"schema": {
"type": "integer",
"minimum": 1,
"default": 1
}
}
},
"responses": {
"BadRequest400": {
"description": "Cú pháp yêu cầu hoặc JSON không hợp lệ.",
"headers": {
"Cache-Control": {
"$ref": "#/components/headers/NoStoreCacheControl"
}
},
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/Problem"
}
}
}
},
"NotFound404": {
"description": "Mã lượt phân tích không tồn tại, đã hết hạn TTL (≤ 10 phút trên PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô)) hoặc không tìm thấy trong phiên worker hiện tại.",
"headers": {
"Cache-Control": {
"$ref": "#/components/headers/NoStoreCacheControl"
}
},
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/Problem"
}
}
}
},
"PayloadTooLarge413": {
"description": "Dung lượng dữ liệu hoặc tệp đính kèm vượt giới hạn cho phép.",
"headers": {
"Cache-Control": {
"$ref": "#/components/headers/NoStoreCacheControl"
}
},
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/Problem"
}
}
}
},
"UnprocessableEntity422": {
"description": "Đầu vào vi phạm ranh giới Scope, thiếu trường bắt buộc hoặc định dạng tệp/URL không hợp lệ.",
"headers": {
"Cache-Control": {
"$ref": "#/components/headers/NoStoreCacheControl"
}
},
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/Problem"
}
}
}
},
"ServiceUnavailable503": {
"description": "Dịch vụ hoặc Bulkhead Worker Pool tạm thời quá tải/không sẵn sàng.",
"headers": {
"Cache-Control": {
"$ref": "#/components/headers/NoStoreCacheControl"
}
},
"content": {
"application/json": {
"schema": {
"$ref": "#/components/schemas/Problem"
}
}
}
}
},
"schemas": {
"ImageInput": {
"type": "object",
"additionalProperties": false,
"description": "Tệp ảnh PNG/JPEG mã hóa Base64, tối đa 5 MiB sau giải mã (tối đa 6,990,508 ký tự Base64).",
"properties": {
"mime_type": {
"enum": [
"image/png",
"image/jpeg"
]
},
"data_base64": {
"type": "string",
"minLength": 4,
"maxLength": 6990508,
"contentEncoding": "base64"
}
},
"required": [
"mime_type",
"data_base64"
]
},
"VideoInput": {
"type": "object",
"additionalProperties": false,
"description": "Tệp video MP4/MOV mã hóa Base64, tối đa 30 MiB sau giải mã (tối đa 41,943,040 ký tự Base64) và thời lượng tối đa 30 giây.",
"properties": {
"mime_type": {
"enum": [
"video/mp4",
"video/quicktime"
]
},
"data_base64": {
"type": "string",
"minLength": 4,
"maxLength": 41943040,
"contentEncoding": "base64"
}
},
"required": [
"mime_type",
"data_base64"
]
},
"MediaInput": {
"description": "Lược đồ hợp nhất phương tiện Base64 (tương thích ngược với v0.9; khuyến nghị dùng ImageInput/VideoInput cụ thể theo ngữ cảnh).",
"oneOf": [
{
"$ref": "#/components/schemas/ImageInput"
},
{
"$ref": "#/components/schemas/VideoInput"
}
]
},
"OcrRequest": {
"type": "object",
"additionalProperties": false,
"properties": {
"scope": {
"const": "nckh",
"description": "Tùy chọn xác nhận phạm vi; nếu truyền bắt buộc phải là nckh."
},
"image": {
"$ref": "#/components/schemas/ImageInput"
}
},
"required": [
"image"
]
},
"OcrResult": {
"type": "object",
"additionalProperties": false,
"properties": {
"status": {
"enum": [
"COMPLETED",
"UNAVAILABLE"
]
},
"text": {
"type": "string",
"maxLength": 12000
},
"urls": {
"type": "array",
"items": {
"type": "string",
"pattern": "^https?://",
"maxLength": 2048
}
},
"ocr_confidence": {
"description": "Độ tin cậy trích xuất trung bình của PaddleOCR (nếu có).",
"anyOf": [
{
"type": "number",
"minimum": 0,
"maximum": 1
},
{
"type": "null"
}
]
},
"message": {
"type": "string",
"minLength": 1,
"maxLength": 1000
}
},
"required": [
"status",
"text",
"urls",
"message"
],
"allOf": [
{
"if": {
"properties": {
"status": {
"const": "UNAVAILABLE"
}
}
},
"then": {
"properties": {
"text": {
"const": ""
},
"urls": {
"maxItems": 0
}
}
}
}
]
},
"AnalysisRequest": {
"type": "object",
"additionalProperties": false,
"properties": {
"scope": {
"enum": [
"nckh",
"eng01",
"eng02",
"eng03"
],
"description": "Chế độ phạm vi thực thi: nckh (đa kênh hợp nhất) hoặc eng01/eng02/eng03 (cô lập đúng 1 ENG01)."
},
"text": {
"type": "string",
"minLength": 1,
"maxLength": 12000,
"pattern": "\\S"
},
"url": {
"type": "string",
"pattern": "^https?://",
"maxLength": 2048
},
"static_html": {
"type": "string",
"maxLength": 250000,
"description": "Bản sao mã nguồn HTML tĩnh chỉ đọc (không tải tài nguyên ngoài). Nếu bỏ trống hoặc rỗng khi phishing_mode=B3, ENG-02 tự hạ cấp an toàn về B1 (status=DEGRADED)."
},
"phishing_mode": {
"enum": [
"B0",
"B1",
"B3"
]
},
"video": {
"$ref": "#/components/schemas/VideoInput"
},
"source_provenance": {
"type": "object",
"additionalProperties": false,
"minProperties": 1,
"properties": {
"text": {
"$ref": "#/components/schemas/SourceProvenance"
},
"url": {
"$ref": "#/components/schemas/SourceProvenance"
},
"static_html": {
"$ref": "#/components/schemas/SourceProvenance"
},
"video": {
"$ref": "#/components/schemas/SourceProvenance"
}
},
"description": "Metadata MFI tùy chọn. Không gửi vào DirectScamRequest/DirectPhishingRequest hoặc vector đặc trưng mô hình. Key chỉ được xuất hiện khi có trường hiện vật tương ứng; server kiểm tra ở tầng ứng dụng."
}
},
"required": [
"scope"
],
"allOf": [
{
"anyOf": [
{
"required": [
"text"
]
},
{
"required": [
"url"
]
},
{
"required": [
"video"
]
}
]
},
{
"if": {
"anyOf": [
{
"required": [
"static_html"
]
},
{
"required": [
"phishing_mode"
]
}
]
},
"then": {
"required": [
"url"
]
}
},
{
"if": {
"properties": {
"scope": {
"const": "eng01"
}
}
},
"then": {
"anyOf": [
{
"required": [
"text"
]
},
{
"required": [
"url"
]
}
],
"not": {
"anyOf": [
{
"required": [
"static_html"
]
},
{
"required": [
"phishing_mode"
]
},
{
"required": [
"video"
]
}
]
}
}
},
{
"if": {
"properties": {
"scope": {
"const": "eng02"
}
}
},
"then": {
"required": [
"url"
],
"not": {
"anyOf": [
{
"required": [
"text"
]
},
{
"required": [
"video"
]
}
]
}
}
},
{
"if": {
"properties": {
"scope": {
"const": "eng03"
}
}
},
"then": {
"required": [
"video"
],
"not": {
"anyOf": [
{
"required": [
"text"
]
},
{
"required": [
"url"
]
},
{
"required": [
"static_html"
]
},
{
"required": [
"phishing_mode"
]
}
]
}
}
},
{
"if": {
"required": [
"source_provenance"
]
},
"then": {
"properties": {
"scope": {
"const": "nckh"
}
}
}
}
]
},
"Source": {
"type": "object",
"additionalProperties": false,
"description": "Nguồn hiện vật thô dùng làm neo liên kết source_id cho XAI Tầng 1. HTML tĩnh bắt buộc đã được làm sạch (nh3) và hiển thị plain text escape chỉ đọc.",
"properties": {
"source_id": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"kind": {
"enum": [
"TEXT",
"URL",
"HTML",
"MEDIA",
"OCR_TEXT"
]
},
"label": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"content": {
"anyOf": [
{
"type": "string",
"maxLength": 250000
},
{
"type": "null"
}
]
},
"source_provenance": {
"$ref": "#/components/schemas/SourceProvenance"
}
},
"required": [
"source_id",
"kind",
"label",
"content"
]
},
"Evidence": {
"type": "object",
"additionalProperties": false,
"description": "XAI Tầng 1 — Bằng chứng quan sát trực tiếp trong dữ liệu đầu vào, gắn chặt với source_id và vị trí định vị loc.",
"properties": {
"evidence_id": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"source_id": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"label": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"detail": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"loc": {
"type": "object",
"additionalProperties": false,
"properties": {
"line": {
"type": "integer",
"minimum": 1
},
"start_char": {
"type": "integer",
"minimum": 0
},
"end_char": {
"type": "integer",
"minimum": 1
},
"start_sec": {
"type": "number",
"minimum": 0
},
"end_sec": {
"type": "number",
"exclusiveMinimum": 0
},
"stream": {
"enum": [
"VISUAL",
"AUDIO"
]
}
},
"dependentRequired": {
"start_char": [
"end_char"
],
"end_char": [
"start_char"
],
"start_sec": [
"end_sec"
],
"end_sec": [
"start_sec"
]
}
}
},
"required": [
"evidence_id",
"source_id",
"label",
"detail",
"loc"
]
},
"Attribution": {
"type": "object",
"additionalProperties": false,
"description": "XAI Tầng 2 — Đóng góp đặc trưng/vùng chú ý từ mô hình (TF-IDF weights, SHAP, Grad-CAM), liên kết hai chiều về Tầng 1 qua evidence_ids và luôn kèm giới hạn kỹ thuật (limitation).",
"properties": {
"attribution_id": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"evidence_ids": {
"type": "array",
"items": {
"type": "string",
"minLength": 1,
"maxLength": 1000
}
},
"method": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"label": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"value_label": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"limitation": {
"type": "string",
"minLength": 1,
"maxLength": 1000
}
},
"required": [
"attribution_id",
"evidence_ids",
"method",
"label",
"value_label",
"limitation"
]
},
"AnalysisChannel": {
"type": "object",
"additionalProperties": false,
"description": "Một kênh. Chỉ COMPLETED/DEGRADED có score và priority. Mọi trạng thái khác, kể cả ABSTAINED: score_type/score/priority/threshold/audio/forgery_category = null, evidence/attributions = [].",
"properties": {
"engine": {
"enum": [
"ENG-01",
"ENG-02",
"ENG-03"
]
},
"status": {
"enum": [
"NOT_SUBMITTED",
"QUEUED",
"RUNNING",
"COMPLETED",
"DEGRADED",
"ABSTAINED",
"UNAVAILABLE",
"ERROR",
"OUT_OF_SCOPE"
]
},
"mode": {
"anyOf": [
{
"enum": [
"B0",
"B1",
"B3",
"TEXT",
"URL_CONTEXT",
"AUDIO_VISUAL",
"VISUAL_ONLY",
"AUDIO_ONLY"
]
},
{
"type": "null"
}
]
},
"priority": {
"anyOf": [
{
"enum": [
"LOW",
"MEDIUM",
"HIGH"
]
},
{
"type": "null"
}
]
},
"score_type": {
"anyOf": [
{
"enum": [
"calibrated_probability",
"suspicion_score"
]
},
{
"type": "null"
}
]
},
"score": {
"anyOf": [
{
"type": "number",
"minimum": 0,
"maximum": 1
},
{
"type": "null"
}
]
},
"threshold": {
"anyOf": [
{
"type": "number",
"minimum": 0,
"maximum": 1
},
{
"type": "null"
}
]
},
"model_version": {
"anyOf": [
{
"type": "string",
"minLength": 1,
"maxLength": 1000
},
{
"type": "null"
}
]
},
"audio": {
"anyOf": [
{
"enum": [
"EVALUATED",
"NOT_EVALUATED"
]
},
{
"type": "null"
}
]
},
"forgery_category": {
"anyOf": [
{
"enum": [
"REAL_VIDEO_REAL_AUDIO",
"FAKE_VIDEO_REAL_AUDIO",
"REAL_VIDEO_FAKE_AUDIO",
"FAKE_VIDEO_FAKE_AUDIO"
]
},
{
"type": "null"
}
]
},
"latency_ms": {
"anyOf": [
{
"type": "integer",
"minimum": 0
},
{
"type": "null"
}
]
},
"reason": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"warnings": {
"type": "array",
"items": {
"type": "string",
"minLength": 1,
"maxLength": 1000
}
},
"evidence": {
"type": "array",
"items": {
"$ref": "#/components/schemas/Evidence"
}
},
"attributions": {
"type": "array",
"items": {
"$ref": "#/components/schemas/Attribution"
}
}
},
"required": [
"engine",
"status",
"mode",
"priority",
"score_type",
"score",
"threshold",
"model_version",
"audio",
"forgery_category",
"latency_ms",
"reason",
"warnings",
"evidence",
"attributions"
],
"allOf": [
{
"if": {
"properties": {
"status": {
"enum": [
"NOT_SUBMITTED",
"QUEUED",
"RUNNING",
"UNAVAILABLE",
"ERROR",
"OUT_OF_SCOPE",
"ABSTAINED"
]
}
}
},
"then": {
"properties": {
"priority": {
"type": "null"
},
"score": {
"type": "null"
},
"score_type": {
"type": "null"
},
"threshold": {
"type": "null"
},
"forgery_category": {
"type": "null"
},
"audio": {
"type": "null"
},
"evidence": {
"maxItems": 0
},
"attributions": {
"maxItems": 0
}
}
}
},
{
"if": {
"properties": {
"engine": {
"const": "ENG-01"
}
}
},
"then": {
"properties": {
"mode": {
"anyOf": [
{
"enum": [
"TEXT",
"URL_CONTEXT"
]
},
{
"type": "null"
}
]
},
"audio": {
"type": "null"
},
"forgery_category": {
"type": "null"
}
}
}
},
{
"if": {
"properties": {
"engine": {
"const": "ENG-02"
}
}
},
"then": {
"properties": {
"mode": {
"anyOf": [
{
"enum": [
"B0",
"B1",
"B3"
]
},
{
"type": "null"
}
]
},
"audio": {
"type": "null"
},
"forgery_category": {
"type": "null"
}
}
}
},
{
"if": {
"properties": {
"engine": {
"const": "ENG-03"
}
}
},
"then": {
"properties": {
"mode": {
"anyOf": [
{
"enum": [
"AUDIO_VISUAL",
"VISUAL_ONLY",
"AUDIO_ONLY"
]
},
{
"type": "null"
}
]
}
}
}
},
{
"if": {
"properties": {
"mode": {
"const": "VISUAL_ONLY"
}
}
},
"then": {
"properties": {
"engine": {
"const": "ENG-03"
},
"audio": {
"const": "NOT_EVALUATED"
},
"forgery_category": {
"type": "null"
}
}
}
},
{
"if": {
"properties": {
"mode": {
"const": "AUDIO_ONLY"
}
}
},
"then": {
"properties": {
"engine": {
"const": "ENG-03"
},
"audio": {
"const": "EVALUATED"
},
"forgery_category": {
"type": "null"
}
}
}
},
{
"if": {
"properties": {
"forgery_category": {
"type": "string"
}
}
},
"then": {
"properties": {
"engine": {
"const": "ENG-03"
},
"mode": {
"const": "AUDIO_VISUAL"
},
"audio": {
"const": "EVALUATED"
}
}
}
},
{
"if": {
"properties": {
"score_type": {
"const": "calibrated_probability"
}
}
},
"then": {
"properties": {
"engine": {
"const": "ENG-01"
}
}
}
},
{
"if": {
"properties": {
"score_type": {
"const": "calibrated_probability"
},
"status": {
"enum": [
"COMPLETED",
"DEGRADED",
"ABSTAINED"
]
}
}
},
"then": {
"properties": {
"score": {
"type": "number",
"minimum": 0,
"maximum": 1
}
}
}
},
{
"if": {
"properties": {
"score_type": {
"const": "suspicion_score"
}
}
},
"then": {
"properties": {
"engine": {
"enum": [
"ENG-02",
"ENG-03"
]
},
"status": {
"enum": [
"COMPLETED",
"DEGRADED"
]
},
"score": {
"type": "number",
"minimum": 0,
"maximum": 1
}
}
}
},
{
"if": {
"properties": {
"score_type": {
"type": "null"
}
}
},
"then": {
"properties": {
"score": {
"type": "null"
},
"threshold": {
"type": "null"
}
}
}
},
{
"if": {
"properties": {
"engine": {
"const": "ENG-01"
},
"status": {
"enum": [
"COMPLETED",
"DEGRADED"
]
}
}
},
"then": {
"properties": {
"mode": {
"enum": [
"TEXT",
"URL_CONTEXT"
]
},
"score_type": {
"const": "calibrated_probability"
},
"score": {
"type": "number",
"minimum": 0,
"maximum": 1
},
"priority": {
"enum": [
"LOW",
"MEDIUM",
"HIGH"
]
}
}
}
},
{
"if": {
"properties": {
"engine": {
"const": "ENG-02"
},
"status": {
"enum": [
"COMPLETED",
"DEGRADED"
]
}
}
},
"then": {
"properties": {
"mode": {
"enum": [
"B0",
"B1",
"B3"
]
},
"score_type": {
"const": "suspicion_score"
},
"score": {
"type": "number",
"minimum": 0,
"maximum": 1
},
"priority": {
"enum": [
"LOW",
"MEDIUM",
"HIGH"
]
}
}
}
},
{
"if": {
"properties": {
"engine": {
"const": "ENG-03"
},
"status": {
"enum": [
"COMPLETED",
"DEGRADED"
]
}
}
},
"then": {
"properties": {
"mode": {
"enum": [
"AUDIO_VISUAL",
"VISUAL_ONLY",
"AUDIO_ONLY"
]
},
"score_type": {
"const": "suspicion_score"
},
"score": {
"type": "number",
"minimum": 0,
"maximum": 1
},
"priority": {
"enum": [
"LOW",
"MEDIUM",
"HIGH"
]
}
}
}
},
{
"if": {
"properties": {
"mode": {
"const": "AUDIO_VISUAL"
}
}
},
"then": {
"properties": {
"audio": {
"const": "EVALUATED"
}
}
}
}
]
},
"AnalysisSnapshot": {
"type": "object",
"additionalProperties": false,
"description": "Snapshot nguyên khối. Có đúng ba engine duy nhất. Tham chiếu source/evidence/attribution phải tồn tại; triage lấy mức cao nhất, khử trùng theo source_id. Các quy tắc tham chiếu và TTL được kiểm tra ở tầng ứng dụng.",
"properties": {
"analysis_id": {
"type": "string",
"pattern": "^[A-Za-z0-9_-]{1,80}$"
},
"scope": {
"enum": [
"nckh",
"eng01",
"eng02",
"eng03"
]
},
"revision": {
"type": "integer",
"minimum": 0
},
"done": {
"type": "boolean"
},
"expires_at": {
"type": "string",
"format": "date-time",
"description": "Thời điểm hết hạn của snapshot trên PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô) (tối đa 10 phút từ lúc khởi tạo; sau mốc này GET trả 404)."
},
"channels": {
"type": "array",
"items": {
"$ref": "#/components/schemas/AnalysisChannel"
},
"minItems": 3,
"maxItems": 3,
"allOf": [
{
"contains": {
"properties": {
"engine": {
"const": "ENG-01"
}
},
"required": [
"engine"
]
}
},
{
"contains": {
"properties": {
"engine": {
"const": "ENG-02"
}
},
"required": [
"engine"
]
}
},
{
"contains": {
"properties": {
"engine": {
"const": "ENG-03"
}
},
"required": [
"engine"
]
}
}
]
},
"sources": {
"type": "array",
"items": {
"$ref": "#/components/schemas/Source"
}
},
"triage": {
"type": "object",
"additionalProperties": false,
"description": "Kết quả tổng hợp mức ưu tiên rà soát theo Non-Intrusive Triage Matrix (không cộng trung bình điểm).",
"properties": {
"priority": {
"enum": [
"PENDING",
"INSUFFICIENT_EVIDENCE",
"LOW",
"MEDIUM",
"HIGH"
]
},
"summary": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"evidence_ids": {
"type": "array",
"items": {
"type": "string",
"minLength": 1,
"maxLength": 1000
}
}
},
"required": [
"priority",
"summary",
"evidence_ids"
]
},
"verification_actions": {
"type": "array",
"description": "Danh sách khuyến nghị xác minh độc lập qua kênh chính thức (UBCKNN, ứng dụng ngân hàng, gọi số danh bạ).",
"items": {
"type": "string",
"minLength": 1,
"maxLength": 1000
}
}
},
"required": [
"analysis_id",
"scope",
"revision",
"done",
"expires_at",
"channels",
"sources",
"triage",
"verification_actions"
],
"allOf": [
{
"if": {
"properties": {
"done": {
"const": true
}
}
},
"then": {
"properties": {
"channels": {
"items": {
"properties": {
"status": {
"not": {
"enum": [
"QUEUED",
"RUNNING"
]
}
}
}
}
},
"triage": {
"properties": {
"priority": {
"not": {
"const": "PENDING"
}
}
}
}
}
}
}
]
},
"Problem": {
"type": "object",
"additionalProperties": false,
"properties": {
"code": {
"type": "string",
"minLength": 1,
"maxLength": 1000,
"examples": [
"INVALID_JSON",
"PAYLOAD_TOO_LARGE",
"SCOPE_VIOLATION",
"VALIDATION_ERROR",
"ANALYSIS_NOT_FOUND_OR_EXPIRED",
"SERVICE_BUSY"
]
},
"message": {
"type": "string",
"minLength": 1,
"maxLength": 1000
},
"detail": {
"anyOf": [
{
"type": "string",
"minLength": 1,
"maxLength": 1000
},
{
"type": "null"
}
]
}
},
"required": [
"code",
"message"
]
},
"DirectScamRequest": {
"type": "object",
"additionalProperties": false,
"properties": {
"scope": {
"enum": [
"eng01",
"nckh"
]
},
"text": {
"type": "string",
"minLength": 1,
"maxLength": 12000,
"pattern": "\\S"
},
"url": {
"type": "string",
"pattern": "^https?://",
"maxLength": 2048
}
},
"required": [
"scope"
],
"anyOf": [
{
"required": [
"text"
]
},
{
"required": [
"url"
]
}
]
},
"DirectPhishingRequest": {
"type": "object",
"additionalProperties": false,
"properties": {
"scope": {
"enum": [
"eng02",
"nckh"
]
},
"url": {
"type": "string",
"pattern": "^https?://",
"maxLength": 2048
},
"static_html": {
"type": "string",
"maxLength": 250000
},
"phishing_mode": {
"enum": [
"B0",
"B1",
"B3"
]
}
},
"required": [
"scope",
"url"
]
},
"DirectDeepfakeRequest": {
"type": "object",
"additionalProperties": false,
"properties": {
"scope": {
"enum": [
"eng03",
"nckh"
]
},
"video": {
"type": "string",
"format": "binary",
"description": "MP4/MOV tối đa 30 MiB và 30 giây."
}
},
"required": [
"scope",
"video"
]
},
"SourceProvenance": {
"type": "array",
"items": {
"enum": [
"raw_text",
"pasted_url",
"static_html",
"uploaded_video",
"ocr_extracted",
"user_edited_ocr"
]
},
"minItems": 1,
"uniqueItems": true,
"description": "Nguồn do adapter/client khai báo, không phải xác minh danh tính hay độ đúng. Source dùng hợp các origin cho cùng source_id."
},
"FactObservation": {
"type": "object",
"additionalProperties": false,
"x-maturity": "COMMITTED_V09",
"description": "Lời khai user_reported/UNVERIFIED trong Agent tập trung v0.9; không thay đổi P1. Contract thiết kế, backend chưa nghiệm thu.",
"properties": {
"observation_id": {
"type": "string",
"minLength": 1
},
"source_id": {
"type": "string",
"minLength": 1
},
"question_id": {
"type": "string",
"minLength": 1,
"description": "ID đã duyệt trong question_bank, được server đối chiếu với phiên."
},
"answer": {
"enum": [
"YES",
"NO",
"UNKNOWN",
"SKIPPED"
]
},
"provenance": {
"const": "user_reported"
},
"verification_status": {
"const": "UNVERIFIED"
},
"observed_at": {
"type": "string",
"format": "date-time"
}
},
"required": [
"observation_id",
"source_id",
"question_id",
"answer",
"provenance",
"verification_status",
"observed_at"
]
},
"ContextReview": {
"type": "object",
"additionalProperties": false,
"x-maturity": "COMMITTED_V09",
"properties": {
"analysis_id": {
"type": "string"
},
"policy_version": {
"const": "context-actions-0.9"
},
"observations": {
"type": "array",
"items": {
"$ref": "#/components/schemas/FactObservation"
},
"maxItems": 3
},
"ranked_action_ids": {
"type": "array",
"items": {
"enum": [
"VERIFY_SENDER",
"VERIFY_APP_SOURCE",
"GET_CONTEXT"
]
},
"uniqueItems": true
},
"core_scores_unchanged": {
"const": true
},
"ranked_context_alert_ids": {
"type": "array",
"items": {
"type": "string"
},
"uniqueItems": true,
"maxItems": 3,
"description": "ID câu hỏi có tín hiệu cần xác minh; không dùng làm điểm lõi."
}
},
"required": [
"analysis_id",
"policy_version",
"observations",
"ranked_action_ids",
"core_scores_unchanged",
"ranked_context_alert_ids"
]
},
"AdviceDraft": {
"type": "object",
"additionalProperties": false,
"x-maturity": "COMMITTED_V09",
"description": "LLM chỉ chọn/thứ tự template đã duyệt; không trả lời khuyên tự do, không tạo điểm, bằng chứng hay nguồn mới.",
"properties": {
"items": {
"type": "array",
"minItems": 1,
"maxItems": 3,
"items": {
"type": "object",
"additionalProperties": false,
"properties": {
"template_id": {
"enum": [
"VERIFY_OFFICIAL",
"VERIFY_SENDER",
"VERIFY_APP_SOURCE"
]
},
"evidence_ids": {
"type": "array",
"items": {
"type": "string"
},
"uniqueItems": true
}
},
"required": [
"template_id",
"evidence_ids"
]
}
}
},
"required": [
"items"
]
},
"CaseFeedback": {
"type": "object",
"additionalProperties": false,
"x-maturity": "PROPOSED_P2",
"description": "Phiếu tự nguyện xuất riêng; không chứa raw text, URL, HTML, ảnh/video hoặc định danh người dùng. Chỉ báo lỗi chưa phải nhãn ground truth.",
"properties": {
"schema_version": {
"const": "0.9.0"
},
"analysis_id": {
"type": "string"
},
"feedback_type": {
"enum": [
"SUSPECTED_FALSE_POSITIVE",
"SUSPECTED_FALSE_NEGATIVE",
"UNCLEAR_EXPLANATION"
]
},
"model_versions": {
"type": "array",
"items": {
"type": "string"
},
"uniqueItems": true
},
"reference_release_id": {
"type": [
"string",
"null"
]
},
"consent_to_export": {
"const": true
},
"review_status": {
"const": "QUARANTINED_UNREVIEWED"
}
},
"required": [
"schema_version",
"analysis_id",
"feedback_type",
"model_versions",
"reference_release_id",
"consent_to_export",
"review_status"
]
},
"VerificationQuestion": {
"type": "object",
"additionalProperties": false,
"properties": {
"question_id": {
"type": "string"
},
"question_vi": {
"type": "string"
},
"options": {
"type": "array",
"items": {
"enum": [
"YES",
"NO",
"UNKNOWN",
"SKIPPED"
]
}
},
"targets": {
"type": "array",
"minItems": 1,
"items": {
"type": "object",
"additionalProperties": false,
"properties": {
"engine_id": {
"enum": [
"ENG-01",
"ENG-02",
"ENG-03"
]
},
"ctx_rule_id": {
"type": "string",
"pattern": "^CTX_R0[1-7]$"
}
},
"required": [
"engine_id",
"ctx_rule_id"
]
}
}
},
"required": [
"question_id",
"question_vi",
"options",
"targets"
]
},
"VerificationSession": {
"type": "object",
"additionalProperties": false,
"x-maturity": "COMMITTED_V09",
"properties": {
"analysis_id": {
"type": "string"
},
"session_id": {
"type": "string"
},
"revision": {
"type": "integer",
"minimum": 1
},
"status": {
"enum": [
"ACTIVE",
"COMPLETED",
"EARLY_STOPPED"
]
},
"turn_count": {
"type": "integer",
"minimum": 0,
"maximum": 3
},
"questions": {
"type": "array",
"maxItems": 3,
"items": {
"$ref": "#/components/schemas/VerificationQuestion"
}
},
"observations": {
"type": "array",
"maxItems": 3,
"items": {
"$ref": "#/components/schemas/FactObservation"
}
},
"p2_shadow_by_engine": {
"type": "array",
"maxItems": 3,
"items": {
"type": "object",
"additionalProperties": false,
"properties": {
"engine_id": {
"enum": [
"ENG-01",
"ENG-02",
"ENG-03"
]
},
"p1_score_ref": {
"type": "number",
"minimum": 0,
"maximum": 1
},
"p2_shadow_score": {
"type": "number",
"minimum": 0,
"maximum": 1
},
"score_type": {
"const": "context_risk_heuristic"
}
},
"required": [
"engine_id",
"p1_score_ref",
"p2_shadow_score",
"score_type"
]
}
},
"core_scores_unchanged": {
"const": true
}
},
"required": [
"analysis_id",
"session_id",
"revision",
"status",
"turn_count",
"questions",
"observations",
"p2_shadow_by_engine",
"core_scores_unchanged"
]
},
"GroundedExplanation": {
"type": "object",
"additionalProperties": false,
"x-maturity": "COMMITTED_V09",
"properties": {
"analysis_id": {
"type": "string"
},
"revision": {
"type": "integer",
"minimum": 1
},
"generation_mode": {
"enum": [
"KN_CACHE_HIT",
"LLM_GROUNDED",
"DETERMINISTIC_FALLBACK"
]
},
"llm_attempts": {
"type": "integer",
"minimum": 0,
"maximum": 1
},
"advice": {
"$ref": "#/components/schemas/AdviceDraft"
},
"candidate_status": {
"enum": [
"NOT_CREATED",
"PENDING_REVIEW"
]
},
"core_scores_unchanged": {
"const": true
}
},
"required": [
"analysis_id",
"revision",
"generation_mode",
"llm_attempts",
"advice",
"candidate_status",
"core_scores_unchanged"
]
}
}
},
"x-release-status": "draft-for-G0-review",
"x-application-invariants": [
"URL được parse thực tế và chỉ chấp nhận HTTP(S), không tự truy cập hiện vật.",
"Đếm ký tự request theo Unicode code point; định vị văn bản theo UTF-16 [start_char,end_char). Chuẩn hóa CRLF/CR thành LF trước khi gán Source và định vị.",
"Base64 phải hợp lệ; kiểm tra số byte sau giải mã, MIME thực tế và thời lượng bằng parser. Schema không thay thế kiểm tra nội dung tệp.",
"Video <=30 MiB và <=30 giây; ảnh <=5 MiB. Giới hạn HTTP body 48 MiB đủ chứa video Base64 cùng phần văn bản/HTML tối đa. Vượt byte/body:413; sai MIME/base64/thời lượng/Scope:422.",
"Đúng một ENG-01, ENG-02, ENG-03. Ngoài Scope => OUT_OF_SCOPE. Không có dữ liệu trong Scope => NOT_SUBMITTED.",
"done tương đương không có QUEUED/RUNNING. priority tổng hợp là max HIGH>MEDIUM>LOW; không có kết quả và còn chạy => PENDING; đã xong => INSUFFICIENT_EVIDENCE.",
"source_id, evidence_id, attribution_id duy nhất trong một snapshot; tham chiếu hợp lệ; vị trí trong giới hạn Source. Các evidence trong triage có source_id không trùng.",
"expires_at cố định <=10 phút từ lúc nhận; dừng suy luận và hủy hiện vật khi hết hạn. Không kéo dài TTL khi GET. Không ghi hiện vật vào đĩa/log; bản triển khai phải kiểm chứng cấu hình thư viện tạm, swap và crash dump.",
"POST /analyze trả 202 cùng snapshot đầy đủ; có thể done=true nếu tất cả kênh đã kết thúc. Revision tăng khi nội dung snapshot thay đổi; GET không thay đổi revision.",
"OCR là bước riêng, chỉ nckh; chỉ nội dung đã rà soát và áp dụng mới được gửi sang /analyze. Không tự phân tích khi OCR UNAVAILABLE.",
"Hủy theo dõi chỉ dừng client; không phải API hủy job. Có giới hạn hàng đợi; 503 trước khi tiếp nhận nếu hết tài nguyên.",
"source_provenance chỉ dùng trong Scope nckh và chỉ cho field có trong request; metadata do client khai báo phải ghi rõ chưa xác minh. Không dùng provenance làm nhãn rủi ro hoặc đặc trưng lõi.",
"URL trùng từ chat/OCR/đầu vào tay dùng cùng source_id trong một analysis; hợp origin metadata. Canonicalization bảo thủ: lowercase scheme/host và bỏ port mặc định; giữ path case, query/thứ tự, fragment, scheme và subdomain. Không tự bỏ tracking params hoặc gộp http/https.",
"Adapter chỉ chuẩn hóa về text/url/static_html của contract lõi hiện có; không phát sinh rulebase phân loại mới. Metadata chỉ nằm ở tầng điều phối và Source.",
"ContextReview v0.9 dùng endpoint xác minh riêng, không nằm trong AnalysisRequest hay điểm lõi. Tối đa ba câu hỏi; UNKNOWN/SKIPPED không sinh khẳng định. YES chỉ ưu tiên việc cần xác minh; NO không hạ rủi ro gốc hoặc xác nhận an toàn.",
"KN-First v0.9: HIT dùng mẫu đã duyệt (0 call); MISS trên backend đã cấu hình: tối đa 1 lần thử cho một analysis_id, tính cả timeout/lỗi; không retry ngầm, polling hoặc đổi revision không mở ngân sách mới. Server phải đặt chỗ ngân sách nguyên tử và dùng idempotency.",
"LLM chỉ sắp xếp template whitelist đã duyệt và trỏ evidence_id có thật. Draft sai schema, ID lạ, lỗi/timeout, circuit open hoặc hết ngân sách -> fallback template tĩnh; không thay đổi channels/triage. Giới hạn không bảo đảm tuyệt đối loại bỏ hallucination.",
"Feedback là opt-in riêng; không tự lưu ngoài TTL hiện vật hoặc tự đưa vào huấn luyện/test. Danh sách tham chiếu chỉ nhận release đã được người có thẩm quyền duyệt, có manifest/checksum và rollback."
]
}
```

Danh mục lỗi

```text
{
"version": "0.9.0",
"status": "DESIGN_CATALOG_NOT_ERROR_TELEMETRY",
"entries": [
{
"code": "INVALID_REQUEST",
"http_status": 400,
"handling": "Từ chối body không đọc được; không tạo job."
},
{
"code": "SCOPE_VIOLATION",
"http_status": 422,
"handling": "Không lặng lẽ lọc trường ngoài Scope."
},
{
"code": "PAYLOAD_TOO_LARGE",
"http_status": 413,
"handling": "Từ chối trước suy luận."
},
{
"code": "ANALYSIS_NOT_FOUND_OR_EXPIRED",
"http_status": 404,
"handling": "Dừng polling, xóa snapshot client."
},
{
"code": "SERVICE_BUSY",
"http_status": 503,
"handling": "Từ chối trước tiếp nhận khi hết năng lực."
},
{
"code": "LLM_DISABLED",
"http_status": null,
"component": "optional-advice-P2",
"handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
},
{
"code": "LLM_TIMEOUT",
"http_status": null,
"component": "optional-advice-P2",
"handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
},
{
"code": "LLM_PROVIDER_FAILURE",
"http_status": null,
"component": "optional-advice-P2",
"handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
},
{
"code": "LLM_INVALID_DRAFT",
"http_status": null,
"component": "optional-advice-P2",
"handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
},
{
"code": "LLM_UNKNOWN_EVIDENCE",
"http_status": null,
"component": "optional-advice-P2",
"handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
},
{
"code": "LLM_BUDGET_EXHAUSTED",
"http_status": null,
"component": "optional-advice-P2",
"handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
},
{
"code": "LLM_CIRCUIT_OPEN",
"http_status": null,
"component": "optional-advice-P2",
"handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
},
{
"code": "LLM_CONTEXT_CHANGED",
"http_status": null,
"component": "optional-advice-P2",
"handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
}
]
}
```

Trạng thái triển khai — dữ liệu hồ sơ, chưa nghiệm thu mới

```text
{
"version": "0.9.0",
"as_of": "2026-12-05",
"meaning": "State là mức bằng chứng trong hồ sơ, không phải khẳng định tiến độ thực tế ngoài hồ sơ. proposed_owner không đồng nghĩa tác giả hoặc người đã hoàn thành.",
"labels": {
"IMPLEMENTED_CLIENT": "CLIENT CÓ MÃ",
"FIXTURE_ONLY": "CHỈ FIXTURE",
"CONTRACT_ONLY": "MỚI HỢP ĐỒNG",
"COMMITTED_V09": "CHỐT v0.9",
"PROPOSED_P2": "ĐỀ XUẤT P2",
"UNVERIFIED": "CHƯA CÓ MINH CHỨNG",
"EXTERNAL_ROLE": "VAI TRÒ NGOÀI"
},
"modules": [
{
"module_id": "actor_user",
"title": "Người dùng Phổ thông",
"state": "EXTERNAL_ROLE",
"label": "VAI TRÒ NGOÀI",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "actor_council",
"title": "Hội đồng & Chuyên viên",
"state": "EXTERNAL_ROLE",
"label": "VAI TRÒ NGOÀI",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "sys_mfi",
"title": "Hệ thống MFI-01 Sandbox",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "ext_lists",
"title": "Danh sách Cảnh báo Ngoài",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "ext_verify",
"title": "Kênh Xác minh Chính thức",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "ext_bench",
"title": "3 Bộ Dữ liệu Benchmark",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "ext_oos",
"title": "Ngoài Phạm vi (Out-of-Scope)",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "client",
"title": "Prototype UI · Trợ lý kiểm chứng",
"state": "IMPLEMENTED_CLIENT",
"label": "CLIENT CÓ MÃ",
"proposed_owner": "Phụ trách ENG03",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_06_Prototype_v0.9.html",
"scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
}
],
"as_of": "2026-12-08",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "api",
"title": "FastAPI Gateway & Router",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phụ trách ENG02",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "adp_ocr",
"title": "ADP-03 · Cầu nối PaddleOCR",
"state": "FIXTURE_ONLY",
"label": "CHỈ FIXTURE",
"proposed_owner": "Phụ trách ENG01; phối hợp Phụ trách ENG02",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_Acceptance_v0.9.json",
"scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "adp_text",
"title": "ADP-01 · Chuẩn hóa Văn bản",
"state": "FIXTURE_ONLY",
"label": "CHỈ FIXTURE",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_Acceptance_v0.9.json",
"scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "adp_web",
"title": "ADP-02 · Zero-Trust Sandbox DOM",
"state": "FIXTURE_ONLY",
"label": "CHỈ FIXTURE",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_Acceptance_v0.9.json",
"scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "adp_av",
"title": "ADP-05 · Tách rãnh Hình–Tiếng",
"state": "FIXTURE_ONLY",
"label": "CHỈ FIXTURE",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_Acceptance_v0.9.json",
"scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "eng_hieu",
"title": "ENG-01 · Investment Scam",
"state": "UNVERIFIED",
"label": "CHƯA CÓ MINH CHỨNG",
"proposed_owner": "Phụ trách ENG01",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "eng_thao",
"title": "ENG-02 · Phishing Web Tĩnh",
"state": "UNVERIFIED",
"label": "CHƯA CÓ MINH CHỨNG",
"proposed_owner": "Phụ trách ENG02",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "eng_hung",
"title": "ENG-03 · Deepfake Hình–Tiếng",
"state": "UNVERIFIED",
"label": "CHƯA CÓ MINH CHỨNG",
"proposed_owner": "Phụ trách ENG03",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "deg_hieu",
"title": "Kiểm soát Bất định (Abstention)",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "deg_thao",
"title": "Hạ cấp An toàn (B3 → B1)",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "deg_hung",
"title": "Đơn mô thức & Cảnh báo Nén",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "orch",
"title": "ORC-01 · Scatter-Gather & Triage Matrix",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phụ trách ENG02",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "xai",
"title": "ORC-02 · Chuẩn hóa XAI 2 Tầng",
"state": "IMPLEMENTED_CLIENT",
"label": "CLIENT CÓ MÃ",
"proposed_owner": "Phụ trách ENG03",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_06_Prototype_v0.9.html",
"scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "out",
"title": "ORC-03 · Đầu ra & vòng đời",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "verdict_ui",
"title": "Progressive UI & JSON Response",
"state": "IMPLEMENTED_CLIENT",
"label": "CLIENT CÓ MÃ",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_06_Prototype_v0.9.html",
"scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "pat_scope",
"title": "Pattern 01 · Scope-Driven Strategy",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "pat_bulkhead",
"title": "Pattern 02 · Bulkhead & giới hạn hàng đợi (circuit breaker là phương án nâng cao)",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "pat_sandbox",
"title": "Pattern 03 · Parser tĩnh không egress",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "pat_scatter",
"title": "Pattern 04 · Scatter-Gather Router",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "pat_triage",
"title": "Pattern 05 · Non-Intrusive Triage Matrix",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "pat_prog",
"title": "Pattern 06 · Hybrid Sync/Async & Progressive UI",
"state": "CONTRACT_ONLY",
"label": "MỚI HỢP ĐỒNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_03_OpenAPI_v0.9.json",
"scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "mlops_data",
"title": "3 Bộ Dữ liệu Benchmark Chuẩn",
"state": "UNVERIFIED",
"label": "CHƯA CÓ MINH CHỨNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "mlops_split",
"title": "Phân tách Chống Rò rỉ Dữ liệu",
"state": "UNVERIFIED",
"label": "CHƯA CÓ MINH CHỨNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "mlops_train",
"title": "Huấn luyện & Hiệu chỉnh (Validation)",
"state": "UNVERIFIED",
"label": "CHƯA CÓ MINH CHỨNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "mlops_eval",
"title": "Đánh giá Test & Frozen Model Registry",
"state": "UNVERIFIED",
"label": "CHƯA CÓ MINH CHỨNG",
"proposed_owner": "Phân công G0 cần xác nhận",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [],
"as_of": "2026-12-05",
"next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
},
{
"module_id": "adaptive",
"title": "Kiểm chứng thích ứng",
"state": "COMMITTED_V09",
"label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
"proposed_owner": "ENG01; ENG03 (đề xuất)",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_06_Prototype_v0.9.html",
"scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
},
{
"module_id": "advice",
"title": "Ngân sách LLM và fallback",
"state": "COMMITTED_V09",
"label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
"proposed_owner": "ENG02; ENG03 (đề xuất)",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_06_Prototype_v0.9.html",
"scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
},
{
"module_id": "feedback",
"title": "Feedback opt-in",
"state": "PROPOSED_P2",
"label": "ĐỀ XUẤT P2",
"proposed_owner": "ENG01; người rà soát duyệt (đề xuất)",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_06_Prototype_v0.9.html",
"scope": "Chỉ diễn tập chính sách cục bộ, không có dịch vụ P2 thật."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Phê duyệt P2, triển khai server, kiểm thử, quyền dữ liệu và bản ghi bàn giao."
},
{
"module_id": "feedback_quarantine",
"title": "Kho cách ly phản hồi",
"state": "COMMITTED_V09",
"label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
"proposed_owner": "ENG01; người rà soát (đề xuất)",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_06_Prototype_v0.9.html",
"scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
},
{
"module_id": "release_review",
"title": "Duyệt candidate / chống nhiễm bẩn",
"state": "COMMITTED_V09",
"label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
"proposed_owner": "Người rà soát độc lập (đề xuất)",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_06_Prototype_v0.9.html",
"scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
},
{
"module_id": "release_control",
"title": "Phát hành tham chiếu / rollback",
"state": "COMMITTED_V09",
"label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
"proposed_owner": "ENG02; người rà soát duyệt (đề xuất)",
"verified_contributors": [],
"contribution_evidence": [],
"evidence": [
{
"artifact": "MFI_06_Prototype_v0.9.html",
"scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
}
],
"as_of": "2026-12-05",
"next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
}
]
}
```

Mẫu release KN v0.9 — chưa phát hành

```text
{
"schema_version": "0.9.0",
"state": "DRAFT_NOT_RELEASED",
"release_id": null,
"parent_release_id": null,
"source_snapshot": {
"publisher": null,
"official_source_locator": null,
"retrieved_at": null,
"rights_record": null
},
"payload": {
"schema_version": null,
"sha256": null,
"record_count": null,
"added_count": null,
"removed_count": null,
"changed_count": null
},
"prepared_by": null,
"approved_by": null,
"approved_at": null,
"validation_evidence": [],
"leakage_poisoning_audit": [],
"rollback_target_release_id": null,
"activation_evidence": [],
"instructions": "Mẫu thiết kế KN v0.9, không phải release đã duyệt. Chỉ activate khi đủ nguồn/quyền dữ liệu/checksum/schema/diff/audit; người duyệt khác người chuẩn bị; rollback chỉ về bản đã biết tốt. Không ghi payload hiện vật hoặc lời khai người dùng vào manifest."
}
```

### Phạm vi kiểm tra bộ tài liệu

Kiểm tra bố cục Word, liên kết và dữ liệu nhúng; chưa xác nhận backend, mô hình, hiệu năng hoặc H1. AT trên hệ thống thật vẫn NOT RUN; Gate chưa có biên bản vẫn NOT_ASSESSED. Prototype trình diễn UI cục bộ, không kết nối API; contract backend là đặc tả riêng.

## Các khối kiến trúc từ dữ liệu nhúng

### actor_user — Người dùng Phổ thông

**title:** Người dùng Phổ thông

**sub:** Đối tượng cần rà soát nghi vấn

**status:** actor

**role:** Người nhận được tin nhắn chào mời đầu tư, đường link lạ, bản sao trang web hoặc video nghi mạo danh và cần công cụ rà soát giải thích được lý do rủi ro.

**inputs**

- Thông tin nghi vấn nhận được trong thực tế (tin nhắn, URL, HTML tĩnh, ảnh chụp màn hình/poster, video ngắn)

**steps**

- Chủ động dán văn bản, nhập đường dẫn hoặc tải tệp hiện vật lên giao diện Forensic Workbench
- Xem mức ưu tiên rà soát, lý do trực quan ở XAI Tầng 1 và danh sách việc cần làm cụ thể
- Tự thực hiện xác minh độc lập qua kênh chính thức theo checklist khuyến nghị

**outputs**

- Hiện vật đầu vào phiên rà soát (User-provided artifacts)

**guards**

- Hệ thống không tự động thu thập tin nhắn từ ứng dụng cá nhân của người dùng
- Không lưu trữ dữ liệu nhạy cảm của người dùng sau khi kết thúc phiên

**links**

- sys_mfi
- client
- ext_verify

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "actor_user",
  "title": "Người dùng Phổ thông",
  "state": "EXTERNAL_ROLE",
  "label": "VAI TRÒ NGOÀI",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** VAI TRÒ NGOÀI

### actor_council — Hội đồng & Chuyên viên

**title:** Hội đồng & Chuyên viên

**sub:** Đánh giá ENG01 1/2/3 & MFI

**status:** actor

**role:** Người rà soát dự án cần thẩm định ranh giới từng kế hoạch dự án, thông số kỹ thuật và cơ chế xử lý biên.

**inputs**

- Chế độ phạm vi (Scope Mode: MFI / ENG01 1 / ENG01 2 / ENG01 3) và góc nhìn Hội đồng (Council View)

**steps**

- Chuyển đổi Scope trên thanh công cụ để khóa/mở đúng phạm vi tính năng của từng ENG01
- Kiểm tra bảng hồ sơ đánh giá mô hình (Brier Score; ngưỡng τ, baseline B0, độ trễ Sync/Async) và JSON API Contract
- Kiểm thử các kịch bản biên (CASE-01 đến CASE-12) để xác minh cơ chế hạ cấp an toàn

**outputs**

- Quyết định nghiệm thu Gate 0–G5 và đánh giá tính trung thực khoa học của từng ENG01

**guards**

- Chế độ ENG01 1/2/3 bắt buộc ẩn hoàn toàn các adapter mở rộng của đề tài MFI

**links**

- sys_mfi
- client
- eng_hieu
- eng_thao
- eng_hung

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "actor_council",
  "title": "Hội đồng & Chuyên viên",
  "state": "EXTERNAL_ROLE",
  "label": "VAI TRÒ NGOÀI",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** VAI TRÒ NGOÀI

### sys_mfi — Hệ thống MFI-01 Sandbox

**title:** Hệ thống MFI-01 Sandbox

**sub:** Nguyên mẫu cục bộ · phiên có TTL

**status:** project

**role:** Nguyên mẫu rà soát ba miền lõi theo phạm vi phiên bản. Tầm nhìn sản phẩm và năng lực mục tiêu được phân biệt với triển khai hiện có.

**inputs**

- Dữ liệu đa phương thức do người dùng nạp qua Workbench (Text, URL, HTML tĩnh, Ảnh OCR, Video ngắn)

**steps**

- Kiểm tra đầu vào theo Scope; từ chối trường ngoài phạm vi thay vì lặng lẽ lọc bỏ.
- Adapter chuẩn hóa dữ liệu; OCR phải cho người dùng rà soát, sửa và xác nhận trước phân tích.
- Điều phối các lõi theo contract và nhánh thực sự được bàn giao.
- Giữ kết quả từng kênh, tổng hợp ưu tiên và đối chiếu vị trí bằng chứng; chưa suy ra quan hệ ngữ nghĩa.

**outputs**

- AnalysisSnapshot JSON & Hồ sơ đối chiếu bằng chứng trực quan trên Forensic Workbench

**guards**

- Hiện vật/snapshot trong RAM tối đa 10 phút; polling không gia hạn, hết hạn thu hồi và dừng xử lý. Không lưu bền vững mặc định.
- Giữ phạm vi từng kế hoạch dự án. Khả năng mục tiêu không tự thành nhiệm vụ dự án hoặc dịch vụ đã nghiệm thu.

**links**

- actor_user
- actor_council
- ext_lists
- ext_bench
- ext_verify
- ext_oos

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "sys_mfi",
  "title": "Hệ thống MFI-01 Sandbox",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** MỚI HỢP ĐỒNG

### ext_lists — Danh sách Cảnh báo Ngoài

**title:** Danh sách Cảnh báo Ngoài

**sub:** SEC Alert List · IAPD Registry

**status:** safe

**role:** Nguồn dữ liệu đối chiếu pháp nhân và cảnh báo đầu tư công khai phục vụ kiểm chứng bổ sung cho phân hệ ENG-01.

**inputs**

- Tên tổ chức, thực thể chào mời đầu tư hoặc đường dẫn trích xuất từ văn bản

**steps**

- Tra cứu đối chiếu ở chế độ chỉ đọc (read-only snapshot) với danh sách cảnh báo SEC và cơ sở dữ liệu IAPD
- Trả trạng thái đối chiếu (UNREGISTERED_ENTITY / MATCHED_ALERT / NOT_FOUND) vào ScamResult

**outputs**

- Bằng chứng đối chiếu tham chiếu (reference_check) hỗ trợ lập luận XAI Tầng 1

**guards**

- Không kết tội tuyệt đối chỉ dựa vào việc chưa tìm thấy tên trên danh sách quốc tế

**links**

- sys_mfi
- eng_hieu

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "ext_lists",
  "title": "Danh sách Cảnh báo Ngoài",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** MỚI HỢP ĐỒNG

### ext_verify — Kênh Xác minh Chính thức

**title:** Kênh Xác minh Chính thức

**sub:** UBCKNN · Tổng đài Ngân hàng · Người thân

**status:** safe

**role:** Các kênh xác thực độc lập ngoài hệ thống mà người dùng được hướng dẫn chủ động liên hệ trước khi thực hiện giao dịch tài chính.

**inputs**

- Danh sách khuyến nghị kiểm chứng (verification_checklist) sinh ra từ phiên rà soát

**steps**

- Người dùng đối chiếu giấy phép công ty chứng khoán/quỹ đầu tư trên cổng thông tin UBCKNN
- Người dùng truy cập ứng dụng chính thức của ngân hàng thay vì bấm vào đường link lạ
- Người dùng gọi điện thoại qua số đã lưu trong danh bạ để xác minh khi nghi ngờ cuộc gọi video deepfake

**outputs**

- Quyết định an toàn cuối cùng do chính con người thực hiện (Human-in-the-Loop)

**guards**

- MFI-01 đóng vai trò hỗ trợ rà soát thông tin, không thay thế quyết định hay kết luận pháp lý

**links**

- actor_user
- sys_mfi
- out

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "ext_verify",
  "title": "Kênh Xác minh Chính thức",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** MỚI HỢP ĐỒNG

### ext_bench — 3 Bộ Dữ liệu Benchmark

**title:** 3 Bộ Dữ liệu Benchmark

**sub:** Mendeley V2 · PhreshPhish · FakeAVCeleb

**status:** project

**role:** Nguồn dữ liệu chuyên môn tiêu chuẩn được sử dụng độc lập ở luồng ngoại tuyến (Offline) để huấn luyện và đánh giá 03 mô hình ENG01.

**inputs**

- Mendeley V2 (ENG01 1), PhreshPhish & PhiUSIIL (ENG01 2), FakeAVCeleb (ENG01 3)

**steps**

- Làm sạch và phân tách chống rò rỉ dữ liệu theo thực thể/tên miền/chủ thể
- Huấn luyện, hiệu chỉnh xác suất và đóng gói thành các tệp trọng số tĩnh nạp vào hệ thống

**outputs**

- Frozen Model Artifacts cho ENG-01, ENG-02 và ENG-03

**guards**

- Tách biệt 100% khỏi dữ liệu người dùng nhập trong các phiên sử dụng web

**links**

- sys_mfi
- mlops_data

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "ext_bench",
  "title": "3 Bộ Dữ liệu Benchmark",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** MỚI HỢP ĐỒNG

### ext_oos — Ngoài Phạm vi (Out-of-Scope)

**title:** Ngoài Phạm vi (Out-of-Scope)

**sub:** Chặn quét MXH · Chặn fetch URL sống

**status:** safe

**role:** Ranh giới bảo mật và pháp lý nghiêm ngặt của hệ thống: những hành vi tuyệt đối không thực hiện để tránh rủi ro mã độc và xâm phạm quyền riêng tư.

**inputs**

- Các yêu cầu vượt ngoài phạm vi sandbox chuyên môn

**steps**

- Chặn mọi kết nối mạng tự động truy cập URL sống ra Internet hoặc tải tài nguyên ngoài trong HTML
- Không thu thập dữ liệu tự động từ mạng xã hội (Zalo, Telegram, Facebook) và không thực thi JavaScript

**outputs**

- Đảm bảo có kiểm thử an toàn khi rà soát mã nguồn phishing độc hại (AT08–AT10)

**guards**

- Không lưu trữ thông tin cá nhân nhạy cảm; không huấn luyện lại mô hình từ phiên demo

**links**

- sys_mfi
- adp_web

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "ext_oos",
  "title": "Ngoài Phạm vi (Out-of-Scope)",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** MỚI HỢP ĐỒNG

### client — Prototype UI · Trợ lý kiểm chứng

**title:** Prototype UI · Trợ lý kiểm chứng

**sub:** Hội thoại · bằng chứng · phiên cục bộ

**status:** project

**role:** Prototype giao diện dựa trên bản mfi_02_ui_ux_prototype.html do người dùng chỉ định. Trình diễn hành trình và các trạng thái, không gọi backend/API hoặc mô hình thật.

**inputs**

- Nội dung/tệp người dùng chủ động thêm và dữ liệu mẫu; không tự đọc clipboard hoặc mở URL nghi vấn.

**steps**

- Giữ giao diện hội thoại, composer, sidebar và inspector của bản gốc.
- Rà soát bằng chứng/bản trích, tạo lượt phân tích và cập nhật các tác vụ giả lập.
- Trình diễn câu hỏi kiểm chứng, hoàn tất phiên và lưu cục bộ theo lựa chọn; không ghi đè kết quả mô hình mẫu.
- Các vai trò Research/Knowledge/Operations và cloud là luồng UI mục tiêu, không phải backend đã triển khai.

**outputs**

- Giao diện kiểm chứng và hồ sơ mô phỏng theo lựa chọn trên thiết bị.

**guards**

- Prototype này không phải client kết nối API. Endpoint, Scope, TTL và 18 CASE trong Architecture là đặc tả/fixture tích hợp riêng.
- Các giới hạn chọn tệp ở UI có thể rộng hơn contract phiên bản; không suy thành cam kết hỗ trợ phương thức hoặc phạm vi dự án.

**links**

- api
- verdict_ui
- xai

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "client",
  "title": "Prototype UI · Trợ lý kiểm chứng",
  "state": "IMPLEMENTED_CLIENT",
  "label": "CLIENT CÓ MÃ",
  "proposed_owner": "Phụ trách ENG03",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_06_Prototype_v0.9.html",
      "scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
    }
  ],
  "as_of": "2026-12-08",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** CLIENT CÓ MÃ

### api — FastAPI Gateway & Router

**title:** FastAPI Gateway & Router

**sub:** /scam · /phishing · /deepfake · /analyze

**status:** project

**role:** Cổng tiếp nhận API thống nhất, kiểm soát phân quyền theo Scope và điều phối thực thi bất đồng bộ giữa các phân hệ.

**inputs**

- HTTP POST tới /api/v1/scam/analyze, /api/v1/phishing/analyze, /api/v1/deepfake/analyze hoặc /api/v1/analyze

**steps**

- Xác thực lược đồ (Pydantic validation) và kiểm tra quyền truy cập của scope hiện tại
- Từ chối HTTP 422 khi có trường ngoài Scope; không lặng lẽ loại bỏ trường
- Định tuyến dữ liệu tới tầng Adapter tiền xử lý và kích hoạt đồng bộ/bất đồng bộ các Engine
- Đóng gói theo OpenAPI nhúng trong Architecture, mục Contract/API; không thêm endpoint cho năng lực mục tiêu.

**outputs**

- AnalysisChannel cho endpoint ENG01; AnalysisSnapshot cho POST/GET hợp nhất

**guards**

- Hiện vật/snapshot trong RAM có TTL tối đa 10 phút từ tiếp nhận; polling không gia hạn, hết hạn dừng xử lý và thu hồi
- Cô lập lỗi từng phân hệ: một engine gặp sự cố không làm sập phiên rà soát

**links**

- client
- adp_ocr
- adp_text
- adp_web
- adp_av
- pat_scope

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "api",
  "title": "FastAPI Gateway & Router",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phụ trách ENG02",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** MỚI HỢP ĐỒNG

### adp_ocr — ADP-03 · Cầu nối PaddleOCR

**title:** ADP-03 · Cầu nối PaddleOCR

**sub:** MFI Only · Screenshot / Poster → Text & URL

**status:** project

**role:** Trích chữ/URL để người dùng xác nhận trước khi gửi vào miền phân tích phù hợp; không kiểm định tính xác thực của ảnh.

**inputs**

- Tệp ảnh chụp màn hình trang web hoặc poster quảng cáo đầu tư (PNG/JPG)

**steps**

- Trích văn bản/URL; độ tin cậy OCR chỉ nói về nhận dạng, không phải độ an toàn nội dung.
- Hiển thị bản trích và cho phép sửa, bỏ qua hoặc xác nhận; giữ provenance khi người dùng sửa.
- Chỉ sau xác nhận mới gửi text/URL phù hợp vào ENG-01/ENG-02. Không đọc được thì dừng, không suy diễn.

**outputs**

- text/url theo contract lõi; source_provenance ở envelope MFI và Source, không làm đặc trưng mô hình.

**guards**

- Không đồng nhất OCR với hiểu hình ảnh hoặc phân tích tài liệu toàn diện.
- Ảnh là nguồn gốc của bản trích, không phải một xác nhận độc lập bổ sung.
- Chưa có adapter backend thật trong hồ sơ; trạng thái vẫn CHỈ FIXTURE.

**links**

- api
- adp_text
- adp_web

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "adp_ocr",
  "title": "ADP-03 · Cầu nối PaddleOCR",
  "state": "FIXTURE_ONLY",
  "label": "CHỈ FIXTURE",
  "proposed_owner": "Phụ trách ENG01; phối hợp Phụ trách ENG02",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_03_Core_Features_v0.9.docx",
      "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** CHỈ FIXTURE

### adp_text — ADP-01 · Chuẩn hóa Văn bản

**title:** ADP-01 · Chuẩn hóa Văn bản

**sub:** Tách cụm cam kết · Hành vi MFI

**status:** project

**role:** Tiền xử lý văn bản chào mời và trích xuất các mẫu ngôn ngữ cam kết lợi nhuận, bảo toàn vốn cho phân hệ ENG-01.

**inputs**

- Văn bản gốc người dùng nhập hoặc chuỗi văn bản từ PaddleOCR; cờ hành vi tùy chọn (khi ở Scope MFI)

**steps**

- Chuẩn hóa Unicode tiếng Việt/Anh nhưng bảo toàn chỉ số ký tự gốc để tô sáng XAI Tầng 1
- Nhận diện các cụm cam kết phi thực tế (lãi suất cố định cao, bảo toàn vốn 100%, chuyển tiền cá nhân)
- Hợp nhất ngữ cảnh văn bản với các chỉ báo hành vi tùy chọn (ADP-04) nếu đang ở chế độ MFI

**outputs**

- Văn bản chuẩn hóa, vị trí tô sáng (start_char, end_char) và đặc trưng đầu vào ENG-01

**guards**

- Không tự ý suy diễn cam kết tài chính khi văn bản chỉ chứa từ khóa đầu tư trung tính

**links**

- api
- adp_ocr
- eng_hieu

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "adp_text",
  "title": "ADP-01 · Chuẩn hóa Văn bản",
  "state": "FIXTURE_ONLY",
  "label": "CHỈ FIXTURE",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_03_Core_Features_v0.9.docx",
      "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** CHỈ FIXTURE

### adp_web — ADP-02 · Zero-Trust Sandbox DOM

**title:** ADP-02 · Zero-Trust Sandbox DOM

**sub:** URL và HTML tĩnh; không tải tài nguyên

**status:** safe

**role:** Phân tích URL/DOM tĩnh ngoại tuyến; giữ Source chuẩn hóa LF để định vị.

**inputs**

- Chuỗi URL (từ người dùng nhập hoặc PaddleOCR) và bản sao mã nguồn HTML tĩnh (tùy chọn)

**steps**

- Kiểm tra URL, kích thước, Scope và định dạng; quá dung lượng HTTP trả 413.
- B0/B1 không dùng DOM để suy luận. B3 dùng parser HTML ngoại tuyến.
- Thiếu/lỗi HTML sau tiếp nhận: B3 → B1/DEGRADED khi URL hợp lệ.
- Trình xem tạo nút chữ bằng textContent từ Source, không dựng DOM hiện vật; không sanitizer rồi giữ locator cũ.

**outputs**

- AnalysisChannel của ENG-02; Source HTML/URL và Evidence định vị trên cùng Source.

**guards**

- Chặn egress của parser; không mở URL hiện vật.
- Kiểm thử script/img/iframe hiện vật không phát sinh request hoặc thực thi.

**links**

- api
- adp_ocr
- eng_thao
- eng_hieu
- pat_sandbox

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "adp_web",
  "title": "ADP-02 · Zero-Trust Sandbox DOM",
  "state": "FIXTURE_ONLY",
  "label": "CHỈ FIXTURE",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_03_Core_Features_v0.9.docx",
      "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** CHỈ FIXTURE

### adp_av — ADP-05 · Tách rãnh Hình–Tiếng

**title:** ADP-05 · Tách rãnh Hình–Tiếng

**sub:** ROI khuôn mặt · Phổ 16kHz · Đo nén

**status:** project

**role:** Tiền xử lý tệp video ngắn (hoặc ảnh tĩnh/audio rời ở chế độ MFI) và kiểm tra suy giảm chất lượng nén trước khi suy luận.

**inputs**

- Tệp video ngắn có khuôn mặt đang nói (ENG01 3), hoặc ảnh tĩnh / ghi âm rời (MFI)

**steps**

- Kiểm tra tính toàn vẹn container/header tệp; phát hiện vùng khuôn mặt và khẩu hình (ROI) theo khung hình
- Tách rãnh âm thanh chuẩn hóa 16kHz; kiểm tra sự tồn tại của luồng audio (has_audio_stream)
- Đo độ phân giải và bitrate để gắn cờ cảnh báo nếu video bị nén giảm chất lượng mạnh (compression_degraded)

**outputs**

- Chuỗi khung hình ROI khuôn mặt, phổ âm thanh 16kHz và báo cáo quality_diagnostics

**guards**

- Tệp hỏng hoặc không tìm thấy khuôn mặt: dừng an toàn và trả trạng thái 'Không thể phân tích tệp phương tiện'

**links**

- api
- eng_hung
- pat_bulkhead

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "adp_av",
  "title": "ADP-05 · Tách rãnh Hình–Tiếng",
  "state": "FIXTURE_ONLY",
  "label": "CHỈ FIXTURE",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_03_Core_Features_v0.9.docx",
      "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** CHỈ FIXTURE

### eng_hieu — ENG-01 · Investment Scam

**title:** ENG-01 · Investment Scam

**sub:** ENG01 1 · ENG01 · Brier & Abstention

**badge:** CHƯA CÓ MINH CHỨNG

**status:** project

**role:** Rà soát dấu hiệu chào mời đầu tư trong miền lõi được duyệt. Đầu tư rủi ro cao chưa đồng nghĩa có căn cứ kết luận lừa đảo.

**inputs**

- Văn bản chuẩn hóa, đặc trưng URL đi kèm, kết quả đối chiếu danh sách cảnh báo SEC / IAPD

**steps**

- Phương án kế thừa: đặc trưng văn bản, cụm cam kết và mô hình đã hiệu chỉnh; cấu hình phải đối chiếu kế hoạch dự án.
- Trả kết quả đúng score_type, bằng chứng định vị và trạng thái thiếu căn cứ theo quy tắc đã duyệt.
- NOT_FOUND trong danh sách không xác minh an toàn, cấp phép hoặc người gửi là đại diện hợp lệ.
- Ngữ nghĩa/ngữ cảnh, trích tuyên bố và quan hệ nguồn là hướng nâng chiều sâu; phải có baseline/đối chứng, chưa mặc định đã thực hiện.

**outputs**

- ENG-01 · AnalysisChannel: status, score_type, score, priority, evidence[], attributions[]

**guards**

- Kế hoạch dự án, phương pháp hiệu chỉnh, dữ liệu và chia tập cần duyệt tại G0/G1.
- ABSTAINED: score_type/score/priority/threshold=null; evidence/attributions=[].

**links**

- adp_text
- adp_web
- deg_hieu
- orch
- mlops_eval

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "eng_hieu",
  "title": "ENG-01 · Investment Scam",
  "state": "UNVERIFIED",
  "label": "CHƯA CÓ MINH CHỨNG",
  "proposed_owner": "Phụ trách ENG01",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

### eng_thao — ENG-02 · Phishing Web Tĩnh

**title:** ENG-02 · Phishing Web Tĩnh

**sub:** ENG01 2 · ENG02 · B0/B1/B3 · SHAP

**badge:** CHƯA CÓ MINH CHỨNG

**status:** project

**role:** Phân hệ phát hiện website phishing thông qua đối chứng B0 (quy tắc), B1 (Chỉ URL) và B3 (URL + HTML tĩnh).

**inputs**

- Đặc trưng từ vựng URL, thống kê cấu trúc HTML tĩnh từ Sandbox DOM (ADP-02) và chế độ B0/B1/B3

**steps**

- B0/B1 chỉ phân tích URL; B3 dùng URL và HTML tĩnh được cung cấp, hạ cấp B1 khi HTML thiếu/lỗi theo contract.
- Trả suspicion_score và ngưỡng của phiên bản; bằng chứng/attribution có định vị khi lõi cung cấp.
- Không mở URL sống, follow redirect hoặc thực thi form/script. Tham chiếu tĩnh không chứng minh hành vi website động.
- Phân tích ngữ cảnh/thương hiệu và quan hệ endpoint là hướng nghiên cứu; phải chứng minh đóng góp và generalization trên domain chưa thấy.

**outputs**

- ENG-02 · AnalysisChannel: mode (B0/B1/B3), status, score, threshold, evidence[], attributions[]

**guards**

- Tuyệt đối tách biệt 'Điểm nghi vấn' với 'Xác suất đã hiệu chỉnh'
- Hạ cấp B3 → B1 không bao giờ được tự động gán nhãn 'website an toàn'

**links**

- adp_web
- deg_thao
- orch
- mlops_eval

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "eng_thao",
  "title": "ENG-02 · Phishing Web Tĩnh",
  "state": "UNVERIFIED",
  "label": "CHƯA CÓ MINH CHỨNG",
  "proposed_owner": "Phụ trách ENG02",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

### eng_hung — ENG-03 · Deepfake Hình–Tiếng

**title:** ENG-03 · Deepfake Hình–Tiếng

**sub:** ENG01 3 · ENG03 · 4 nhóm · Grad-CAM

**badge:** CHƯA CÓ MINH CHỨNG

**status:** project

**role:** Rà soát video ngắn trong phạm vi lõi được bàn giao. Timeline/vùng chú ý không tự chứng minh mô hình hiểu thời gian hoặc đồng bộ hình–tiếng.

**inputs**

- Chuỗi khung hình ROI khuôn mặt, phổ âm thanh 16kHz và báo cáo chất lượng nén từ ADP-05

**steps**

- Chỉ chạy nhánh AUDIO_VISUAL/VISUAL_ONLY/AUDIO_ONLY khi lõi bàn giao hỗ trợ và luồng tương ứng hợp lệ.
- Chỉ xuất nhãn tổ hợp bốn nhóm khi đã đánh giá đủ hình và tiếng; thiếu modality không phải kết quả âm tính.
- Trả mốc bằng chứng và giải thích khi có; giữ cảnh báo chất lượng và giới hạn của Grad-CAM.
- Temporal consistency, lip-sync và fusion theo chất lượng là hướng cần thực nghiệm so với baseline; chưa xác nhận từ sơ đồ hoặc fixture.

**outputs**

- ENG-03 · AnalysisChannel: mode, audio, forgery_category, score, evidence[], warnings[]

**guards**

- Bắt buộc kèm lưu ý: 'Grad-CAM chỉ thể hiện vùng mô hình tập trung chú ý, không phải bằng chứng khẳng định chỉnh sửa'
- Video bị nén mờ bắt buộc hiển thị cảnh báo suy giảm độ tin cậy

**links**

- adp_av
- deg_hung
- orch
- mlops_eval
- pat_bulkhead

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "eng_hung",
  "title": "ENG-03 · Deepfake Hình–Tiếng",
  "state": "UNVERIFIED",
  "label": "CHƯA CÓ MINH CHỨNG",
  "proposed_owner": "Phụ trách ENG03",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

### deg_hieu — Kiểm soát Bất định (Abstention)

**title:** Kiểm soát Bất định (Abstention)

**sub:** Thiếu cam kết → Chưa đủ căn cứ

**status:** safe

**role:** Cơ chế từ chối suy diễn của ENG-01 khi văn bản đầu vào chỉ chứa từ khóa đầu tư chung chung mà thiếu cam kết tài chính cụ thể.

**inputs**

- Đầu ra thô và độ tin cậy bối cảnh từ ENG-01

**steps**

- Kiểm tra sự hiện diện của cụm cam kết lợi nhuận/bảo toàn vốn hoặc tín hiệu đối chiếu SEC/IAPD
- Nếu thiếu căn cứ hoặc tín hiệu mâu thuẫn → đặt status = ABSTAINED và score_type = null, score = null

**outputs**

- Trạng thái 'Chưa đủ căn cứ kết luận' kèm hướng dẫn người dùng cung cấp thêm thông tin hoặc tự xác minh

**guards**

- Không ép mô hình xuất xác suất cao hoặc kết luận an toàn khi thiếu ngữ cảnh

**links**

- eng_hieu
- xai

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "deg_hieu",
  "title": "Kiểm soát Bất định (Abstention)",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** MỚI HỢP ĐỒNG

### deg_thao — Hạ cấp An toàn (B3 → B1)

**title:** Hạ cấp An toàn (B3 → B1)

**sub:** HTML lỗi/trống → DEGRADED

**status:** safe

**role:** Cơ chế hạ cấp tự động của ENG-02 khi thiếu bản sao HTML hoặc tệp HTML bị lỗi mã hóa / vượt dung lượng.

**inputs**

- Cờ degraded từ Sandbox DOM (ADP-02) và kết quả nhánh B1 (Chỉ URL)

**steps**

- Chuyển active_mode từ B3 về B1 (Chỉ URL) và gắn cờ degraded = true
- Hiển thị biểu ngữ cảnh báo rõ ràng: 'Chưa phân tích nội dung HTML'

**outputs**

- PhishingResult ở chế độ B1 kèm thông báo giới hạn phạm vi đánh giá

**guards**

- Tuyệt đối tuân thủ nguyên tắc missing ≠ false (thiếu HTML không đồng nghĩa website an toàn)

**links**

- eng_thao
- xai

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "deg_thao",
  "title": "Hạ cấp An toàn (B3 → B1)",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** MỚI HỢP ĐỒNG

### deg_hung — Đơn mô thức & Cảnh báo Nén

**title:** Đơn mô thức & Cảnh báo Nén

**sub:** Mất tiếng → VISUAL_ONLY · Nén mờ

**status:** safe

**role:** Cơ chế thích ứng của ENG-03 khi video cuộc gọi thực tế bị mất luồng âm thanh hoặc suy giảm chất lượng do nén.

**inputs**

- Báo cáo quality_diagnostics từ ADP-05 (has_audio_stream, compression_degraded)

**steps**

- Thiếu tiếng → DEGRADED/VISUAL_ONLY, audio=NOT_EVALUATED.
- Hỏng hình nhưng còn tiếng dùng được → DEGRADED/AUDIO_ONLY, audio=EVALUATED.
- Cả hai chế độ đơn mô thức có forgery_category=null; không có luồng dùng được → ERROR/UNAVAILABLE, không điểm.

**outputs**

- DeepfakeResult ở trạng thái DEGRADED kèm danh sách cảnh báo thận trọng

**guards**

- Không sinh điểm giả khi tệp video hỏng header hoặc không phát hiện được khuôn mặt

**links**

- eng_hung
- xai

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "deg_hung",
  "title": "Đơn mô thức & Cảnh báo Nén",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** MỚI HỢP ĐỒNG

### orch — ORC-01 · Điều phối & ưu tiên

**title:** ORC-01 · Điều phối & ưu tiên

**sub:** Kết quả theo kênh · không cộng điểm

**status:** project

**role:** Điều phối và tổng hợp ưu tiên theo contract hiện có. Khử trùng nguồn không đồng nghĩa hiểu quan hệ bằng chứng.

**inputs**

- ScamResult (ENG-01), PhishingResult (ENG-02), DeepfakeResult (ENG-03)

**steps**

- Định tuyến URL đến ENG-01/02 khi Scope cho phép, chung source_id.
- Chỉ COMPLETED/DEGRADED sinh score/priority; kênh đang chạy không có bằng chứng.
- Lấy mức cao nhất HIGH > MEDIUM > LOW, không cộng điểm. Không có kết quả: PENDING nếu còn chạy; INSUFFICIENT_EVIDENCE nếu đã xong.

**outputs**

- AnalysisSnapshot: analysis_id, scope, revision, done, expires_at, channels[3], sources, triage, verification_actions.

**guards**

- Tuyệt đối không cộng trung bình hay lấy max trên xác suất (ENG-01) và điểm nghi vấn (ENG-02/03)
- Dedup theo source_id giữa OCR và chat; hợp provenance, không cộng trùng URL.
- Các phần Adaptive/LLM/Feedback là P2, không sửa score hoặc triage gốc.
- Không gộp thực thể hoặc khẳng định quan hệ chỉ vì nguồn ở cùng lượt.
- Liên kết ngữ nghĩa/xử lý mâu thuẫn là mục tiêu chưa cam kết, tách khỏi quy tắc triage hiện tại.

**links**

- eng_hieu
- eng_thao
- eng_hung
- xai
- pat_scatter
- pat_triage

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "orch",
  "title": "ORC-01 · Điều phối & ưu tiên",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phụ trách ENG02",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** MỚI HỢP ĐỒNG

### xai — ORC-02 · Chuẩn hóa XAI 2 Tầng

**title:** ORC-02 · Chuẩn hóa XAI 2 Tầng

**sub:** Tầng 1 Bằng chứng thô ↔ Tầng 2 Mô hình

**status:** safe

**role:** Hiển thị dấu hiệu và đóng góp mô hình khi được cung cấp; liên kết theo neo dữ liệu hợp lệ. Liên kết XAI–nguồn chưa phải suy luận quan hệ giữa các nguồn.

**inputs**

- Source, Evidence có source_id/loc; Attribution có evidence_ids theo contract.

**steps**

- Tầng 1: dấu hiệu quan sát được, gắn vị trí trong nguồn.
- Tầng 2: đóng góp hoặc vùng chú ý do lõi cung cấp, luôn nêu giới hạn.
- P0 có liên kết tối thiểu; P1 hai chiều khi có neo. Không tạo liên kết khi nguồn/locator không hợp lệ.

**outputs**

- Cấu trúc XAI 2 tầng đồng bộ cho cả góc nhìn Người dùng phổ thông và Hội đồng khoa học

**guards**

- H1 diễn tập dùng cùng snapshot; giao thức chính thức tại Core Features, Phụ lục A.3.
- Không coi XAI, danh sách cảnh báo hoặc bản trích là kết luận pháp lý.

**links**

- orch
- deg_hieu
- deg_thao
- deg_hung
- out
- client

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "xai",
  "title": "ORC-02 · Chuẩn hóa XAI 2 Tầng",
  "state": "IMPLEMENTED_CLIENT",
  "label": "CLIENT CÓ MÃ",
  "proposed_owner": "Phụ trách ENG03",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_06_Prototype_v0.9.html",
      "scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** CLIENT CÓ MÃ

### out — ORC-03 · Đầu ra & vòng đời

**title:** ORC-03 · Đầu ra & vòng đời

**sub:** Thuật ngữ đúng · snapshot có TTL

**status:** safe

**role:** Lớp kiểm soát cuối trước khi trả JSON response: khóa chuẩn thuật ngữ, sinh checklist xác minh và bảo đảm quyền riêng tư.

**inputs**

- Kết quả điều phối từ ORC-01 và hồ sơ bằng chứng XAI 2 tầng từ ORC-02

**steps**

- Kiểm tra kỷ luật thuật ngữ: bảo đảm chỉ ENG-01 dùng 'Xác suất đã hiệu chỉnh', ENG-02/03 dùng 'Điểm nghi vấn'
- Cung cấp verification_actions theo schema và dữ kiện; không tạo nguồn hoặc lời khẳng định mới.
- Giữ dữ liệu lượt tối đa 10 phút để trả snapshot, sau đó thu hồi. Không ghi hiện vật vào log.

**outputs**

- AnalysisSnapshot với channels, triage và verification_actions

**guards**

- HIGH là ưu tiên rà soát, không xác nhận lừa đảo; LOW không bảo đảm an toàn.
- Giữ RAM tối đa 10 phút, không kéo dài bằng polling và không ghi hiện vật vào log.
- Model confidence, chất lượng bằng chứng và mức nghiêm trọng là ba khái niệm riêng; không tạo điểm chung chưa đánh giá.

**links**

- xai
- verdict_ui
- ext_verify

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "out",
  "title": "ORC-03 · Đầu ra & vòng đời",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** MỚI HỢP ĐỒNG

### verdict_ui — Progressive UI & JSON Response

**title:** Progressive UI & JSON Response

**sub:** Cập nhật từng thẻ độc lập · Liên kết 2 chiều

**status:** project

**role:** Hiển thị các kết quả/tác vụ mô phỏng trong hội thoại và bảng bằng chứng của prototype gốc; kết quả tích hợp backend còn cần nghiệm thu riêng.

**inputs**

- POST trả 202 và snapshot ban đầu. GET theo mã lượt trả kết quả mới theo revision.

**steps**

- Giữ ngữ cảnh phiên và kết quả từng tác vụ; trình bày phần thiếu/lỗi theo tình huống mẫu.
- Người dùng xem căn cứ trong inspector, hỏi thêm khi hữu ích và chọn bước xác minh.
- Phân biệt dấu hiệu, dữ kiện người dùng cung cấp và kết quả mô hình; chỉ hiển thị chi tiết căn cứ khi người dùng cần.

**outputs**

- Giao diện rà soát và checklist xác minh; chưa xác nhận hiệu quả mô hình hoặc nghiên cứu.

**guards**

- Mọi cảnh báo đều gắn kèm hành động kiểm chứng cụ thể ở kênh chính thức

**links**

- out
- client
- pat_prog

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "verdict_ui",
  "title": "Progressive UI & JSON Response",
  "state": "IMPLEMENTED_CLIENT",
  "label": "CLIENT CÓ MÃ",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_06_Prototype_v0.9.html",
      "scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** CLIENT CÓ MÃ

### pat_scope — Pattern 01 · Scope-Driven Strategy

**title:** Pattern 01 · Scope-Driven Strategy

**sub:** Pydantic Middleware · Khóa ranh giới ENG01

**badge:** MỚI HỢP ĐỒNG

**status:** safe

**role:** Mẫu thiết kế kiểm soát phạm vi ngay tại tầng tiếp nhận API để bảo đảm tính độc lập tuyệt đối của 03 Dự án.

**inputs**

- AnalysisRequest kèm tham số scope ∈ {nckh, eng01, eng02, eng03}

**steps**

- Kiểm tra scope tại Pydantic Validator trước khi khởi tạo bất kỳ pipeline xử lý nào
- Nếu scope thuộc {eng01, eng02, eng03}: từ chối các trường mở rộng MFI (ocr_image, behavior_flags)
- Định tuyến thẳng tới đúng 1 Engine mục tiêu với tham số τ và calibrator đã khóa cứng của ENG01 đó

**outputs**

- ScopedExecutionContext cô lập hoàn toàn giữa trình bày ENG01 và demo hợp nhất MFI

**guards**

- Không bao giờ kích hoạt chéo các phân hệ khác khi người dùng đang ở chế độ trình bày ENG01 đơn lẻ

**links**

- api
- pat_scatter

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "pat_scope",
  "title": "Pattern 01 · Scope-Driven Strategy",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

### pat_bulkhead — Pattern 02 · Bulkhead & giới hạn hàng đợi (circuit breaker là phương án nâng cao)

**title:** Pattern 02 · Bulkhead & giới hạn hàng đợi (circuit breaker là phương án nâng cao)

**sub:** Cô lập Worker Video/OCR · Mục tiêu p95 video 5s

**badge:** MỚI HỢP ĐỒNG

**status:** safe

**role:** Mẫu thiết kế vách ngăn tài nguyên tách biệt luồng xử lý đa phương tiện nặng (Video/OCR) khỏi luồng văn bản/URL nhẹ.

**inputs**

- Tác vụ nặng từ ADP-03 (PaddleOCR) và ADP-05 / ENG-03 (Video Deepfake)

**steps**

- Cấp phát ProcessPool/Worker riêng biệt cho tác vụ giải mã video, trích xuất ROI khuôn mặt và tính Grad-CAM
- Đo p95 video theo mục tiêu 5 giây. Thời hạn xử lý worker được cấu hình riêng.
- Nếu tệp video hỏng codec gây treo worker: ngắt riêng worker đó và trả trạng thái lỗi an toàn cho thẻ ENG-03

**outputs**

- Cô lập lỗi tài nguyên; đo p95 kênh nhẹ ≤1,5 giây và video ≤5 giây trên cấu hình chốt. Đây là mục tiêu, không phải số đã đạt.

**guards**

- Giới hạn hàng đợi; hết năng lực trước tiếp nhận trả 503.
- Kênh lỗi sau tiếp nhận dùng ERROR/UNAVAILABLE; các kênh khác tiếp tục.

**links**

- adp_av
- eng_hung
- pat_prog

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "pat_bulkhead",
  "title": "Pattern 02 · Bulkhead & giới hạn hàng đợi (circuit breaker là phương án nâng cao)",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

### pat_sandbox — Pattern 03 · Parser tĩnh không egress

**title:** Pattern 03 · Parser tĩnh không egress

**sub:** Parser ngoại tuyến và trình xem textContent

**badge:** MỚI HỢP ĐỒNG

**status:** safe

**role:** Thiết kế phân tích tĩnh; kiểm chứng an toàn bằng AT08 và kiểm thử backend riêng.

**inputs**

- Chuỗi URL và bản sao mã nguồn HTML tĩnh do người dùng cung cấp

**steps**

- Parse HTML ngoại tuyến trong môi trường không có egress.
- Giữ nguyên Source chuẩn hóa LF và định vị số dòng từ 1.
- Hiển thị bằng nút chữ; sanitizer nếu có chỉ dùng trên bản dẫn xuất có ánh xạ vị trí.

**outputs**

- Source và bằng chứng định vị được, không tải tài nguyên của hiện vật.

**guards**

- Tuân thủ tuyệt đối ranh giới Out-of-Scope (không kết nối mạng ngoài)

**links**

- adp_web
- eng_thao

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "pat_sandbox",
  "title": "Pattern 03 · Parser tĩnh không egress",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

### pat_scatter — Pattern 04 · Scatter-Gather Router

**title:** Pattern 04 · Scatter-Gather Router

**sub:** asyncio.gather · Nhân bản URL song song

**badge:** MỚI HỢP ĐỒNG

**status:** project

**role:** Mẫu điều phối phát tán đồng thời tác vụ tới các phân hệ phù hợp và thu thập kết quả không đồng đều về mặt thời gian.

**inputs**

- Gói dữ liệu đã qua tầng Adapter (Text, URL, DOM stats, ROI/Audio)

**steps**

- Kiểm tra sự hiện diện của từng loại dữ liệu để xác định tập channels
- Nếu có URL: nhân bản tham chiếu gửi song song tới ENG-01 (đánh giá ngữ cảnh đầu tư) và ENG-02 (đánh giá hạ tầng phishing)
- Phát tán tác vụ qua asyncio.gather() và đánh dấu trạng thái MISSING cho các kênh không có dữ liệu

**outputs**

- Tập kết quả thô không đồng nhất từ các Engine đã kích hoạt

**guards**

- Không phạt điểm khi người dùng chỉ cung cấp 1 hoặc 2 kênh dữ liệu (Missing Modality)

**links**

- pat_scope
- orch
- pat_triage

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "pat_scatter",
  "title": "Pattern 04 · Scatter-Gather Router",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

### pat_triage — Pattern 05 · Non-Intrusive Triage Matrix

**title:** Pattern 05 · Non-Intrusive Triage Matrix

**sub:** Envelope Pattern · Không cộng gộp điểm

**badge:** MỚI HỢP ĐỒNG

**status:** project

**role:** Mẫu tổng hợp quyết định bảo toàn nguyên vẹn thang đo toán học khác nhau của 03 Dự án.

**inputs**

- ScamResult (Xác suất P), PhishingResult (Điểm S + τ), DeepfakeResult (4 nhóm + Mức nghi vấn)

**steps**

- Giữ nguyên từng AnalysisChannel trong channels[3].
- Triage lấy mức cao nhất HIGH > MEDIUM > LOW từ kênh có kết quả.
- triage.evidence_ids dẫn một lần cho mỗi source_id; tham chiếu phải tồn tại.

**outputs**

- triage.priority, triage.summary và triage.evidence_ids.

**guards**

- Cấm cộng trung bình (P + S1 + S2)/3 vì sai bản chất thống kê giữa xác suất hiệu chỉnh và điểm nghi vấn

**links**

- pat_scatter
- orch
- xai

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "pat_triage",
  "title": "Pattern 05 · Non-Intrusive Triage Matrix",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

### pat_prog — Pattern 06 · Hybrid Sync/Async & Progressive UI

**title:** Pattern 06 · Hybrid Sync/Async & Progressive UI

**sub:** Kết quả sớm và polling snapshot

**badge:** MỚI HỢP ĐỒNG

**status:** safe

**role:** Mẫu tối ưu trải nghiệm người dùng khi kết hợp các mô hình có độ trễ chênh lệch khác nhau, cần đo trên cùng một giao diện.

**inputs**

- Snapshot từng kênh; mỗi snapshot có analysis_id, revision, done và expires_at

**steps**

- POST /analyze trả 202 cùng snapshot đầy đủ, có thể done=true nếu đã hoàn tất.
- Kết quả kênh nhẹ xuất hiện ngay khi có; video QUEUED/RUNNING không sinh điểm/bằng chứng.
- GET mỗi giây; chỉ nhận revision mới hơn và cùng mã/Scope; dừng khi done, hết hạn, hủy hoặc đổi Scope.

**outputs**

- Giao diện phản hồi tức thì, không bị treo cứng toàn trang khi xử lý video

**guards**

- Không tuyên bố độ trễ cố định từ fixture.
- Đổi Scope abort request client và bỏ phản hồi cũ.

**links**

- pat_bulkhead
- out
- verdict_ui

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "pat_prog",
  "title": "Pattern 06 · Hybrid Sync/Async & Progressive UI",
  "state": "CONTRACT_ONLY",
  "label": "MỚI HỢP ĐỒNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_04_Architecture_v0.9.html#openapi",
      "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

### mlops_data — 3 Bộ Dữ liệu Benchmark Chuẩn

**title:** 3 Bộ Dữ liệu Benchmark Chuẩn

**sub:** Mendeley V2 · PhreshPhish · FakeAVCeleb

**status:** project

**role:** Nguồn dữ liệu chuẩn hóa độc lập cho 03 Dự án, tách biệt hoàn toàn khỏi luồng sử dụng của người dùng cuối.

**inputs**

- ENG01 1: Mendeley V2; ENG01 2: PhreshPhish & PhiUSIIL; ENG01 3: FakeAVCeleb

**steps**

- Làm sạch dữ liệu, loại bỏ bản ghi trùng lặp và chuẩn hóa nhãn gốc theo đúng kế hoạch dự án từng ENG01
- Kiểm tra tính hợp lệ bản quyền và lưu trữ phiên bản dữ liệu cố định phục vụ tái lập
- Feedback chỉ nhận sau opt-in, cách ly và human review; không tự đưa vào train/test.

**outputs**

- Tập dữ liệu sạch sẵn sàng cho bước phân tách chống rò rỉ

**guards**

- Không trộn lẫn dữ liệu người dùng nhập trên web sandbox vào tập huấn luyện

**links**

- mlops_split
- ext_bench

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "mlops_data",
  "title": "3 Bộ Dữ liệu Benchmark Chuẩn",
  "state": "UNVERIFIED",
  "label": "CHƯA CÓ MINH CHỨNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** CHƯA CÓ MINH CHỨNG

### mlops_split — Phân tách Chống Rò rỉ Dữ liệu

**title:** Phân tách Chống Rò rỉ Dữ liệu

**sub:** GroupKFold · Unseen Domains · Subject-Disjoint

**status:** safe

**role:** Bảo đảm đánh giá trung thực khả năng tổng quát hóa của mô hình trên các thực thể, tên miền và chủ thể chưa từng xuất hiện khi huấn luyện.

**inputs**

- Dữ liệu đã làm sạch từ 03 bộ benchmark

**steps**

- ENG01 1: Chia GroupKFold theo thực thể/chiến dịch chào mời để tránh trùng mẫu
- ENG01 2: Tách tập kiểm thử tên miền chưa từng thấy (unseen domains) độc lập với tập train
- ENG01 3: Chia tập không trùng người nói (subject-disjoint) và tạo tập kiểm thử nén video

**outputs**

- Các phân vùng Train / Validation / Frozen Test Set cố định

**guards**

- Tuyệt đối không dùng tập Test để tinh chỉnh siêu tham số hay chọn ngưỡng cảnh báo τ

**links**

- mlops_data
- mlops_train
- mlops_eval

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "mlops_split",
  "title": "Phân tách Chống Rò rỉ Dữ liệu",
  "state": "UNVERIFIED",
  "label": "CHƯA CÓ MINH CHỨNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** CHƯA CÓ MINH CHỨNG

### mlops_train — Huấn luyện & Hiệu chỉnh (Validation)

**title:** Huấn luyện & Hiệu chỉnh (Validation)

**sub:** B0→B3 · Đánh giá Brier · Khóa ngưỡng τ

**status:** project

**role:** Thực nghiệm đối chứng lũy tiến từ baseline đơn giản đến mô hình hoàn chỉnh và hiệu chỉnh độ tin cậy trên tập Validation.

**inputs**

- Tập Train và Validation từ bước phân tách chống rò rỉ

**steps**

- Huấn luyện chuỗi đối chứng: B0 (luật cơ bản) → B1 (mô hình đơn kênh) → B3 (đa đặc trưng HTML / đa mô thức AV)
- Hiệu chỉnh xác suất mô hình đầu tư (ENG-01) và tối ưu Brier Score trên tập Validation
- Khóa ngưỡng quyết định τ (ENG-02) tại mức FPR mục tiêu trên Validation

**outputs**

- Mô hình ứng viên, bộ hiệu chỉnh (Calibrator) và tham số ngưỡng τ đã khóa

**guards**

- Bảo toàn 100% kiến trúc mô hình và tham số đã phê duyệt trong 03 kế hoạch dự án ENG01

**links**

- mlops_split
- mlops_eval

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "mlops_train",
  "title": "Huấn luyện & Hiệu chỉnh (Validation)",
  "state": "UNVERIFIED",
  "label": "CHƯA CÓ MINH CHỨNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** CHƯA CÓ MINH CHỨNG

### mlops_eval — Đánh giá Test & Frozen Model Registry

**title:** Đánh giá Test & Frozen Model Registry

**sub:** Brier · PR-AUC · Grad-CAM Sanity · Artifacts

**status:** safe

**role:** Kiểm định toàn diện trên tập Test khóa cứng và xuất bộ trọng số tĩnh nạp đồng bộ vào cả 03 Core Engines.

**inputs**

- Mô hình đã khóa ngưỡng τ và Frozen Test Set độc lập

**steps**

- Đo Brier Score (ENG-01), PR-AUC & Recall@FPR trên unseen domains (ENG-02), hiệu năng 4 nhóm & độ bền nén (ENG-03)
- Thực hiện Grad-CAM sanity checks và kiểm thử tiêm lỗi biên AT01–AT24
- Đóng gói 3 gói artifact tĩnh (scam_cal_v1.pkl, phish_b3_v1.pkl, av_sync_v1.pt) nạp vào Runtime ở chế độ chỉ đọc

**outputs**

- Báo cáo thực nghiệm có khoảng tin cậy và 03 gói trọng số tĩnh cho ENG-01, ENG-02, ENG-03

**guards**

- Phân phối artifact cho cả 3 lõi ENG01; tuyệt đối không tự cập nhật trọng số từ phiên sử dụng web
- Candidate/reference release cần reviewer, manifest/checksum, test khóa độc lập và rollback.

**links**

- mlops_train
- mlops_split
- eng_hieu
- eng_thao
- eng_hung

**ref:** MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)

**implementation**

```json
{
  "module_id": "mlops_eval",
  "title": "Đánh giá Test & Frozen Model Registry",
  "state": "UNVERIFIED",
  "label": "CHƯA CÓ MINH CHỨNG",
  "proposed_owner": "Phân công G0 cần xác nhận",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [],
  "as_of": "2026-12-05",
  "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
}
```

**badge:** CHƯA CÓ MINH CHỨNG

### adaptive — CF11 · Adaptive Verification [P2]

**title:** CF11 · Adaptive Verification [P2]

**sub:** KN-First + LLM 0–1 lần thử [COMMITTED_V09]

**status:** project

**role:** Agent V2 tập trung v0.9: tối đa 3 câu hỏi đã duyệt, khử trùng theo fact và map riêng từng Engine.

**inputs**

- Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt.

**steps**

- POST /api/v1/verify/start chọn tối đa 3 câu từ question_bank; FactObservation user_reported/UNVERIFIED.
- POST /api/v1/verify/answer kiểm tra phiên, source, revision và idempotency; đáp án lặp không cộng điểm lại.
- P2 Shadow giữ riêng theo từng Engine, không sửa P1 hoặc triage lõi. Contract cam kết; prototype chỉ mô phỏng.

**outputs**

- Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi.

**guards**

- Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành.

**links**

- client
- orch

**ref:** Core Features §3 CF11; Phụ lục A/B. PID quản lý phê duyệt phạm vi.

**badge:** CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU

**implementation**

```json
{
  "module_id": "adaptive",
  "title": "CF11 · Adaptive Verification [P2]",
  "state": "COMMITTED_V09",
  "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
  "proposed_owner": "ENG01; ENG03 (đề xuất)",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_06_Prototype_v0.9.html",
      "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
}
```

### advice — CF12 · LLM 0–1 lần thử [P2]

**title:** CF12 · LLM 0–1 lần thử [P2]

**sub:** KN-First + LLM 0–1 lần thử [COMMITTED_V09]

**status:** project

**role:** KN-First v0.9: HIT dùng mẫu duyệt; MISS tối đa 1 lần thử LLM/analysis_id; lỗi dùng fallback.

**inputs**

- Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt.

**steps**

- POST /api/v1/explanations kiểm tra revision và bằng chứng hiện có.
- Engine include_explanation=false; ngân sách nguyên tử, idempotency, không retry; whitelist template/evidence IDs.
- Candidate đã khử PII ở PENDING_REVIEW; không tự publish; prototype không gọi LLM thật.

**outputs**

- Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi.

**guards**

- Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành.

**links**

- client
- orch

**ref:** Core Features §3 CF12; Phụ lục A/B. PID quản lý phê duyệt phạm vi.

**badge:** CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU

**implementation**

```json
{
  "module_id": "advice",
  "title": "CF12 · LLM 0–1 lần thử [P2]",
  "state": "COMMITTED_V09",
  "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
  "proposed_owner": "ENG02; ENG03 (đề xuất)",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_06_Prototype_v0.9.html",
      "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
}
```

### feedback — CF13 · Feedback tự nguyện [P2]

**title:** CF13 · Feedback tự nguyện [P2]

**sub:** Opt-in metadata-only · QUARANTINED_UNREVIEWED

**status:** project

**role:** Mở rộng P2, tách TTL hiện vật và cách ly chờ duyệt.

**inputs**

- Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt.

**steps**

- Opt-in metadata → kho cách ly riêng, chưa phải nhãn ground truth.
- Không đưa phản hồi thẳng vào benchmark hoặc test khóa.
- Người rà soát và release manifest được quản lý riêng.

**outputs**

- Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi.

**guards**

- Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành.

**links**

- client
- feedback_quarantine

**ref:** Core Features §3 CF13; Phụ lục A/B. PID quản lý phê duyệt phạm vi.

**badge:** ĐỀ XUẤT P2

**implementation**

```json
{
  "module_id": "feedback",
  "title": "CF13 · Feedback tự nguyện [P2]",
  "state": "PROPOSED_P2",
  "label": "ĐỀ XUẤT P2",
  "proposed_owner": "ENG01; người rà soát duyệt (đề xuất)",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_06_Prototype_v0.9.html",
      "scope": "Chỉ diễn tập chính sách cục bộ, không có dịch vụ P2 thật."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Phê duyệt P2, triển khai server, kiểm thử, quyền dữ liệu và bản ghi bàn giao."
}
```

### feedback_quarantine — Kho cách ly phản hồi [P2]

**title:** Kho cách ly phản hồi [P2]

**sub:** KN-First + LLM 0–1 lần thử [COMMITTED_V09]

**status:** project

**role:** Kho kb_candidates v0.9 cách ly ứng viên tri thức; feedback opt-in là nguồn P2 riêng.

**inputs**

- Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt.

**steps**

- Tiếp nhận candidate đã khử PII từ KN-First; không lưu raw data mặc định.
- Ứng viên chưa review không phải ground truth; không tự vào KN hoặc train/validation/test.

**outputs**

- Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi.

**guards**

- Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành.

**links**

- feedback
- release_review

**ref:** Core Features §3 CF13/Phụ lục B; Architecture, Feedback/Release; PID §9.

**badge:** CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU

**implementation**

```json
{
  "module_id": "feedback_quarantine",
  "title": "Kho cách ly phản hồi [P2]",
  "state": "COMMITTED_V09",
  "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
  "proposed_owner": "ENG01; người rà soát (đề xuất)",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_06_Prototype_v0.9.html",
      "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
}
```

### release_review — Human review candidate [P2]

**title:** Human review candidate [P2]

**sub:** KN-First + LLM 0–1 lần thử [COMMITTED_V09]

**status:** project

**role:** Đã chốt vào phạm vi v0.9 (COMMITTED_V09): KN-First + tối đa 1 lần LLM khi MISS, lưu kb_candidates.

**inputs**

- Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt.

**steps**

- Xác minh nhãn, quyền dữ liệu và nguồn danh sách chính thức.
- Dedup theo thực thể/miền/chủ thể, đối chiếu test khóa để loại nhiễm bẩn.
- Người duyệt khác người chuẩn bị; không dùng test khóa chọn candidate.

**outputs**

- Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi.

**guards**

- Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành.

**links**

- feedback_quarantine
- release_control

**ref:** Core Features §3 CF13/Phụ lục B; Architecture, Feedback/Release; PID §9.

**badge:** CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU

**implementation**

```json
{
  "module_id": "release_review",
  "title": "Human review candidate [P2]",
  "state": "COMMITTED_V09",
  "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
  "proposed_owner": "Người rà soát độc lập (đề xuất)",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_06_Prototype_v0.9.html",
      "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
}
```

### release_control — Reference release / rollback [P2]

**title:** Reference release / rollback [P2]

**sub:** KN-First + LLM 0–1 lần thử [COMMITTED_V09]

**status:** project

**role:** Đã chốt vào phạm vi v0.9 (COMMITTED_V09): KN-First + tối đa 1 lần LLM khi MISS, lưu kb_candidates.

**inputs**

- Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt.

**steps**

- Manifest, checksum, schema, diff, reviewer và version trước phải đầy đủ.
- Activate nguyên tử sau human approval; sự cố rollback bản đã biết tốt.
- Không sửa snapshot cũ theo release mới; không tự cập nhật SEC/IAPD từ lời khai.

**outputs**

- Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi.

**guards**

- Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành.

**links**

- release_review
- feedback

**ref:** Core Features §3 CF13/Phụ lục B; Architecture, Feedback/Release; PID §9.

**badge:** CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU

**implementation**

```json
{
  "module_id": "release_control",
  "title": "Reference release / rollback [P2]",
  "state": "COMMITTED_V09",
  "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
  "proposed_owner": "ENG02; người rà soát duyệt (đề xuất)",
  "verified_contributors": [],
  "contribution_evidence": [],
  "evidence": [
    {
      "artifact": "MFI_06_Prototype_v0.9.html",
      "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
    }
  ],
  "as_of": "2026-12-05",
  "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
}
```

### target_scope — Nhu cầu và phạm vi

**title:** Nhu cầu và phạm vi

**sub:** MỤC TIÊU · chưa cam kết triển khai

**status:** project

**badge:** MỤC TIÊU CHƯA CAM KẾT

**role:** Tầm nhìn T-shaped độc lập với giới hạn phiên bản.

**inputs**

- Use case được duyệt; bằng chứng có quyền sử dụng.

**steps**

- Xác định tác vụ theo đầu vào × tình huống × hành trình.
- Chọn capability theo giá trị và nguồn lực, không tự tăng kế hoạch dự án.

**outputs**

- Đầu ra thiết kế, chưa có endpoint hoặc kết quả suy luận.

**guards**

- Không đổi schema/điểm lõi hoặc tự tăng phạm vi dự án.

**links**

- orch
- xai

**ref:** PRD §1.1/§4.1; Core Features §4.1/Phụ lục A.6; PID §3.1.

**implementation**

```json
{
  "state": "TARGET_NOT_COMMITTED",
  "label": "MỤC TIÊU CHƯA CAM KẾT",
  "proposed_owner": "Chưa xác nhận — theo PID",
  "verified_contributors": [],
  "evidence": [],
  "next_evidence_required": "Phê duyệt phạm vi, contract và đánh giá đóng góp trước triển khai."
}
```

### target_relation — Quan hệ bằng chứng

**title:** Quan hệ bằng chứng

**sub:** MỤC TIÊU · chưa cam kết triển khai

**status:** project

**badge:** MỤC TIÊU CHƯA CAM KẾT

**role:** Mục tiêu liên kết theo nguồn, tuyên bố và căn cứ, chưa có schema/runtime tổng quát.

**inputs**

- Use case được duyệt; bằng chứng có quyền sử dụng.

**steps**

- Giữ provenance và vị trí; tránh coi bản dẫn xuất là nguồn độc lập.
- Chỉ gán hỗ trợ/đối lập khi cùng đối tượng, tuyên bố và phạm vi; còn lại chưa xác định.

**outputs**

- Đầu ra thiết kế, chưa có endpoint hoặc kết quả suy luận.

**guards**

- Không đổi schema/điểm lõi hoặc tự tăng phạm vi dự án.

**links**

- orch
- xai

**ref:** PRD §1.1/§4.1; Core Features §4.1/Phụ lục A.6; PID §3.1.

**implementation**

```json
{
  "state": "TARGET_NOT_COMMITTED",
  "label": "MỤC TIÊU CHƯA CAM KẾT",
  "proposed_owner": "Chưa xác nhận — theo PID",
  "verified_contributors": [],
  "evidence": [],
  "next_evidence_required": "Phê duyệt phạm vi, contract và đánh giá đóng góp trước triển khai."
}
```

### target_guidance — Hỗ trợ xác minh

**title:** Hỗ trợ xác minh

**sub:** MỤC TIÊU · chưa cam kết triển khai

**status:** project

**badge:** MỤC TIÊU CHƯA CAM KẾT

**role:** Mục tiêu hướng dẫn dựa trên quan hệ đã có căn cứ; chưa phải kết luận lừa đảo.

**inputs**

- Use case được duyệt; bằng chứng có quyền sử dụng.

**steps**

- Chỉ rõ điều đã biết, chưa xác minh và dữ kiện cần thêm.
- Giữ kết quả gốc; so sánh với hiển thị độc lập để đo giá trị tích hợp.

**outputs**

- Đầu ra thiết kế, chưa có endpoint hoặc kết quả suy luận.

**guards**

- Không đổi schema/điểm lõi hoặc tự tăng phạm vi dự án.

**links**

- orch
- xai

**ref:** PRD §1.1/§4.1; Core Features §4.1/Phụ lục A.6; PID §3.1.

**implementation**

```json
{
  "state": "TARGET_NOT_COMMITTED",
  "label": "MỤC TIÊU CHƯA CAM KẾT",
  "proposed_owner": "Chưa xác nhận — theo PID",
  "verified_contributors": [],
  "evidence": [],
  "next_evidence_required": "Phê duyệt phạm vi, contract và đánh giá đóng góp trước triển khai."
}
```

## Các góc nhìn kiến trúc

### c4_context — 00 · Ngữ cảnh Hệ thống (C4 Level 1 — System Context)

Toàn cảnh ranh giới hệ thống MFI-01, hai nhóm người dùng mục tiêu và các hệ thống/nguồn dữ liệu bên ngoài (tối giản 7 khối chuẩn C4).

| Khối trong góc nhìn | Tên |
| --- | --- |
| actor_user | Người dùng Phổ thông |
| actor_council | Hội đồng &amp; Chuyên viên |
| sys_mfi | Hệ thống MFI-01 Sandbox |
| ext_lists | Danh sách Cảnh báo Ngoài |
| ext_bench | 3 Bộ Dữ liệu Benchmark |
| ext_verify | Kênh Xác minh Chính thức |
| ext_oos | Ngoài Phạm vi (Out-of-Scope) |

| Từ | Đến | Nhãn | Loại |
| --- | --- | --- | --- |
| actor_user | sys_mfi | nạp hiện vật nghi vấn | normal |
| actor_council | sys_mfi | chọn Scope &amp; kiểm thử | nckh |
| sys_mfi | ext_lists | đối chiếu pháp nhân | normal |
| ext_bench | sys_mfi | huấn luyện offline | safe |
| sys_mfi | ext_verify | khuyến nghị xác minh | safe |
| ext_oos | sys_mfi | chặn truy cập ngoài | safe |

### c4_runtime — 01 · Kiến trúc Runtime & Điều phối MFI (C4 Level 2 — Container & Flow)

Đặc tả phiên bản: Scope → adapter có xác nhận → lõi được bàn giao → snapshot/ưu tiên/bằng chứng. Không suy trạng thái triển khai từ nhãn Sync/Async.

| Khối trong góc nhìn | Tên |
| --- | --- |
| client | Prototype UI · Trợ lý kiểm chứng |
| api | FastAPI Gateway &amp; Router |
| adp_ocr | ADP-03 · Cầu nối PaddleOCR |
| adp_text | ADP-01 · Chuẩn hóa Văn bản |
| adp_web | ADP-02 · Zero-Trust Sandbox DOM |
| adp_av | ADP-05 · Tách rãnh Hình–Tiếng |
| eng_hieu | ENG-01 · Investment Scam |
| eng_thao | ENG-02 · Phishing Web Tĩnh |
| eng_hung | ENG-03 · Deepfake Hình–Tiếng |
| orch | ORC-01 · Điều phối &amp; ưu tiên |
| xai | ORC-02 · Chuẩn hóa XAI 2 Tầng |
| out | ORC-03 · Đầu ra &amp; vòng đời |
| verdict_ui | Progressive UI &amp; JSON Response |

| Từ | Đến | Nhãn | Loại |
| --- | --- | --- | --- |
| client | api | AnalysisRequest | normal |
| api | adp_ocr | ảnh (MFI) | nckh |
| api | adp_text | raw_text + flags | normal |
| api | adp_web | url + static_html | normal |
| api | adp_av | video / audio | nckh |
| adp_ocr | adp_text | text OCR | nckh |
| adp_ocr | adp_web | URL OCR | nckh |
| adp_text | eng_hieu | TF-IDF + spans | normal |
| adp_web | eng_thao | URL + DOM stats | normal |
| adp_web | eng_hieu | URL song song | nckh |
| adp_av | eng_hung | ROI + 16kHz | nckh |
| eng_hieu | orch | ScamResult | normal |
| eng_thao | orch | PhishingResult | normal |
| eng_hung | orch | DeepfakeResult | nckh |
| orch | xai | triage matrix | nckh |
| xai | out | 2-layer XAI | safe |
| out | verdict_ui | AnalysisSnapshot JSON | safe |

### c4_patterns — 02 · Orchestrator & 6 Mẫu Thiết kế Hệ thống (System Design Patterns)

Kiến trúc kỹ thuật giúp hợp nhất 03 Dự án mà không làm biến dạng thang đo: Scope Strategy, Bulkhead, Zero-Trust AST, Scatter-Gather, Non-Intrusive Triage & Progressive UI.

| Khối trong góc nhìn | Tên |
| --- | --- |
| pat_scope | Pattern 01 · Scope-Driven Strategy |
| pat_bulkhead | Pattern 02 · Bulkhead &amp; giới hạn hàng đợi (circuit breaker là phương án nâng cao) |
| pat_sandbox | Pattern 03 · Parser tĩnh không egress |
| pat_scatter | Pattern 04 · Scatter-Gather Router |
| pat_triage | Pattern 05 · Non-Intrusive Triage Matrix |
| xai | ORC-02 · Chuẩn hóa XAI 2 Tầng |
| out | ORC-03 · Đầu ra &amp; vòng đời |
| pat_prog | Pattern 06 · Hybrid Sync/Async &amp; Progressive UI |

| Từ | Đến | Nhãn | Loại |
| --- | --- | --- | --- |
| pat_scope | pat_scatter | ScopedContext | safe |
| pat_bulkhead | pat_scatter | Worker Pool | nckh |
| pat_sandbox | pat_scatter | DOM AST sạch | safe |
| pat_scatter | pat_triage | Scam + Phish + AV | nckh |
| pat_triage | xai | Envelope &amp; Dải ưu tiên | nckh |
| xai | out | evidence_id ↔ attribution_id | safe |
| out | pat_prog | POST 202 + GET | normal |

### c4_engines — 03 · Ba Lõi ENG01 & Cơ chế Hạ cấp An toàn (C4 Level 3 — Components)

Chi tiết thành phần bên trong 03 Dự án: kỷ luật thuật ngữ đầu ra, cơ chế hạ cấp khi thiếu/lỗi dữ liệu và XAI 2 tầng.

| Khối trong góc nhìn | Tên |
| --- | --- |
| adp_text | ADP-01 · Chuẩn hóa Văn bản |
| eng_hieu | ENG-01 · Investment Scam |
| deg_hieu | Kiểm soát Bất định (Abstention) |
| adp_web | ADP-02 · Zero-Trust Sandbox DOM |
| eng_thao | ENG-02 · Phishing Web Tĩnh |
| deg_thao | Hạ cấp An toàn (B3 → B1) |
| adp_av | ADP-05 · Tách rãnh Hình–Tiếng |
| eng_hung | ENG-03 · Deepfake Hình–Tiếng |
| deg_hung | Đơn mô thức &amp; Cảnh báo Nén |
| xai | ORC-02 · Chuẩn hóa XAI 2 Tầng |
| out | ORC-03 · Đầu ra &amp; vòng đời |

| Từ | Đến | Nhãn | Loại |
| --- | --- | --- | --- |
| adp_text | eng_hieu | text + SEC/IAPD | normal |
| eng_hieu | deg_hieu | kiểm tra đủ căn cứ | safe |
| deg_hieu | xai | AnalysisChannel · ENG-01 | normal |
| adp_web | eng_thao | URL + DOM stats | normal |
| eng_thao | deg_thao | kiểm tra HTML lỗi | safe |
| deg_thao | xai | AnalysisChannel · ENG-02 | normal |
| adp_av | eng_hung | ROI + 16kHz | normal |
| eng_hung | deg_hung | kiểm tra audio &amp; nén | safe |
| deg_hung | xai | AnalysisChannel · ENG-03 | normal |
| xai | out | khóa chuẩn thuật ngữ | safe |

### c4_offline — 04 · Dữ liệu Benchmark & Model Registry (Offline → Inference-Only)

Kế hoạch nghiên cứu ngoại tuyến; cần artifact/log, baseline và bằng chứng đóng góp. Chưa có minh chứng huấn luyện hoặc phân phối ba gói mô hình trong hồ sơ.

| Khối trong góc nhìn | Tên |
| --- | --- |
| mlops_data | 3 Bộ Dữ liệu Benchmark Chuẩn |
| mlops_split | Phân tách Chống Rò rỉ Dữ liệu |
| mlops_train | Huấn luyện &amp; Hiệu chỉnh (Validation) |
| mlops_eval | Đánh giá Test &amp; Frozen Model Registry |
| eng_hieu | ENG-01 · Investment Scam |
| eng_thao | ENG-02 · Phishing Web Tĩnh |
| eng_hung | ENG-03 · Deepfake Hình–Tiếng |

| Từ | Đến | Nhãn | Loại |
| --- | --- | --- | --- |
| mlops_data | mlops_split | dữ liệu đã làm sạch | normal |
| mlops_split | mlops_train | Train / Validation | normal |
| mlops_split | mlops_eval | Frozen Test Set | safe |
| mlops_train | mlops_eval | mô hình &amp; ngưỡng τ | nckh |
| mlops_eval | eng_hieu | scam_cal_v1.pkl | safe |
| mlops_eval | eng_thao | phish_b3_v1.pkl | safe |
| mlops_eval | eng_hung | av_sync_v1.pt | safe |

### c4_p2 — 05 · Đề xuất P2 và vòng đời có kiểm duyệt

Các khối dưới đây là thiết kế đề xuất; có diễn tập UI/chính sách, chưa có dịch vụ P2 hoặc MLOps thực tế.

| Khối trong góc nhìn | Tên |
| --- | --- |
| client | Prototype UI · Trợ lý kiểm chứng |
| adaptive | CF11 · Adaptive Verification [P2] |
| advice | CF12 · LLM 0–1 lần thử [P2] |
| feedback | CF13 · Feedback tự nguyện [P2] |
| feedback_quarantine | Kho cách ly phản hồi [P2] |
| release_review | Human review candidate [P2] |
| release_control | Reference release / rollback [P2] |

| Từ | Đến | Nhãn | Loại |
| --- | --- | --- | --- |
| client | adaptive | ngữ cảnh thiếu → tối đa 2 câu hỏi | nckh |
| client | advice | tùy chọn; 0–1 lần thử | nckh |
| client | feedback | opt-in riêng | nckh |
| feedback | feedback_quarantine | opt-in; kho riêng, chưa là nhãn | safe |
| feedback_quarantine | release_review | review; không tự vào train/test | safe |
| release_review | release_control | human approval + rollback | safe |

### c4_evidence — 06 · T-shaped và quan hệ bằng chứng mục tiêu

Nét đứt: hướng thiết kế chưa cam kết; quy tắc điều phối hiện tại không tự tạo quan hệ. IR01–IR08 tại Core Features §4.1.

| Khối trong góc nhìn | Tên |
| --- | --- |
| orch | ORC-01 · Điều phối &amp; ưu tiên |
| xai | ORC-02 · Chuẩn hóa XAI 2 Tầng |
| out | ORC-03 · Đầu ra &amp; vòng đời |
| target_scope | Nhu cầu và phạm vi |
| target_relation | Quan hệ bằng chứng |
| target_guidance | Hỗ trợ xác minh |

| Từ | Đến | Nhãn | Loại |
| --- | --- | --- | --- |
| orch | xai | kết quả và neo dữ liệu | normal |
| xai | out | hiển thị có giới hạn | normal |
| target_scope | target_relation | use case được duyệt | nckh |
| target_relation | target_guidance | quan hệ có căn cứ | nckh |
