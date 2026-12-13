# Hợp đồng adapter ENG01 sang MFI-01

Mã: ADD-02; Phiên bản: 1.0; Ngày: 13/12/2026.

Đặc tả triển khai, chưa phải dịch vụ đã nghiệm thu. Áp dụng cùng ADD-01; các ví dụ là fixture tổng hợp. Adapter_version=eng01-mfi-adapter-1.0.

## 1. Ranh giới hợp đồng

ENG01 giữ EngineResponse của Protocol v3.0 cho backend và Workbench độc lập. MFI-01 giữ AnalysisChannel/AnalysisSnapshot của OpenAPI nhúng trong MFI_04_Architecture_v0.9.html. Hai schema khác nhau; adapter chịu trách nhiệm chuyển đổi. Không đổi cả hai bộ tài liệu để ép chúng thành một đối tượng.

Trong backend MFI, lớp service adapter gọi client ENG01 với include_explanation=false, giữ EngineResponse nội bộ, rồi phát hành AnalysisChannel đúng schema. API trực tiếp của MFI /api/v1/scam/analyze nhận DirectScamRequest của MFI và trả AnalysisChannel. Nó không phải cùng một wire contract với endpoint ENG01 có cùng đường dẫn.

Khi hai ứng dụng cùng dùng /api/v1/scam/analyze, phân biệt bằng service/base URL hoặc mount gateway. Không đăng ký hai handler khác schema trên cùng method/path ở một ứng dụng và không yêu cầu client tự đoán loại response. Ví dụ topology: service ENG01 riêng và service MFI riêng; địa chỉ/port do cấu hình triển khai quyết định, không hard-code theo tài liệu này.

Không bổ sung endpoint hoặc trường lạ vào AnalysisChannel trong lần này. Các endpoint /api/v1/verify/start, /verify/answer và /explanations của MFI tiếp tục theo contract v0.9 đã nhúng; cần triển khai và kiểm thử riêng.

## 2. Yêu cầu đầu vào

| Từ MFI | Gửi vào client ENG01 | Quy tắc |
| --- | --- | --- |
| scope=eng01 hoặc nckh ở DirectScamRequest | Không dùng làm đặc trưng | MFI kiểm tra scope; scope chỉ điều phối. |
| text | text, giữ bản gốc | Có thể bỏ nếu có URL; không cắt hoặc viết lại nội dung ngầm. |
| url | url đã kiểm tra cú pháp | HTTP(S), tối đa 2.048 code point; URL độc lập được phép. |
| source_provenance ở envelope NCKH | Metadata nội bộ của adapter | Không gửi vào vector đặc trưng hoặc request trực tiếp nếu ENG01 không hỗ trợ. |
| Cấu hình do server quản lý | include_explanation=false | Không để người dùng bật LLM ENG01 từ luồng NCKH. |

Text tuyến ENG01 tối đa 10.000 code point. Nếu vượt ở bước kiểm tra trước tiếp nhận lượt MFI, trả 422 cho request không phù hợp tuyến; không âm thầm bỏ text. Nếu lượt đa kênh đã tiếp nhận và phát hiện lỗi cục bộ sau đó, kênh ENG01 trả ERROR với reason rõ ràng, các kênh hợp lệ vẫn tiếp tục. Không trả lỗi toàn lượt chỉ vì lỗi một kênh sau khi đã nhận job.

analysis_id do MFI quản lý; request_id do ENG01 quản lý. Lưu ánh xạ analysis_id → request_id, scope, source mapping, revision, engine/model/policy/calibration version và adapter_version. Không giả định hai ID trùng nhau. Retry phải dùng idempotency ở tầng điều phối; không tạo phiên xác minh hoặc LLM call lặp.

## 3. Kết quả và metadata nội bộ

Adapter tạo hai sản phẩm trong bộ nhớ/service layer: (a) AnalysisChannel để xuất theo MFI; (b) metadata nội bộ cho ORC gồm request_id, candidate_questions, abstention_guidance, retrieved_precedents và version/trace cần thiết. Sản phẩm (b) không phải trường mới trong AnalysisChannel hoặc AnalysisSnapshot.

ORC-01 đọc candidate_questions trước khi phép chiếu bỏ các trường ENG01 riêng. ORC-02 dùng guidance/reference hợp lệ từ metadata để dựng đầu ra qua endpoint đã định nghĩa. Không nhét JSON metadata vào trường reason, không gửi các câu hỏi như bằng chứng quan sát và không bỏ thông tin rồi kỳ vọng khôi phục được từ score.

| Điều kiện EngineResponse | AnalysisChannel.status | Điểm và evidence |
| --- | --- | --- |
| status=COMPLETED, decision_status=SAFE/WARNING/HIGH_RISK, P1 hợp lệ | COMPLETED | Phát hành score và bằng chứng hợp lệ. |
| status=DEGRADED, P1 vẫn dùng được | DEGRADED | Giữ điểm hợp lệ; warnings nói rõ giới hạn. Lỗi LLM đơn thuần không làm hỏng P1. |
| decision_status=ABSTAINED, không có lỗi kỹ thuật | ABSTAINED | null score_type/score/priority/threshold/audio/forgery_category; evidence=[], attributions=[]. |
| Không có artifact hoặc dịch vụ ENG01 không sẵn sàng | UNAVAILABLE sau tiếp nhận | Không có điểm hoặc bằng chứng. |
| Timeout/lỗi suy luận hoặc payload ENG01 sai schema sau tiếp nhận | ERROR | Không có điểm hoặc bằng chứng; kênh khác tiếp tục. |
| Không nộp text/URL trong scope=nckh | NOT_SUBMITTED | Không gọi ENG01. |
| scope=eng02/eng03 | OUT_OF_SCOPE | Không gọi ENG01. |

RUNNING/QUEUED do MFI quản lý khi tác vụ chưa kết thúc. Nếu status toàn response và decision_status mâu thuẫn, thiếu trường bắt buộc, score NaN/ngoài [0,1] hoặc version không khớp manifest thì coi là phản hồi không hợp lệ. Không chọn trạng thái thuận tiện để tiếp tục.

## 4. Ánh xạ từng trường AnalysisChannel

| Trường MFI | Nguồn hoặc cách tạo |
| --- | --- |
| engine | Hằng ENG-01. |
| status | Theo bảng mục 3; kiểm tra invariant của schema MFI. |
| mode | TEXT khi có text không trắng; URL_CONTEXT khi chỉ có URL. Với kênh chưa chạy/ngoài scope, null. |
| priority | SAFE→LOW; WARNING→MEDIUM; HIGH_RISK→HIGH. ABSTAINED và lỗi→null. |
| score_type | calibrated_probability chỉ khi P1 phát hành hợp lệ; trường hợp còn lại null. |
| score | Sao chép p1_assessment.calibrated_risk_score, không nâng điểm, không hiệu chỉnh lại; ABSTAINED→null. |
| threshold | null vì policy có nhiều ngưỡng và cổng; không dùng 0,80 như một ngưỡng nhị phân duy nhất. Policy_version lưu ở trace. |
| model_version | Phiên bản artifact thực trong metadata ENG01; không thay bằng engine_version chung. Nếu không có phiên bản xác thực thì không nghiệm thu kết quả mô hình. |
| audio, forgery_category | Luôn null đối với ENG01. |
| latency_ms | Số nguyên ms đo ở adapter cho tuyến ENG01, làm tròn lên; không lấy số cố định của prototype. Ghi riêng các thời đoạn nội bộ để tránh cộng trùng. |
| reason | Thông điệp ngắn, phản ánh trạng thái; tối đa 1.000 ký tự theo schema. Không chứa raw dữ liệu hoặc payload JSON. |
| warnings | Giới hạn thực tế: thiếu tín hiệu, attribution chưa có, fallback giải thích… Không tuyên bố lỗi không xảy ra. |
| evidence | Chuyển spans hợp lệ trên Source thực, theo mục 5. ABSTAINED/lỗi/chưa chạy rỗng. |
| attributions | Chỉ chuyển đóng góp thực có phương pháp/giới hạn và evidence_ids hợp lệ. Không chuyển trọng số fusion thành attribution. |

Triage lấy priority cao nhất của kênh COMPLETED/DEGRADED có kết quả, không lấy max hoặc trung bình các score. Không có kênh hợp lệ: PENDING nếu còn chạy, INSUFFICIENT_EVIDENCE khi đã kết thúc. priority HIGH chỉ là ưu tiên rà soát.

Không bắt buộc tạo đủ bằng chứng hoặc attribution nếu lõi không cung cấp. Một locator lỗi bị loại khỏi phần evidence cùng warning và audit; nếu mất toàn bộ bằng chứng cần cho giải thích thì không tạo giải thích tự do thay thế. Suy luận P1 hợp lệ có thể vẫn giữ, nhưng chất lượng XAI phải được đánh dấu thiếu và không được chấm đạt nghiệm thu XAI.

## 5. Source, bằng chứng và locator

MFI cấp source_id duy nhất trong một analysis; adapter dùng bảng ánh xạ source nội bộ sang source_id đó. Source TEXT chứa đúng bản gốc được hiển thị; Source URL giữ liên kết được phân tích. Không dùng đoạn văn đã chuẩn hóa làm bản gốc rồi giữ offset cũ.

Vị trí wire MFI: UTF-16 [start_char,end_char), end không gồm ký tự cuối. ENG01 phải khai báo offset unit nội bộ; backend Python thường đếm Unicode code point. Nếu index theo code point, chuyển bằng số đơn vị UTF-16 của tiền tố chuỗi gốc. Ví dụ ký tự 😀 chiếm một code point và hai đơn vị UTF-16. Không tính offset bằng byte UTF-8.

Trước khi xuất evidence, kiểm tra 0 ≤ start < end ≤ độ dài UTF-16 và phần trích đúng matched_text của cùng Source. Nếu preprocessing thay đổi văn bản, dùng ánh xạ về bản gốc trước khi đổi UTF-16. URL được nhập riêng có thể dùng toàn chuỗi Source URL làm span; không gán offset giả vào text khi URL không có ở đó.

Mỗi evidence có evidence_id, source_id, label, detail và loc. Giữ mã rule trong label hoặc detail dưới dạng thông tin, không thêm rule_id ngoài schema đóng của MFI. Các chuỗi label/detail theo giới hạn schema; nội dung dài được trình xem đọc từ Source/locator, không cắt làm sai locator.

URL trùng giữa chat và OCR có thể dùng chung Source theo chuẩn hóa bảo thủ của MFI: lowercase scheme/host, bỏ port mặc định; giữ http/https, path case, query/thứ tự và fragment. Không truy cập mạng để dedup, không gộp www/subdomain hoặc bỏ tracking tùy tiện. Hợp origin vào provenance; không biến OCR thành một nguồn xác nhận độc lập. Triage chỉ dẫn một evidence đại diện cho mỗi source_id; các kênh vẫn có evidence riêng khi cần.

Reference trong knowledge_base không phải hiện vật người dùng. retrieved_precedents được giữ trong metadata riêng cho ORC-02; không biến thành Source do người dùng cung cấp và không tạo evidence chỉ vì similarity cao. Không thêm cơ sở dữ liệu đồ thị hoặc suy luận quan hệ ngữ nghĩa trong adapter này.

## 6. Attribution và phiếu giải thích

Attribution phải có attribution_id, evidence_ids, method, label, value_label và limitation theo MFI. Chỉ tạo liên kết khi method có kết quả thật và evidence được định vị hợp lệ. Nếu một đóng góp mô hình không ánh xạ được tới bằng chứng quan sát, không tạo neo giả; ghi giới hạn trong báo cáo đánh giá.

Các hệ số 0,45/0,35/0,20 trong cấu hình hybrid hoặc phần trăm demo không chứng minh đóng góp từng mẫu. Với phương pháp attribution chưa triển khai, attributions=[] và thông điệp phù hợp. XAI thiếu không được che bằng cách lặp lại văn bản LLM.

Phiếu giải thích ENG01 thuộc xai_tier2 nhưng không chuyển thành MFI attributions. Trong NCKH, ORC-02 dựng giải thích riêng từ bằng chứng và reference hợp lệ. Trạng thái include_explanation=false phải tương ứng generation_mode=SKIPPED hoặc không phát hành báo cáo cục bộ theo contract ENG01; không phát sinh provider call dù KN MISS.

KN HIT yêu cầu mẫu còn hiệu lực, phiên bản nguồn phù hợp và evidence/reference đủ hỗ trợ câu được render. LLM chỉ dùng dữ liệu đã được cho phép, schema/whitelist và fallback. Khi reference thiếu, renderer phải nói rõ giới hạn; không điền mã nguồn mặc định UBCKNN hoặc similarity=0,89.

## 7. Agent tập trung và P2

ORC-01 thu candidate_questions ở metadata nội bộ; namespace câu hỏi theo engine_id và ctx_rule_id, sau đó khử trùng theo fact_id/question_id đã được duyệt trong question_bank. Không khử trùng chỉ bằng chuỗi chữ giống nhau. Tối đa ba câu khác nhau cho một phiên; nếu không có câu phù hợp thì EARLY_STOPPED.

FactObservation giữ source_id, question_id, answer, provenance=user_reported và verification_status=UNVERIFIED. Kiểm tra analysis/session/source/question/revision trước khi ghi nhận. Đáp án lặp cùng idempotency_key và payload trả kết quả cũ; khác payload trả 409 theo contract MFI. Đáp án mới không tự biến thành ground truth.

Chính sách tính P2 của ENG01 do thành phần ENG01 verification sở hữu. ORC chuyển fact tương ứng vào service này hoặc thư viện chính sách được bàn giao, không tự viết một bảng delta thứ hai. Cần ràng buộc ctx_policy_version và model/policy của P1. ORC có thể lưu kết quả P2 theo engine nhưng không cộng lại delta do ENG01 đã áp dụng.

Khi ENG01 verification chưa có thật, phần Agent phải ghi chưa sẵn sàng; không thay bằng kết quả giả mà vẫn báo đã tích hợp. Với ABSTAINED, service chỉ trả guidance/context review, P2=null và không thêm điểm vào p2_shadow_by_engine theo schema MFI. P1 và triage lõi giữ nguyên.

## 8. Ví dụ và quy tắc lỗi

Thư mục examples gồm ba cặp EngineResponse tối thiểu/AnalysisChannel: WARNING có luật HIGH và điểm thấp hơn 0,80; ABSTAINED có điểm trace nhưng đầu ra null; HIGH_RISK. Một tệp cặp bổ sung chứa Source TEXT và offset UTF-16 sau emoji, đồng thời minh họa luật HIGH với điểm 0,20. Các fixture là ví dụ hợp đồng, không phải model output hoặc API sản xuất đã chạy.

EngineResponse gốc là đặc tả mẫu chưa có JSON Schema hoàn chỉnh trong bộ ENG01. Bộ bổ sung không tự tuyên bố đã hoàn thành OpenAPI ENG01 chỉ bằng các fixture; trước nghiệm thu phải xuất OpenAPI từ backend, kiểm tra trường bắt buộc và đối chiếu adapter. Có thể bổ sung trường trace/version nội bộ nhưng không đưa vào AnalysisChannel strict.

Lỗi trước nhận job: MFI trả 400/413/422/503 theo contract và no-store. Lỗi sau nhận job: cập nhật riêng AnalysisChannel bằng ERROR/UNAVAILABLE, tăng revision và tiếp tục các kênh khác. 404 khi lượt không tồn tại/hết TTL. Kết quả lỗi không có điểm thay thế hoặc bằng chứng mới.

Log chỉ lưu mã lỗi, ID/phiên bản và thời gian cần thiết; không log request thô. Không đưa raw URL/HTML/media vào tên exception hoặc reason. TTL xóa cả dữ liệu metadata tạm phục vụ câu hỏi/reference khi chúng còn chứa hiện vật của lượt.

## 9. Điều kiện tuyên bố tích hợp thành công

Phải có backend ENG01 thật; adapter thật; validation AnalysisChannel/AnalysisSnapshot bằng schema nhúng MFI; kiểm tra semantic source/locator; chặn LLM cục bộ; và ca Agent/P2 nếu công bố đã hỗ trợ. Chạy đúng fixture chỉ chứng minh phép ánh xạ fixture. Demo UI cục bộ không thay thế kết quả tích hợp.

Nguồn chuẩn của schema MFI là script application/json có id=embedded-openapi trong MFI_04_Architecture_v0.9.html, phiên bản nguồn ghi trong SOURCE_MANIFEST.json. ADD-03 liệt kê ca kiểm thử và minh chứng. Mọi xung đột còn lại phải ghi issue trước khi tuyên bố tương thích hoàn toàn.
