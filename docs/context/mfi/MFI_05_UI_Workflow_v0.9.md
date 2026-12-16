# MFI_05_UI_Workflow_v0.9

> Bản chuyển Markdown ngày 13/12/2026 từ `MFI_05_UI_Workflow_v0.9.html`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `eb3b18603a8b5755244e0d268ef8adb86e33836634848455e83e95c02e886bed`.

[Phụ lục đầy đủ dữ liệu/mã nhúng và sơ đồ](<MFI_05_UI_Workflow_v0.9_embedded.md>)

**Phạm vi v0.9:** Agent V2 tập trung, KN-First, ngân sách 0–1 lần LLM/analysis_id và duyệt kb_candidates là yêu cầu thiết kế cam kết v0.9. COMMITTED_V09 không đồng nghĩa đã triển khai hoặc nghiệm thu. Prototype chỉ mô phỏng cục bộ. Feedback opt-in (CaseFeedback) là phần mở rộng P2 riêng; P2 Shadow là tên điểm ngữ cảnh, không phải mức ưu tiên phạm vi.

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

## UI Workflow · MFI-01 v0.9

14 sơ đồ có bước xử lý, nhánh quyết định và mũi tên. Chọn sơ đồ bên trái; bấm một khối để xem diễn giải ngắn.

WF-01Luồng đầu–cuốiWF-02Ranh giới ScopeWF-03OCR: phải rà soát trước phân tíchWF-04Snapshot và vòng đời bất đồng bộWF-05HTML: B3 hạ xuống B1WF-06Video: hạ cấp theo luồng dùng đượcWF-07Liên kết bằng chứng hai tầngWF-08H1: so sánh cùng kết quả mô hìnhWF-09Lỗi, thu hồi dữ liệu và mức bằng chứngWF-10Giao diện Trợ lý kiểm chứng và eng02 tácWF-11Mức bằng chứng và đóng góp theo GateWF-12Adaptive Verification [P2]WF-13LLM 0–1 lần thử và fallback [P2]WF-14Feedback → duyệt release → rollback [P2]

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-01

Luồng đầu–cuối

Từ hiện vật tới kết quả có bằng chứng và bước xác minh độc lập

Không

Có

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Chọn Scope — nckh / eng01 / eng02 / eng03

Chọn Scope

nckh / eng01 / eng02 / eng03

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Nạp hiện vật — Text, URL, HTML, video; Ảnh → luồng OCR WF-03

Nạp hiện vật

Text, URL, HTML, video

Ảnh → luồng OCR WF-03

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Scope / dữ liệu — Hợp lệ?

Scope / dữ liệu

Hợp lệ?

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Từ chối trước tiếp nhận — 400 / 413 / 422 / 503

Từ chối trước tiếp nhận

400 / 413 / 422 / 503

THIẾT KẾ SERVER

THIẾT KẾ SERVER — POST /api/v1/analyze — 202 + snapshot đầy đủ

POST /api/v1/analyze

202 + snapshot đầy đủ

CHƯA CÓ MINH CHỨNG

CHƯA CÓ MINH CHỨNG — ENG-01 · ENG01 — Văn bản / ngữ cảnh URL; Xác suất đã hiệu chỉnh

ENG-01 · ENG01

Văn bản / ngữ cảnh URL

Xác suất đã hiệu chỉnh

CHƯA CÓ MINH CHỨNG

CHƯA CÓ MINH CHỨNG — ENG-02 · ENG02 — B0 / B1 / B3; Điểm nghi vấn + ngưỡng

ENG-02 · ENG02

B0 / B1 / B3

Điểm nghi vấn + ngưỡng

CHƯA CÓ MINH CHỨNG

CHƯA CÓ MINH CHỨNG — ENG-03 · ENG03 — Video hình–tiếng / đơn mô thức; Worker nền; điểm nghi vấn

ENG-03 · ENG03

Video hình–tiếng / đơn mô thức

Worker nền; điểm nghi vấn

THIẾT KẾ SERVER

THIẾT KẾ SERVER — AnalysisSnapshot — 3 kênh; chưa suy luận quan hệ nguồn

AnalysisSnapshot

3 kênh; chưa suy luận quan hệ nguồn

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Đối chiếu bằng chứng → tự xác minh —

Đối chiếu bằng chứng → tự xác minh

Kênh ngoài Scope → OUT_OF_SCOPE

Chưa nạp đầu vào → NOT_SUBMITTED

GET theo revision mỗi 1 giây

Hạ cấp / thiếu căn cứ → WF-05/06

CF01–CF09; AT01–AT24 — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-01**
Phiên bản hiện tại điều phối, tổng hợp ưu tiên và định vị bằng chứng. Chưa có bước suy luận quan hệ ngữ nghĩa giữa các nguồn; bước mục tiêu không được tính là đã triển khai.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-02

Ranh giới Scope

Cùng một giao diện; ba dự án vẫn độc lập

Hợp lệ

Vi phạm

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Chọn scope trong AnalysisRequest —

Chọn scope trong AnalysisRequest

THIẾT KẾ SERVER

THIẾT KẾ SERVER — nckh — Text + URL + HTML + video; OCR là bước riêng (P1)

nckh

Text + URL + HTML + video

OCR là bước riêng (P1)

THIẾT KẾ SERVER

THIẾT KẾ SERVER — eng01 — Text và/hoặc URL; Chỉ ENG-01

eng01

Text và/hoặc URL

Chỉ ENG-01

THIẾT KẾ SERVER

THIẾT KẾ SERVER — eng02 — URL bắt buộc; HTML tùy chọn; B0 / B1 / B3; chỉ ENG-02

eng02

URL bắt buộc; HTML tùy chọn

B0 / B1 / B3; chỉ ENG-02

THIẾT KẾ SERVER

THIẾT KẾ SERVER — eng03 — Video bắt buộc; Chỉ ENG-03

eng03

Video bắt buộc

Chỉ ENG-03

THIẾT KẾ SERVER

THIẾT KẾ SERVER — API kiểm tra trường theo Scope — Không lặng lẽ loại bỏ trường ngoài phạm vi

API kiểm tra trường theo Scope

Không lặng lẽ loại bỏ trường ngoài phạm vi

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Đúng Scope → chạy lõi hợp lệ — Kênh khác = OUT_OF_SCOPE

Đúng Scope → chạy lõi hợp lệ

Kênh khác = OUT_OF_SCOPE

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Sai Scope → HTTP 422 — Problem.code = SCOPE_VIOLATION

Sai Scope → HTTP 422

Problem.code = SCOPE_VIOLATION

CF01; AT01–AT03, AT23 — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-02**
Tách ba lớp phạm vi: tầm nhìn sản phẩm, phiên bản và kế hoạch dự án từng dự án. Audio/document độc lập chưa được cam kết; đầu vào ngoài capability phải báo giới hạn.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-03

OCR: phải rà soát trước phân tích

Ảnh chỉ được tiếp nhận trong phạm vi nckh; không tự suy diễn ảnh mờ

Không

Có

CLIENT CÓ MÃ

CLIENT CÓ MÃ — PNG / JPEG ≤5 MiB — scope = nckh

PNG / JPEG ≤5 MiB

scope = nckh

FIXTURE / THIẾT KẾ

FIXTURE / THIẾT KẾ — POST /api/v1/ocr — ImageInput Base64

POST /api/v1/ocr

ImageInput Base64

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Đọc được? — OcrResult.status

Đọc được?

OcrResult.status

FIXTURE / THIẾT KẾ

FIXTURE / THIẾT KẾ — UNAVAILABLE — text=""; urls=[]; ocr_confidence=null

UNAVAILABLE

text=""; urls=[]

ocr_confidence=null

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Người dùng rà soát / sửa — Văn bản và URL trích xuất; Chưa gửi /analyze

Người dùng rà soát / sửa

Văn bản và URL trích xuất

Chưa gửi /analyze

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Áp dụng nội dung đã sửa — Người dùng xác nhận

Áp dụng nội dung đã sửa

Người dùng xác nhận

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Gửi AnalysisRequest — Chỉ text / URL đã áp dụng

Gửi AnalysisRequest

Chỉ text / URL đã áp dụng

Không gửi phân tích tự động

Thay ảnh hoặc đổi Scope → hủy OCR cũ và bỏ bản trích chưa áp dụng.

CF08; AT19, AT21; CASE-07, CASE-10 — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-03**
Ảnh → bản trích → người dùng sửa/xác nhận → phân tích miền phù hợp. OCR không kiểm định ảnh; ocr_confidence không phải độ an toàn. Bản dẫn xuất không là xác nhận độc lập.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-04

Snapshot và vòng đời bất đồng bộ

Kết quả sớm, polling theo revision và bỏ phản hồi của lượt cũ

Có

Không

Snapshot hợp lệ

Hủy / đổi Scope

404 / hết TTL

CLIENT / THIẾT KẾ SERVER

CLIENT / THIẾT KẾ SERVER — POST /analyze → 202 — analysis_id + expires_at cố định

POST /analyze → 202

analysis_id + expires_at cố định

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Snapshot ban đầu — Kênh nhẹ có thể đã xong; Video có thể QUEUED/RUNNING

Snapshot ban đầu

Kênh nhẹ có thể đã xong

Video có thể QUEUED/RUNNING

CLIENT / THIẾT KẾ SERVER

CLIENT / THIẾT KẾ SERVER — done=true? —

done=true?

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Hiển thị snapshot cuối — Dừng polling

Hiển thị snapshot cuối

Dừng polling

CLIENT CÓ MÃ

CLIENT CÓ MÃ — GET sau 1 giây — Một request tại một thời điểm

GET sau 1 giây

Một request tại một thời điểm

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Cùng lượt, revision mới? — Mới → cập nhật nguyên khối; Cũ → bỏ, tiếp tục theo dõi

Cùng lượt, revision mới?

Mới → cập nhật nguyên khối

Cũ → bỏ, tiếp tục theo dõi

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Đổi Scope / hủy theo dõi — Abort client; xóa UI cũ; Bỏ phản hồi đến muộn

Đổi Scope / hủy theo dõi

Abort client; xóa UI cũ

Bỏ phản hồi đến muộn

CLIENT / THIẾT KẾ SERVER

CLIENT / THIẾT KẾ SERVER — Hết hạn / GET 404 — Dừng đọc, xóa snapshot; Server thu hồi dữ liệu

Hết hạn / GET 404

Dừng đọc, xóa snapshot

Server thu hồi dữ liệu

Hủy theo dõi không phải API hủy job.

TTL ≤10 phút từ tiếp nhận; GET không gia hạn.

Snapshot success có thể done=true ngay trong POST 202.

CF09; AT13–AT14, AT24 — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-04**
Snapshot có trạng thái tạm thời trong RAM, TTL tối đa 10 phút từ tiếp nhận. Polling không gia hạn; hủy theo dõi không tự hủy job server. Hết hạn phải thu hồi dữ liệu lượt.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-05

HTML: B3 hạ xuống B1

HTML thiếu hoặc lỗi không được coi là một trang an toàn

B0 / B1

B3

Có

Thiếu / lỗi

THIẾT KẾ SERVER

THIẾT KẾ SERVER — URL HTTP(S) hợp lệ — Không tự truy cập URL

URL HTTP(S) hợp lệ

Không tự truy cập URL

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Chọn chế độ — B0 / B1 / B3

Chọn chế độ

B0 / B1 / B3

THIẾT KẾ SERVER

THIẾT KẾ SERVER — B0 hoặc B1 — Chỉ dùng URL; Không dùng DOM để suy luận

B0 hoặc B1

Chỉ dùng URL

Không dùng DOM để suy luận

THIẾT KẾ SERVER

THIẾT KẾ SERVER — HTML dùng được? — Chỉ nhánh B3

HTML dùng được?

Chỉ nhánh B3

THIẾT KẾ SERVER

THIẾT KẾ SERVER — COMPLETED / B3 — URL + DOM tĩnh; SHAP khi lõi cung cấp

COMPLETED / B3

URL + DOM tĩnh

SHAP khi lõi cung cấp

THIẾT KẾ SERVER

THIẾT KẾ SERVER — DEGRADED / B1 — Giữ điểm từ URL; Báo chưa phân tích HTML

DEGRADED / B1

Giữ điểm từ URL

Báo chưa phân tích HTML

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Quy tắc hiển thị — Source chuẩn hóa LF; line bắt đầu từ 1; textContent; không dựng DOM

Quy tắc hiển thị

Source chuẩn hóa LF

line bắt đầu từ 1

textContent; không dựng DOM

Quá byte/body → 413; sai dữ liệu/Scope → 422. Không sửa HTML rồi giữ số dòng của bản cũ.

CF03–CF04; AT07–AT12; CASE-03, CASE-04, CASE-06, CASE-08 — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-05**
URL-only chưa đánh giá nội dung HTML. HTML tĩnh chưa phản ánh website động; không mở mạng, chạy script hoặc follow redirect. Hạ cấp không chứng minh an toàn.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-06

Video: hạ cấp theo luồng dùng được

Không gán nhãn bốn nhóm khi chỉ đánh giá được một mô thức

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Video MP4/MOV ≤30 MiB, ≤30 giây — Kiểm tra tệp và tách luồng

Video MP4/MOV ≤30 MiB, ≤30 giây

Kiểm tra tệp và tách luồng

FIXTURE / THIẾT KẾ

FIXTURE / THIẾT KẾ — Luồng dùng được? — Theo parser và mô hình

Luồng dùng được?

Theo parser và mô hình

FIXTURE / THIẾT KẾ

FIXTURE / THIẾT KẾ — AUDIO_VISUAL — Hình + tiếng đã đánh giá; audio = EVALUATED; Có thể có nhãn bốn nhóm

AUDIO_VISUAL

Hình + tiếng đã đánh giá

audio = EVALUATED

Có thể có nhãn bốn nhóm

FIXTURE / THIẾT KẾ

FIXTURE / THIẾT KẾ — VISUAL_ONLY — Chỉ hình; DEGRADED; audio = NOT_EVALUATED; forgery_category = null

VISUAL_ONLY

Chỉ hình; DEGRADED

audio = NOT_EVALUATED

forgery_category = null

FIXTURE / THIẾT KẾ

FIXTURE / THIẾT KẾ — AUDIO_ONLY — Chỉ tiếng; DEGRADED; audio = EVALUATED; forgery_category = null

AUDIO_ONLY

Chỉ tiếng; DEGRADED

audio = EVALUATED

forgery_category = null

FIXTURE / THIẾT KẾ

FIXTURE / THIẾT KẾ — ERROR / UNAVAILABLE — Không có luồng dùng được; score_type / score = null; Không sinh bằng chứng

ERROR / UNAVAILABLE

Không có luồng dùng được

score_type / score = null

Không sinh bằng chứng

Nén mờ → cảnh báo chất lượng riêng. Grad-CAM thể hiện vùng chú ý, không khẳng định chỉnh sửa.

CF05–CF06; AT15–AT17, AT22; CASE-01, CASE-05, CASE-09, CASE-11 — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-06**
Thiếu modality khác với modality âm tính. Chỉ dùng nhánh đã được bàn giao; một nhánh không có nhãn tổ hợp. Timeline/Grad-CAM không tự chứng minh temporal reasoning hoặc danh tính.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-07

Liên kết bằng chứng hai tầng

Một evidence_id kết nối lời giải thích với đúng vị trí hiện vật

Định vị

Tham chiếu

Cùng evidence_id

FIXTURE / THIẾT KẾ

FIXTURE / THIẾT KẾ — TẦNG 1 · Source — Text / HTML / video; source_id duy nhất

TẦNG 1 · Source

Text / HTML / video

source_id duy nhất

FIXTURE / THIẾT KẾ

FIXTURE / THIẾT KẾ — Evidence — evidence_id → source_id; loc trên chính Source đã hiển thị

Evidence

evidence_id → source_id

loc trên chính Source đã hiển thị

FIXTURE / THIẾT KẾ

FIXTURE / THIẾT KẾ — TẦNG 2 · Attribution — attribution_id; evidence_ids[] + limitation

TẦNG 2 · Attribution

attribution_id

evidence_ids[] + limitation

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Bấm đóng góp / dấu hiệu — Mở đúng nguồn, tô sáng đúng vị trí

Bấm đóng góp / dấu hiệu

Mở đúng nguồn, tô sáng đúng vị trí

CLIENT CÓ MÃ

CLIENT CÓ MÃ — Từ bằng chứng quay về đóng góp — P1: chỉ khi có neo hợp lệ hai phía

Từ bằng chứng quay về đóng góp

P1: chỉ khi có neo hợp lệ hai phía

Text: UTF-16 [start, end)

HTML: line từ 1, chuẩn hóa LF

Video: giây; VISUAL / AUDIO

P0 phải có giải thích/liên kết tối thiểu phục vụ H1. Không tạo đóng góp hoặc neo giả khi lõi không cung cấp.

CF07; AT18; CASE-04 — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-07**
Liên kết XAI tới locator là khả năng hiện tại được đặc tả. Liên kết nguồn/thực thể/tuyên bố và xử lý mâu thuẫn là mục tiêu chưa cam kết; không suy từ cùng lượt hay khác điểm giữa các miền.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-08

H1: so sánh cùng kết quả mô hình

Giao thức nghiên cứu cần được duyệt; bộ chọn A/B chỉ dùng diễn tập

THIẾT KẾ H1

THIẾT KẾ H1 — G0 → pilot → khóa G2 — Đồng ý tham gia, cỡ mẫu; Đáp án/rubric; phiên bản ca

G0 → pilot → khóa G2

Đồng ý tham gia, cỡ mẫu

Đáp án/rubric; phiên bản ca

THIẾT KẾ H1

THIẾT KẾ H1 — Phân bổ cân bằng AB / BA — Hai nhóm ca tương đương; Không lặp cùng ca cho một người

Phân bổ cân bằng AB / BA

Hai nhóm ca tương đương

Không lặp cùng ca cho một người

THIẾT KẾ H1

THIẾT KẾ H1 — Khóa snapshot và lựa chọn — Cùng điểm / trạng thái; Cùng cảnh báo chất lượng

Khóa snapshot và lựa chọn

Cùng điểm / trạng thái

Cùng cảnh báo chất lượng

THIẾT KẾ H1

THIẾT KẾ H1 — A · Chỉ kết quả — Ẩn bằng chứng và đóng góp; Giữ hành động/cách trả lời

A · Chỉ kết quả

Ẩn bằng chứng và đóng góp

Giữ hành động/cách trả lời

THIẾT KẾ H1

THIẾT KẾ H1 — B · Kết quả + giải thích — Bổ sung hai tầng giải thích; Liên kết tối thiểu tới bằng chứng

B · Kết quả + giải thích

Bổ sung hai tầng giải thích

Liên kết tối thiểu tới bằng chứng

THIẾT KẾ H1

THIẾT KẾ H1 — Thu lựa chọn xác minh đầu tiên — Biểu mẫu nghiên cứu riêng; mã giả danh

Thu lựa chọn xác minh đầu tiên

Khóa lựa chọn trước khi đo định vị

THIẾT KẾ H1

THIẾT KẾ H1 — Neutral viewer giống nhau ở A và B — Chọn bằng chứng cốt lõi → chấm ELA theo rubric

Neutral viewer giống nhau ở A và B

Chọn bằng chứng cốt lõi → chấm ELA theo rubric

Core Features — Phụ lục A.3; CF07; AT18; AT30 — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-08**
H1 được trình diễn trong Research Workspace riêng, tách khỏi Case/lịch sử người dùng. Khóa điều kiện A/B và quyết định trước khi mở neutral viewer ELA; nghiên cứu thật theo Core Features, Phụ lục A.3.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-09

Lỗi, thu hồi dữ liệu và mức bằng chứng

Phân biệt lỗi trước tiếp nhận, lỗi kênh và kết quả kiểm thử

Không

Có

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Request tới API — Kiểm tra trước khi nhận job

Request tới API

Kiểm tra trước khi nhận job

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Hợp lệ / còn chỗ? —

Hợp lệ / còn chỗ?

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Problem + no-store — 400: JSON / multipart lỗi; 413: quá dung lượng; 422: sai dữ liệu; 503: bận

Problem + no-store

400: JSON / multipart lỗi

413: quá dung lượng

422: sai dữ liệu; 503: bận

THIẾT KẾ SERVER

THIẾT KẾ SERVER — Tiếp nhận và chạy từng kênh — Kênh lỗi → ERROR/UNAVAILABLE; Kênh khác tiếp tục

Tiếp nhận và chạy từng kênh

Kênh lỗi → ERROR/UNAVAILABLE

Kênh khác tiếp tục

THIẾT KẾ SERVER

THIẾT KẾ SERVER — RAM tối đa 10 phút — Không gia hạn bằng GET; Hết hạn: dừng worker, xóa hiện vật

RAM tối đa 10 phút

Không gia hạn bằng GET

Hết hạn: dừng worker, xóa hiện vật

THIẾT KẾ SERVER

THIẾT KẾ SERVER — GET mã hết hạn → 404 — Không trả snapshot cũ

GET mã hết hạn → 404

Không trả snapshot cũ

Schema / UI / máy chủ fixture ≠ nghiệm thu mô hình. G3/G4 cần backend, media thật và minh chứng đo.

CF01, CF06, CF09; AT17, AT23–AT24; CASE-09, CASE-12 — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-09**
Sơ đồ/fixture/contract không là bằng chứng triển khai. Chiều sâu cần baseline, so sánh có/không thành phần, lỗi và chi phí; chất lượng mô hình/H1 chưa được nghiệm thu.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-10

Prototype giao diện · Trợ lý kiểm chứng

Mở phiên kiểm chứng

UI CÓ MÃ · PHẢN HỒI MÔ PHỎNG

Mở phiên kiểm chứng

Sidebar và phiên tạm

Giữ ngữ cảnh trong trang

Nhập nội dung / thêm tệp

UI CÓ MÃ · PHẢN HỒI MÔ PHỎNG

Nhập nội dung / thêm tệp

Composer hội thoại

Người dùng chủ động cung cấp

Rà soát bằng chứng

UI CÓ MÃ · PHẢN HỒI MÔ PHỎNG

Rà soát bằng chứng

Inspector xem nguồn / bản trích

Sửa và xác nhận khi cần

Tạo lượt phân tích

UI CÓ MÃ · PHẢN HỒI MÔ PHỎNG

Tạo lượt phân tích

Khóa nguồn và phiên bản mẫu

Phản hồi/tác vụ đều giả lập

Xem tiến trình và căn cứ

UI CÓ MÃ · PHẢN HỒI MÔ PHỎNG

Xem tiến trình và căn cứ

Cập nhật trong hội thoại

Giữ phần đã có khi tác vụ lỗi

Kiểm chứng có mục đích

UI CÓ MÃ · PHẢN HỒI MÔ PHỎNG

Kiểm chứng có mục đích

Hỏi thêm khi hữu ích; có bỏ qua

Không xác nhận chắc chắn lừa đảo

Hoàn tất phiên

UI CÓ MÃ · PHẢN HỒI MÔ PHỎNG

Hoàn tất phiên

Kết thúc không lưu

Hoặc chủ động lưu trên thiết bị

Không gian theo vai trò

MỤC TIÊU / UI MÔ PHỎNG

Không gian theo vai trò

Research / Knowledge / Ops

Luồng UI mục tiêu, chưa có dịch vụ

Lưu cục bộ là lựa chọn riêng;

không tự đồng bộ hoặc lưu tệp gốc.

Luồng UI của bản gốc người dùng chọn · không gọi backend, OCR hoặc LLM thật.

**Ranh giới hành vi · WF-10**
Prototype giữ giao diện Trợ lý kiểm chứng do người dùng chỉ định: hội thoại, composer, inspector, hoàn tất phiên và lưu cục bộ có lựa chọn. Các luồng mở rộng là mô phỏng UI; không suy thành backend đã triển khai.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-11

Mức bằng chứng và đóng góp theo Gate

Không suy hoàn thành từ sơ đồ hoặc phân công; chỉ ghi công khi có chứng cứ

Không

Có

SỔ MẪU / CHƯA QUA GATE

SỔ MẪU / CHƯA QUA GATE — Hiện vật bàn giao — Mã, checkpoint, manifest; Commit / log / báo cáo có người làm

Hiện vật bàn giao

Mã, checkpoint, manifest

Commit / log / báo cáo có người làm

SỔ MẪU / CHƯA QUA GATE

SỔ MẪU / CHƯA QUA GATE — Có đủ chứng cứ? — Theo từng khối / Gate

Có đủ chứng cứ?

Theo từng khối / Gate

SỔ MẪU / CHƯA QUA GATE

SỔ MẪU / CHƯA QUA GATE — Chưa có minh chứng — Không ghi “đã huấn luyện xong”; Không tự điền verified_contributors

Chưa có minh chứng

Không ghi “đã huấn luyện xong”

Không tự điền verified_contributors

SỔ MẪU / CHƯA QUA GATE

SỔ MẪU / CHƯA QUA GATE — Chốt snapshot trạng thái — Client / fixture / hợp đồng / P2; Người đề xuất ≠ người đã làm

Chốt snapshot trạng thái

Client / fixture / hợp đồng / P2

Người đề xuất ≠ người đã làm

SỔ MẪU / CHƯA QUA GATE

SỔ MẪU / CHƯA QUA GATE — Người rà soát Gate — Minh chứng + giới hạn + phiên bản

Người rà soát Gate

Minh chứng + giới hạn + phiên bản

SỔ MẪU / CHƯA QUA GATE

SỔ MẪU / CHƯA QUA GATE — Kết luận G1–G5 — PASS / FAIL / NOT_ASSESSED; Chưa có biên bản → NOT_ASSESSED

Kết luận G1–G5

PASS / FAIL / NOT_ASSESSED

Chưa có biên bản → NOT_ASSESSED

Trạng thái chỉ phản ánh hồ sơ được cung cấp, không kết luận nhóm chưa thực hiện công việc ngoài hồ sơ.

AT25; Implementation Status / Gate Evidence v0.9 — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-11**
Owner đề xuất không phải đóng góp đã xác nhận. Nhiệm vụ mỗi track theo kế hoạch dự án; phần chung và thay đổi cần owner, phụ thuộc và phê duyệt theo PID.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-12

Adaptive Verification [P2]

Tối đa hai câu hỏi; xếp cảnh báo ngữ cảnh chưa xác minh, không sửa điểm lõi

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — MFI thiếu ngữ cảnh — ABSTAINED / DEGRADED; Hoặc chưa rõ nguồn gửi

MFI thiếu ngữ cảnh

ABSTAINED / DEGRADED

Hoặc chưa rõ nguồn gửi

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Hỏi tối đa 1–2 câu — Nguồn riêng/nhóm kín + hứa bao lỗ?; Có yêu cầu cài app ngoài kho?

Hỏi tối đa 1–2 câu

Nguồn riêng/nhóm kín + hứa bao lỗ?

Có yêu cầu cài app ngoài kho?

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Trả lời? — YES / NO; UNKNOWN / SKIPPED

Trả lời?

YES / NO

UNKNOWN / SKIPPED

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — FactObservation — provenance = user_reported; verification_status = UNVERIFIED

FactObservation

provenance = user_reported

verification_status = UNVERIFIED

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Xếp cảnh báo ngữ cảnh / việc cần làm — YES → cờ chưa xác minh và việc liên quan; UNKNOWN/bỏ qua → thu thêm ngữ cảnh

Xếp cảnh báo ngữ cảnh / việc cần làm

YES → cờ chưa xác minh và việc liên quan

UNKNOWN/bỏ qua → thu thêm ngữ cảnh

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Giữ nguyên ba lõi — Không đổi channels / score / triage; NO không đồng nghĩa an toàn

Giữ nguyên ba lõi

Không đổi channels / score / triage

NO không đồng nghĩa an toàn

Diễn tập cục bộ; chưa có endpoint P2. Lượt mới phải bỏ lời khai cũ; tắt/cố định P2 khi thu H1.

CF11; AT26; CASE-14; FactObservation / ContextReview đề xuất — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-12**
Lời khai user_reported/UNVERIFIED chỉ ưu tiên việc xác minh, không sửa điểm/triage và không thành ground truth. Chỉ là diễn tập P2, không có dịch vụ mới.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-13

LLM 0–1 lần thử và fallback [P2]

Prototype gọi LLM thật 0 lần; đây là thiết kế thực thi trên server và diễn tập chính sách

Không

Có

Có

Hết quota

Hợp lệ

Sai / timeout / lỗi

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Tổng hợp đa kênh — Chỉ cân nhắc khi được duyệt bật

Tổng hợp đa kênh

Chỉ cân nhắc khi được duyệt bật

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Bật LLM? — Mặc định tắt

Bật LLM?

Mặc định tắt

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Template tĩnh — Mặc định tắt = 0 call; Fallback không gọi thêm provider; Không sửa kết quả ba lõi

Template tĩnh

Mặc định tắt = 0 call

Fallback không gọi thêm provider

Không sửa kết quả ba lõi

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Còn ngân sách? — 1 lần thử / analysis_id

Còn ngân sách?

1 lần thử / analysis_id

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Đặt chỗ nguyên tử / idempotency — Gọi provider tối đa 1 lần thử; Tính cả timeout/lỗi; không retry; UI dùng provider giả; LLM thật 0 call

Đặt chỗ nguyên tử / idempotency

Gọi provider tối đa 1 lần thử

Tính cả timeout/lỗi; không retry

UI dùng provider giả; LLM thật 0 call

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Kiểm draft và evidence IDs — Chỉ template whitelist; không câu tự do; Sai / timeout / circuit → fallback

Kiểm draft và evidence IDs

Chỉ template whitelist; không câu tự do

Sai / timeout / circuit → fallback

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Renderer câu đã duyệt — Revision đổi → fallback ngữ cảnh mới; Giới hạn không bảo đảm zero lỗi

Renderer câu đã duyệt

Revision đổi → fallback ngữ cảnh mới

Giới hạn không bảo đảm zero lỗi

Log mã lỗi/phiên bản/số lần thử, không log hiện vật. Ngân sách server chưa được chứng minh bởi UI mock.

CF12; AT27; CASE-15; Error Catalog / AdviceDraft — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-13**
LLM thật mặc định 0 call. Diễn tập provider giả không chứng minh giới hạn server; không tạo nguồn, điểm hoặc kết luận mới. H1 không bật thêm can thiệp này.

**Nhãn trong sơ đồ nguồn**

MFI-01 v0.9 / WF-14

Feedback → duyệt release → rollback [P2]

Phản hồi chưa phải nhãn; không tự nhiễm bẩn train/test hoặc danh sách SEC/IAPD

Không đạt

Đạt

Duyệt

Sự cố / cần thu hồi

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Opt-in xuất phiếu — Không mặc định thu/lưu; Metadata-only; không raw data

Opt-in xuất phiếu

Không mặc định thu/lưu

Metadata-only; không raw data

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Cách ly phản hồi — QUARANTINED_UNREVIEWED; Chưa là ground truth

Cách ly phản hồi

QUARANTINED_UNREVIEWED

Chưa là ground truth

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Review người thật — Nhãn / nguồn / quyền; Leakage / poisoning

Review người thật

Nhãn / nguồn / quyền

Leakage / poisoning

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Không đủ bằng chứng — Giữ cách ly / từ chối; Không đưa vào train/test

Không đủ bằng chứng

Giữ cách ly / từ chối

Không đưa vào train/test

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Candidate có manifest — Nguồn chính thức, checksum, diff; Tách holdout/test khóa độc lập

Candidate có manifest

Nguồn chính thức, checksum, diff

Tách holdout/test khóa độc lập

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Người duyệt khác người chuẩn bị — Version, quyền dữ liệu, minh chứng; Chưa duyệt → không phát hành

Người duyệt khác người chuẩn bị

Version, quyền dữ liệu, minh chứng

Chưa duyệt → không phát hành

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Phát hành nguyên tử — Lưu version đã biết tốt; Theo dõi lỗi theo release

Phát hành nguyên tử

Lưu version đã biết tốt

Theo dõi lỗi theo release

P2 DEMO / ĐỀ XUẤT

P2 DEMO / ĐỀ XUẤT — Rollback bản đã biết tốt — Kiểm checksum → đổi active version; Xóa cache liên quan → smoke test; Ghi lý do / người duyệt / phiên bản

Rollback bản đã biết tốt

Kiểm checksum → đổi active version

Xóa cache liên quan → smoke test

Ghi lý do / người duyệt / phiên bản

Snapshot cũ giữ nguyên release đã dùng. NOT_FOUND trong danh sách không chứng minh lừa đảo hay không được cấp phép.

CF13; AT29; CASE-17; Human-approved Release + Rollback — Sơ đồ yêu cầu; chưa phải kết quả thực nghiệm.

CLIENT = có mã UI; FIXTURE / TK / P2 ≠ backend đã nghiệm thu

**Ranh giới hành vi · WF-14**
Feedback là nghi vấn opt-in; cách ly và người duyệt độc lập trước release. Không tự huấn luyện, không đưa test khóa vào chọn mô hình; chưa có pipeline thật.

Chọn một khối trên sơ đồ để xem chi tiết.

### Tám tình huống và ranh giới luồng

Tình huống theo Core Features §4.1 IR01 · Chỉ textIR02 · Chỉ URLIR03 · Chỉ videoIR04 · Text + URLIR05 · Video + nội dung đầu tưIR06 · Kết quả khác biệt / bằng chứng mâu thuẫnIR07 · Ảnh và text/URL trích xuất trùngIR08 · Ngoài capability / audio hoặc document độc lập

Mở sơ đồ liên quan

MỤC TIÊU CHƯA CAM KẾT · KHÔNG CHẠY SUY LUẬN

#### Liên kết bằng chứng và hỗ trợ xác minh

Nguồn và bản dẫn xuất
Giữ provenance; tránh đếm trùng

→

Đối tượng / tuyên bố
Có căn cứ định vị, cùng phạm vi

→

Quan hệ có trạng thái
Hỗ trợ / đối lập / chưa xác minh

→

Việc cần kiểm chứng
Giữ nguyên kết quả từng core

Cùng lượt không chứng minh cùng thực thể. Khác miền đánh giá chưa phải mâu thuẫn; deepfake không xác nhận lời mời đầu tư là lừa đảo.

In cả 14 sơ đồ / lưu PDFTải SVG sơ đồ đang xemIn / lưu PDF
