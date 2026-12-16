# Quyết định thống nhất thiết kế ENG01 và MFI-01

Mã: ADD-01; Phiên bản: 1.0; Ngày: 13/12/2026.

Baseline đặc tả bổ sung theo yêu cầu chủ dự án. Chưa xác nhận triển khai hoặc nghiệm thu. Policy triển khai đề xuất: eng01-policy-1.0; adapter: eng01-mfi-adapter-1.0.

## 1. Mục đích và thứ tự áp dụng

ENG01 là thiết kế chính cho ENG01 của Phụ trách ENG01. MFI-01 cung cấp bối cảnh tích hợp MFI. Kế hoạch dự án ENG01 giám sát mục tiêu, phạm vi và tiến độ; bộ bổ sung không tự mở rộng sang OCR, mô hình thị giác hoặc thu thập mạng xã hội cho ENG01.

Với những điểm được nêu rõ trong tài liệu này, dùng ADD-01 cùng ADD-02 và ADD-03 thay cho các mô tả khác nhau trong bộ gốc. Các phần khác tiếp tục theo tài liệu gốc. Nếu phát hiện xung đột mới ngoài bảng ở mục 2, ghi issue và quyết định bổ sung theo phiên bản; không tự coi toàn bộ tài liệu gốc đã bị thay thế.

Đây là quyết định thiết kế để triển khai nhất quán. Các ngưỡng hiện tại là baseline; chỉ được thay bằng phiên bản mới sau khi lựa chọn trên validation. Không diễn giải ngưỡng, số liệu hoặc cam kết trong đặc tả thành kết quả đã đo.

## 2. Bảng thay thế có giới hạn

| Mã | Nội dung cần thống nhất và nơi đối chiếu | Quyết định áp dụng |
| --- | --- | --- |
| D01 | ENG01 Protocol §5 dùng EngineResponse; MFI Architecture, OpenAPI dùng AnalysisChannel | Giữ hai hợp đồng riêng; bắt buộc adapter theo ADD-02. Tuyên bố plug-and-play chỉ có nghĩa tích hợp qua adapter đã kiểm thử. |
| D02 | ENG01 PRD FR-04, Protocol và MFI AnalysisChannel khác cách trả ABSTAINED | Nội bộ có thể giữ điểm kỹ thuật hợp lệ và trace; đầu ra MFI phải null các trường điểm/ưu tiên và rỗng evidence/attributions theo schema. P2=null khi ABSTAINED. |
| D03 | ENG01 PRD/Architecture/Explorer/Prototype khác điều kiện cổng và ưu tiên luật | Dùng thứ tự xử lý và bảng quyết định tại mục 4. Prototype cũ không quyết định logic sản xuất. |
| D04 | ENG01 gọi phiếu KN/LLM là XAI tầng 2; MFI gọi attribution là tầng 2 | Tách bằng chứng, attribution và báo cáo diễn giải theo mục 6; ánh xạ theo loại dữ liệu, không theo số tầng. |
| D05 | PID ENG01 và Explorer có thứ tự M1–M4 khác nhau | M1=STAT, M2=ENC, M3=RULE, M4=HYBRID. Dùng mã đầy đủ khi lưu kết quả. |
| D06 | MFI Word và HTML còn nhãn P2 cho Agent/KN-First | Agent V2 tập trung, KN-First và duyệt candidate thuộc cam kết thiết kế v0.9; feedback opt-in là mở rộng P2. Nhãn cam kết không xác nhận hoàn thành. |
| D07 | ENG01 và MFI có ngân sách LLM, timeout, phạm vi phiên khác nhau | 0–1 lần thử cho một lượt phân tích gốc; tích hợp chỉ ORC-02 được gọi. Timeout cấu hình theo chế độ, không retry ngầm. |
| D08 | 16.202 bản ghi, 838 mẫu, Macro-F1 và độ trễ hiển thị | Giữ là tuyên bố cần minh chứng đến khi đủ manifest/log/artifact theo ADD-03. Không tự sửa hoặc hợp thức hóa số liệu cũ. |
| D09 | PostgreSQL và mô tả RAM TTL xen kẽ trong MFI | Phân biệt dữ liệu lưu bền có kiểm soát với hiện vật/snapshot có TTL theo mục 8; không áp dụng TTL cho mọi bảng hoặc lưu raw mặc định. |

## 3. Phạm vi và trách nhiệm

ENG01: ENG01 chạy độc lập với văn bản, URL hoặc cả hai; có lõi phân tích, cơ chế chưa đủ căn cứ, bằng chứng, giải thích và báo cáo thực nghiệm. Lộ trình core trước, hybrid sau vẫn giữ; deep encoder chưa đạt không được làm mất khả năng chạy bản core có đánh giá riêng.

MFI: MFI-01 điều phối ENG01/02/03, OCR đã được người dùng rà soát, Agent tập trung, KN-First và giao diện chung. ENG01 không phải xây lại engine phishing hoặc deepfake. Cùng URL được hai engine đánh giá ở hai miền khác nhau không tự tạo mâu thuẫn hay bằng chứng độc lập.

| Lớp | Trách nhiệm thiết kế | Giới hạn |
| --- | --- | --- |
| ENG01 | Trích tín hiệu, tính và lưu P1; quyết định trạng thái; cung cấp bằng chứng, câu hỏi và chính sách P2 | Không nhận điểm từ LLM; không tự sửa P1 sau hỏi đáp. |
| Adapter ENG01–MFI | Chuyển schema, source/locator, trạng thái, priority; giữ metadata nội bộ | Không hiệu chỉnh hoặc hợp nhất điểm lần nữa. |
| ORC-01 | Định tuyến, snapshot, khử trùng câu hỏi/nguồn; điều phối xác minh | Không cộng/trung bình điểm ba engine; không cộng delta hai lần. |
| ORC-02 | Giải thích liên kênh theo KN-First, ngân sách LLM và nguồn cho phép | Không tạo điểm hoặc sửa triage lõi. |
| Người triển khai/người rà soát | Bàn giao minh chứng theo phần được phân công thực tế | Chưa có chứng cứ thì không tự ghi người đóng góp đã xác nhận. |

## 4. Quy tắc quyết định ENG01 duy nhất

### 4.1. Đầu vào và cổng đủ thông tin

Đầu vào hợp lệ phải có text không trắng hoặc URL hợp lệ. URL độc lập được phép. Không có cả hai: lỗi kiểm tra đầu vào, không tạo kết quả ABSTAINED. Giới hạn đầu vào chung của tích hợp ENG01 là text tối đa 10.000 Unicode code point và URL tối đa 2.048 code point; đây là phần giao an toàn giữa ENG01 và MFI. Nếu MFI nhận text 10.001–12.000 ký tự, adapter phải từ chối tuyến ENG01 rõ ràng, không cắt ngầm. ADD-02 quy định cách báo lỗi theo thời điểm tiếp nhận.

Tạo bản normalized_text để đếm và suy luận: Unicode NFC, trim, gộp khoảng trắng. word_count là số token tách bằng khoảng trắng sau chuẩn hóa; đây là quy ước đếm kỹ thuật, không phải bộ tách từ ngôn ngữ học. char_count đếm Unicode code point, gồm khoảng trắng bên trong. Văn bản gốc và ánh xạ vị trí phải được giữ để dựng bằng chứng.

has_url=true khi URL được kiểm tra cú pháp có trong trường URL riêng hoặc được trích từ text. Không truy cập mạng để xác định cờ này. has_fin_rule=true khi có ít nhất một FIN_R01–R05 kích hoạt hợp lệ theo ngữ cảnh. has_high_rule=true khi có ít nhất một luật FIN/URL mức HIGH hợp lệ.

Cổng 1 kích hoạt khi: (word_count < 15 OR char_count < 75) AND NOT has_url AND NOT has_fin_rule. Kết quả: ABSTAINED, reason=INSUFFICIENT_CONTEXT. URL nhúng trong text cũng miễn điều kiện thiếu URL; không chỉ kiểm tra ô URL riêng.

Nếu Cổng 1 kích hoạt trước suy luận, p_cal có thể là null. Không gán 0,50 như một xác suất đo được. Nếu kiến trúc đã tính được p_cal hợp lệ, chỉ giữ trong trace nội bộ có phân quyền và mô tả rõ chưa phát hành kết luận.

### 4.2. Chấm điểm, cổng bất định và nhãn

Chỉ phát hành score_type=calibrated_probability khi có model/calibrator thực, đúng phiên bản và đúng phạm vi dữ liệu đã đánh giá. Khi suy luận không thực hiện được do lỗi hoặc thiếu artifact, trả ERROR/UNAVAILABLE theo hợp đồng; không dùng ABSTAINED để che lỗi kỹ thuật và không thay bằng điểm fixture.

Sau khi có p_cal trong [0,1], Cổng 2 kích hoạt khi 0,42 ≤ p_cal ≤ 0,58 AND NOT has_high_rule. Kết quả: ABSTAINED, reason=MODEL_UNCERTAINTY. MEDIUM không tự miễn Cổng 2.

| Điều kiện, theo thứ tự | decision_status | decision_reason |
| --- | --- | --- |
| Cổng 1 đúng | ABSTAINED | INSUFFICIENT_CONTEXT |
| Lỗi suy luận/artifact khi cần tính điểm | Không có quyết định hợp lệ | MODEL_UNAVAILABLE hoặc MODEL_EXECUTION_ERROR |
| Cổng 2 đúng | ABSTAINED | MODEL_UNCERTAINTY |
| p_cal ≥ 0,80 | HIGH_RISK | SCORE_HIGH |
| p_cal < 0,80 và has_high_rule | WARNING | HIGH_RULE_REVIEW |
| 0,58 < p_cal < 0,80, không HIGH | WARNING | SCORE_WARNING |
| p_cal < 0,42, không HIGH | SAFE | SCORE_LOW |

Đây là lựa chọn thiết kế mới để khép kín mọi giá trị liên tục, kể cả 0,581 hoặc 0,795. HIGH ở luật là mức nghiêm trọng của dấu hiệu, không tự đồng nghĩa nhãn HIGH_RISK. Luật HIGH miễn Cổng 2 và đặt sàn nhãn WARNING; không nâng số p_cal lên 0,86 hay ép tối thiểu 0,80. Sự khác biệt giữa điểm mô hình và luật được hiển thị để rà soát và phân tích lỗi.

Luật MEDIUM không ép nhãn WARNING. Điểm thấp không có nghĩa tổ chức hợp pháp; SAFE được trình bày cho người dùng là “Chưa phát hiện đủ dấu hiệu rủi ro cao trong nội dung đã cung cấp”. Các quyết định trên thay cho các mô tả auto-HIGH/auto-WARNING trong UI và phép nâng điểm của prototype cũ.

### 4.3. Điều kiện sử dụng luật

FIN_R* phải xét phủ định, trích dẫn cảnh báo, thông báo giáo dục và chủ thể phát ngôn. Không kích hoạt chỉ vì văn bản chứa từ “lợi nhuận”, “bao lỗ” hoặc số tài khoản. FIN_R01 cần gắn tỷ lệ với kỳ hạn và quan hệ cam kết. Bảng ngưỡng, biến thể và tiêu chí ngữ cảnh phải được version hóa, lựa chọn trên validation; bộ này không tự đặt một mức lợi nhuận thành căn cứ kết luận lừa đảo.

URL_R01 cần danh sách tên miền chính thức có nguồn và phiên bản cùng phương pháp so khớp; substring thương hiệu đơn thuần không đủ. URL_R02 cần TLD và ngữ cảnh tài chính theo định nghĩa luật. TLD, tên miền rút gọn hoặc việc không tìm thấy trong danh sách không tự chứng minh lừa đảo. Luật chưa được cấu hình/đánh giá đầy đủ phải được đánh dấu chưa sẵn sàng, không được coi như một detector đã nghiệm thu.

## 5. P1, ABSTAINED và P2 Shadow

P1 là kết quả kỹ thuật của một lượt phân tích với input/model/calibrator/policy đã khóa. P1 gồm điểm khi hợp lệ, trạng thái, lý do và trace. Thay model, policy hoặc nội dung đầu vào tạo một lượt mới; không sửa lịch sử P1 cũ.

ABSTAINED là trạng thái từ chối đưa ra kết luận. Nội bộ có thể lưu điểm và bằng chứng phục vụ audit; đầu ra AnalysisChannel của MFI phải tuân thủ null/rỗng như ADD-02. Không dùng điểm nội bộ này để xếp triage hoặc tạo P2 số.

Agent được đề nghị khi P1 là ABSTAINED hoặc có điểm hợp lệ 0,35 ≤ p_cal < 0,85. Đây là điều kiện xem xét; chỉ hỏi khi có câu hỏi phù hợp, không trùng dữ kiện đã có, tối đa 3 câu. Không bắt buộc mọi lượt trong khoảng này phải hỏi đủ 3 câu.

Với P1 có điểm và không ABSTAINED: P2_shadow = min(1, max(P1_score, P1_score + tổng delta của các fact khác nhau)). Giữ trọng số CTX_R01–R07 của ENG01 Protocol dưới ctx_policy_version riêng. YES/NO/UNKNOWN/SKIPPED phải có bảng ánh xạ; UNKNOWN/SKIPPED không cộng điểm. CTX_R05 chỉ giảm tổng delta khi có xác minh nguồn chính thức được ghi nhận; lời khai “đã kiểm tra” tự nó chưa đủ cho delta âm. P2 không thấp hơn P1.

P2 là chỉ số ngữ cảnh theo luật, không phải xác suất đã hiệu chỉnh. Không xuất P2 với score_type=calibrated_probability, không ghi đè p1_assessment, không tự sửa triage lõi. Với ABSTAINED: P2=null; chỉ bổ sung việc cần xác minh. Cùng một fact lặp lại không cộng thêm; thay đáp án phải tính lại từ tập fact hiện tại, không cộng dồn lịch sử.

| Luật ngữ cảnh | Điều kiện fact được ghi nhận | Delta baseline |
| --- | --- | --- |
| CTX_R01 | Có lời mời từ nhóm kín/tài khoản lạ | +0,10 |
| CTX_R02 | Có hứa bảo đảm/bao lỗ/lợi nhuận cố định ngoài hợp đồng | +0,15 |
| CTX_R03 | Có yêu cầu cài ứng dụng ngoài kho chính thức | +0,18 |
| CTX_R04 | Có thúc ép nạp tiền gấp | +0,12 |
| CTX_R05 | Chưa kiểm tra giấy phép: fact trả lời NO cho câu hỏi đã kiểm tra chưa | +0,05 |
| CTX_R05 | Đã xác minh chính thức và có dấu vết kiểm chứng đủ điều kiện | −0,05, vẫn giữ sàn P2 ≥ P1 |
| CTX_R06 | Có yêu cầu chuyển vào tài khoản cá nhân/bên thứ ba | +0,18 |
| CTX_R07 | Có yêu cầu nộp thêm phí/thuế trước khi rút vốn | +0,20 |

Các fact còn lại không thỏa điều kiện ở bảng nhận delta=0. Với CTX_R05, YES do người dùng tự khai nhưng chưa có kiểm chứng nhận delta=0; không tự coi là đã xác minh. Không dùng cùng một observation để cộng hai lần cho một fact_id. Các trọng số kế thừa này là heuristic cần đánh giá, không phải hệ số suy ra từ dữ liệu hoặc xác suất điều kiện.

## 6. Thống nhất cách gọi XAI

| Thành phần chuẩn | Nội dung | ENG01 gốc | MFI gốc |
| --- | --- | --- | --- |
| Evidence | Đoạn văn/URL hoặc dấu hiệu quan sát có source_id và locator | xai_tier1.evidence_spans | evidence[] |
| Model attribution | Đóng góp mô hình, phương pháp, giới hạn và liên kết evidence hợp lệ | xai_tier1.feature_contributions nếu thực sự được tính | attributions[] / “tầng 2” |
| Grounded explanation | Diễn giải theo mẫu KN/LLM, dẫn chứng, checklist | xai_tier2 / phiếu 4 mục | Giải thích ORC-02, tách khỏi attribution |
| Reference | Khuyến cáo/tiền lệ có nguồn, phiên bản, locator đã kiểm tra | retrieved_precedents | Ngữ cảnh tham chiếu nội bộ ORC-02 |

Không đổi tên trường wire cũ trong lần bổ sung này. Dùng tên chuẩn trên trong code adapter, báo cáo và nghiệm thu để tránh nhầm “tầng 2”. Trọng số fusion cấu hình không phải đóng góp thực tế của từng mẫu; nếu chưa có phương pháp attribution thì để rỗng và nêu giới hạn. Biểu đồ bốn trục chỉ hiển thị các đại lượng đã có định nghĩa và cách đo, không tự tạo phần trăm minh họa.

Giải thích phải khớp bằng chứng của đúng lượt. Mã nguồn trích dẫn nằm trong whitelist là điều kiện cần; còn phải kiểm tra nội dung nguồn thực sự hỗ trợ phát biểu. Top-3 là tối đa 3, không ép đủ 3 hoặc tự bù nguồn khi không tìm thấy kết quả liên quan.

## 7. KN-First, LLM và phạm vi phiên

Đơn vị ngân sách là một lượt phân tích gốc: request_id ở ENG01 độc lập; analysis_id ở MFI-01. Khi người dùng hỏi bổ sung hoặc revision đổi trong cùng lượt, ngân sách không được đặt lại. Một lượt mới phải gắn đầu vào/version mới và quan hệ với lượt trước.

ENG01: KN HIT dùng mẫu được duyệt phù hợp với bằng chứng, 0 LLM; KN MISS và include_explanation=true, không ABSTAINED thì tối đa 1 lần thử. MFI: mọi engine nhận include_explanation=false qua adapter; chỉ ORC-02 có quyền đặt chỗ 1 lần thử chung. Verify, polling, retry HTTP và đổi góc nhìn không tạo lần thử mới. Tính cả timeout/lỗi/hủy vào ngân sách đã dùng.

Giữ ENG01 standalone timeout tối đa 3 giây theo PRD. ORC-02 dùng timeout cấu hình riêng, giá trị 1 giây trong MFI là đề xuất, chưa phải kết quả đạt được. Các mục tiêu P95 <300 ms, <1,8 s hoặc ≤1,5/5 s chỉ được nghiệm thu khi công bố rõ điểm bắt đầu/kết thúc, phần cứng, tải và timeout. Không cộng/trộn các mục tiêu của chế độ khác nhau.

ABSTAINED dùng guidance xác định, không gọi LLM. KN MISS nhưng không có nguồn đủ hỗ trợ thì dùng fallback; không tạo trích dẫn. Candidate tri thức được khử PII, giữ PENDING_REVIEW, chỉ publish sau người duyệt; feedback opt-in thuộc P2 riêng, chưa phải nhãn học máy. Không tự huấn luyện từ phiên sử dụng.

## 8. Lưu trữ và TTL

PostgreSQL giữ metadata tối thiểu, phiên bản, P1/P2, log vận hành, knowledge_base/question_bank và candidate đã được khử dữ liệu nhạy cảm theo chính sách giữ dữ liệu. Chính sách này cần được cấu hình và nghiệm thu; bộ bổ sung không tự đặt thời hạn lưu lâu dài cho dữ liệu cá nhân.

Hiện vật thô và snapshot phục vụ lượt phân tích có TTL tối đa 10 phút từ tiếp nhận, GET không gia hạn. Không mặc định lưu raw text, URL đầy đủ, HTML, ảnh/video hoặc evidence chứa PII vào PostgreSQL lâu dài. Trace cần lưu lâu hơn phải được khử định danh và có mục đích/quyền lưu rõ ràng; không thể gọi là metadata nếu còn chứa nguyên nội dung nhạy cảm.

TTL phải bao phủ cache, worker, tệp tạm và bản sao trung gian. Không dùng câu chữ “RAM TTL” để khẳng định đã xóa bản sao trên đĩa/log. Hủy theo dõi chỉ dừng client; worker vẫn chịu TTL và cơ chế dừng phía server. Kho tri thức và candidate đã duyệt không bị xóa theo TTL của lượt phân tích.

## 9. Mã thực nghiệm và trạng thái số liệu

| Mã cố định | Cấu hình | Quy tắc báo cáo |
| --- | --- | --- |
| M1_STAT | TF-IDF + Logistic Regression | Baseline thống kê; cấu hình n-gram ghi trong manifest. |
| M2_ENC | Deep encoder được lựa chọn và đánh giá | Ghi chính xác checkpoint; PhoBERT và BGE-M3 không được xem là cùng một cấu hình. |
| M3_RULE | FIN/URL deterministic rules | Điểm heuristic không tự là xác suất; Brier/ECE chỉ so sánh nếu có nhánh hiệu chỉnh hợp lệ riêng. |
| M4_HYBRID | Kết hợp nhánh thực sự được triển khai + calibrator | Ghi rõ thành phần; thiếu ENC thì đặt tên biến thể M4_CORE, không báo như M4 đầy đủ. |

Mỗi kết quả ghi model_version, policy_version, data/split/calibration manifest, seed, lệnh chạy và artifact hash. Đánh giá trên cùng tập đủ tín hiệu khi so sánh và báo cáo coverage; không so hai mô hình trên hai tập khác nhau rồi kết luận tăng chất lượng.

16.202 là số lượng được nêu trong PID ENG01; 838 và Macro-F1=0,706 là tuyên bố hiển thị trong UI/prototype. Chưa có manifest/log trong bộ được đọc để kiểm chứng các con số đó. Gắn trạng thái CLAIM_REQUIRES_EVIDENCE, không khẳng định chúng sai hoặc đã xác thực. M2–M4, đường cong, latency và khoảng heuristic trong prototype tiếp tục là mục tiêu/fixture cho tới khi có minh chứng.

## 10. Nguồn đối chiếu và quản lý thay đổi

Nguồn nội bộ: ENG01_01_PRD_v3.0.docx (FR/NFR); ENG01_02_PID_v3.0.docx (sprint và thực nghiệm); ENG01_03_Core_Features_and_Protocol_v3.0.docx (§1–5); ENG01_04_Architecture_v3.0.html; ENG01_04_Architecture_Explorer_v3.0.html (module gate/mlops); ENG01_05_UI_Workflow_v3.0.html; ENG01_Prototype_Workbench_v3.0.html.

Nguồn tích hợp: MFI_01_PRD_v0.9.docx; MFI_02_PID_v0.9.docx; MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html (Contract/API, OpenAPI nhúng, registry); MFI_05_UI_Workflow_v0.9.html; MFI_06_Prototype_v0.9.html. Kế hoạch dự án ENG01 được dùng đối chiếu mục tiêu/phạm vi, không làm hợp đồng API.

Các đường dẫn và SHA-256 cụ thể nằm trong SOURCE_MANIFEST.json. Locator ở đây là tên mục/module, không phải số trang Word được suy đoán. Không xác nhận đã đọc các tài liệu ngoài bộ này chỉ vì tài liệu gốc có trích dẫn chúng.

Thay đổi sau v1.0 ghi change_id, lý do, rule/schema chịu tác động, cách chuyển phiên bản, ca kiểm thử và bằng chứng. Đổi ngưỡng phải tăng policy_version; đổi mô hình/calibrator tăng model/calibration version; đổi ánh xạ tăng adapter_version. Không cần viết lại toàn bộ bộ gốc để áp dụng các thay đổi cục bộ đó.
