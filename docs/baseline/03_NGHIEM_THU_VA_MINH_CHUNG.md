# Kế hoạch nghiệm thu và minh chứng ENG01–MFI

Mã: ADD-03; Phiên bản: 1.0; Ngày: 13/12/2026.

Đây là kế hoạch kiểm thử và bàn giao theo ADD-01/02. Các ca dưới đây chưa được chạy trên backend của dự án trong lần lập tài liệu này. Không ghi PASS từ việc đọc đặc tả hoặc mở prototype.

## 1. Hồ sơ bàn giao tối thiểu

| Hồ sơ | Nội dung cần có | Khi thiếu |
| --- | --- | --- |
| Source manifest | Tệp nguồn, phiên bản và checksum | Không xác định được baseline được nghiệm thu. |
| Data manifest | Nguồn, quyền dùng, ngày lấy, nhãn gốc, số lượng trước/sau lọc và quan hệ trường hợp | Không xác nhận tuyên bố số lượng hoặc ý nghĩa nhãn. |
| Split manifest | ID/group train–validation–calibration–test, seed, cách dedup và kiểm tra giao nhau | Chưa đủ căn cứ báo cáo chống rò rỉ. |
| Model release | Checkpoint, code commit, dependencies, hash model/calibrator, policy và nhãn lớp | Không phát hành điểm dưới danh nghĩa mô hình đã hiệu chỉnh. |
| Run record | Lệnh chạy, thời gian, cấu hình phần cứng, raw predictions, lỗi và log | Không dùng ảnh dashboard làm minh chứng duy nhất. |
| Contract record | OpenAPI thực, phiên bản adapter, schema validation và semantic checks | Chưa công bố plug-and-play. |
| Verification/LLM record | Chính sách fact/delta, idempotency, call counter, timeout/fallback | Chưa công bố Agent/KN-First đã nghiệm thu. |
| Review record | Người chuẩn bị, người rà soát thực tế, kết luận và issue mở | Không tự điền tên người đóng góp hoặc người duyệt. |

Kết quả từng ca dùng NOT_RUN, PASS, FAIL hoặc BLOCKED; gate dùng NOT_ASSESSED, PASS hoặc FAIL. BLOCKED phải ghi thiếu thành phần/minh chứng nào; không xem BLOCKED là PASS. Nghiệm thu logic policy có thể dùng score giả lập do test inject, nhưng phải ghi rõ không phải đánh giá chất lượng mô hình.

## 2. Ca kiểm thử quyết định và điểm biên

Trừ ca thiếu đầu vào, các ca số học dùng đầu vào đủ thông tin và p_cal được inject để kiểm tra policy độc lập mô hình. has_high_rule/has_fin_rule được kiểm soát trong test harness; sau đó phải có ca end-to-end dùng extractor thật.

| ID | Điều kiện | Kỳ vọng |
| --- | --- | --- |
| POL-01 | Không text, không URL | Lỗi đầu vào; không tạo ABSTAINED hoặc điểm 0,50. |
| POL-02 | 14 từ, 100 ký tự, không URL/FIN | ABSTAINED do Cổng 1, chứng minh toán tử OR. |
| POL-03 | 15 từ, 74 ký tự, không URL/FIN | ABSTAINED do Cổng 1. |
| POL-04 | 15 từ, 75 ký tự, không URL/FIN | Qua Cổng 1; quyết định theo điểm/Cổng 2. |
| POL-05 | Văn bản ngắn, URL hợp lệ nằm trong text, ô URL trống | Không bị Cổng 1 chặn chỉ vì ô URL trống. |
| POL-06 | URL độc lập hợp lệ | Qua Cổng 1; mode MFI=URL_CONTEXT. |
| POL-07 | Văn bản ngắn, FIN hợp lệ | Qua Cổng 1; giữ evidence theo ngữ cảnh. |
| POL-08 | p=0,419999, không HIGH | SAFE. |
| POL-09 | p=0,42; 0,50; 0,58, không HIGH | ABSTAINED ở cả ba giá trị. |
| POL-10 | p=0,580001 và 0,795, không HIGH | WARNING, không có khoảng trống ngưỡng. |
| POL-11 | p=0,80 và 1,0 | HIGH_RISK. |
| POL-12 | p=0,20 hoặc 0,50, có HIGH | WARNING/HIGH_RULE_REVIEW; điểm vẫn 0,20 hoặc 0,50. |
| POL-13 | p=0,50, chỉ MEDIUM | ABSTAINED; MEDIUM không miễn Cổng 2. |
| POL-14 | p=0,20, chỉ MEDIUM | SAFE; không ép WARNING, vẫn có thể hiển thị dấu hiệu để rà soát. |
| POL-15 | Score NaN, âm, >1 hoặc thiếu calibrator | Lỗi hợp lệ hóa/không sẵn sàng; không ép về [0,1] để che lỗi. |
| POL-16 | “Cảnh báo: không tin lời hứa bao lỗ 100%” | Không kích hoạt FIN_HIGH chỉ bằng substring; ghi kỳ vọng extractor đã duyệt. |
| POL-17 | URL có thương hiệu trong path nhưng host không giả mạo theo rule | Không gán URL_R01 chỉ vì substring. |

Các chuỗi kiểm thử độ dài phải được tạo và kiểm đếm đúng định nghĩa code point/token; đừng dùng dấu tiếng Việt/emoji để suy đoán số ký tự bằng mắt. Giữ fixture và kỳ vọng cùng policy_version.

## 3. Ca adapter và liên kết bằng chứng

| ID | Điều kiện | Kỳ vọng |
| --- | --- | --- |
| ADP-01 | EngineResponse HIGH_RISK/COMPLETED | AnalysisChannel ENG-01, priority HIGH, score sao chép đúng và đủ trường bắt buộc. |
| ADP-02 | EngineResponse ABSTAINED có điểm nội bộ và spans | MFI score_type/score/priority/threshold/audio/forgery_category=null; evidence/attributions rỗng; trace riêng không đưa vào triage. |
| ADP-03 | SAFE/WARNING hợp lệ | LOW/MEDIUM; threshold=null; không hiệu chỉnh lần hai. |
| ADP-04 | status toàn response mâu thuẫn decision_status | ERROR và audit; không chọn ngẫu nhiên một trạng thái. |
| ADP-05 | scope=eng02/eng03 hoặc thiếu input ENG01 trong nckh | OUT_OF_SCOPE hoặc NOT_SUBMITTED; không gọi ENG01. |
| ADP-06 | Engine timeout sau nhận job | Kênh ERROR; các kênh khác tiếp tục, revision tăng. |
| ADP-07 | Gửi nguyên EngineResponse vào schema AnalysisChannel strict | Validation thất bại; adapter projection hợp lệ phải pass. |
| ADP-08 | Text 10.000 và 10.001 code point | 10.000 được nhận nếu hợp lệ; 10.001 bị chặn rõ ràng ở tuyến ENG01; không truncation. |
| ADP-09 | Span sau emoji hoặc sau chuẩn hóa Unicode/khoảng trắng | Chuyển đúng về Source gốc rồi UTF-16; phần highlight khớp matched_text. |
| ADP-10 | URL chỉ có trong trường riêng | Evidence trỏ Source URL; không dùng offset giả trong text. |
| ADP-11 | Span sai, source không tồn tại hoặc attribution trỏ ID lạ | Loại liên kết sai, warning/audit; không đạt nghiệm thu XAI nếu thiếu căn cứ thiết yếu. |
| ADP-12 | Một URL trùng chat và OCR | Hợp provenance và source_id; triage không dẫn trùng nguồn. |
| ADP-13 | Hai URL khác query/path case/http–https | Không gộp ngoài quy tắc chuẩn hóa bảo thủ. |
| ADP-14 | Fusion weights có nhưng chưa có attribution thực | attributions=[]; không giả TF-IDF/SHAP từ trọng số cấu hình. |
| ADP-15 | metadata có candidate_questions/reference | ORC nhận qua service layer; wire AnalysisChannel không có trường ngoài schema. |

Chạy schema validation là điều kiện cần. Kiểm tra thêm source_id duy nhất, evidence/attribution tham chiếu tồn tại, locator khớp nội dung, priority đúng trạng thái, snapshot có đúng ba engine, done không còn kênh QUEUED/RUNNING và triage không cộng điểm.

## 4. Agent, KN-First và lỗi giải thích

| ID | Điều kiện | Kỳ vọng |
| --- | --- | --- |
| AGT-01 | P1=0,35/0,849999/0,85 hoặc ABSTAINED | Xem xét câu hỏi ở hai giá trị đầu và ABSTAINED; 0,85 không tự kích hoạt. Không có câu phù hợp thì dừng. |
| AGT-02 | Nhiều engine đề nghị cùng fact | Hỏi tối đa ba câu khác nhau; dedup theo ID/fact đã duyệt. |
| AGT-03 | YES lặp cùng request hoặc HTTP retry | Không cộng delta hai lần; trả kết quả idempotent. |
| AGT-04 | Đổi YES sang NO | Tính lại từ fact hiện tại; không cộng dồn lịch sử. |
| AGT-05 | UNKNOWN/SKIPPED | Không cộng điểm; vẫn có thể yêu cầu bổ sung thông tin. |
| AGT-06 | ABSTAINED rồi có trả lời | P2=null; chỉ thêm guidance; P1/triage không đổi. |
| AGT-07 | Cùng key khác payload, sai session/source/revision | 409 hoặc lỗi contract phù hợp; không ghi fact vào lượt khác. |
| AGT-08 | Người dùng nói “đã kiểm tra giấy phép” chưa có xác minh | Không tự áp delta âm CTX_R05. |
| KN-01 | KN HIT có mẫu/nguồn phù hợp | 0 provider call; đúng generation_mode và phiên bản KN. |
| KN-02 | KN MISS độc lập, bật giải thích, không ABSTAINED | Tối đa một lần thử; schema/whitelist/nguồn hỗ trợ nội dung. |
| KN-03 | MFI gọi ba engine, KN MISS | 0 provider call ở mọi engine; tối đa một ở ORC-02. |
| KN-04 | Poll/retry/đổi góc nhìn/revision sau khi đã dùng ngân sách | Không phát sinh call thứ hai; fallback phù hợp revision mới. |
| KN-05 | Timeout, mã nguồn lạ, source hợp lệ nhưng không hỗ trợ câu | Reject/fallback; không retry ngầm, không thay điểm. |
| KN-06 | ABSTAINED hoặc không có reference phù hợp | Guidance/fallback, không LLM cho ABSTAINED; không bịa Top-3 hoặc similarity. |
| KN-07 | Candidate mới chưa review | PENDING_REVIEW; không xuất hiện trong active KN/train/test. |
| KN-08 | Hai request giải thích đồng thời cùng analysis_id | Đặt chỗ ngân sách nguyên tử; tối đa một lần thử tổng cộng. |

Call counter phải lấy ở lớp gọi provider hoặc fake provider có kiểm soát trong integration test, không chỉ đếm click UI. Khi báo nghiệm thu provider thật, ghi cấu hình và log đã khử dữ liệu nhạy cảm. Hệ thống không cần gửi dữ liệu ra dịch vụ ngoài chỉ để hoàn thành việc kiểm thử policy ngân sách.

## 5. Vòng đời, nguồn dữ liệu và thực nghiệm

| ID | Điều kiện | Kỳ vọng |
| --- | --- | --- |
| LIFE-01 | GET nhiều lần gần hết TTL | expires_at không đổi; hết hạn trả 404 và thu hồi hiện vật/snapshot. |
| LIFE-02 | Worker và tệp tạm còn chạy khi hết TTL | Có cơ chế dừng/thu hồi; kiểm tra cả RAM/cache/đĩa/log, không chỉ UI. |
| LIFE-03 | Hủy theo dõi hoặc đổi scope | Client bỏ phản hồi cũ; không tuyên bố đã hủy job server nếu chỉ abort client. |
| DATA-01 | Đối chiếu số 16.202 và 838 | Có count tái lập và quan hệ rõ giữa raw/clean/split/evaluation; thiếu thì CLAIM_REQUIRES_EVIDENCE. |
| DATA-02 | Nhãn dataset đáng ngờ và dữ liệu cảnh báo cơ quan quản lý | Giữ ngữ nghĩa gốc, provenance và điều kiện gán nhãn; không biến mọi record thành vụ lừa đảo xác nhận. |
| EXP-01 | Kết quả M1–M4 xuất từ nhiều tệp | Mã M1_STAT/M2_ENC/M3_RULE/M4_HYBRID nhất quán; không đổi tên cấu hình sau chạy. |
| EXP-02 | Nhóm chiến dịch/tên miền/thực thể trùng giữa tập | Báo giao nhau và sửa split trước chạy chính thức; không dùng test để sửa ngưỡng. |
| EXP-03 | So sánh mô hình cần số tín hiệu khác nhau | Dùng cùng tập có đủ tín hiệu, báo coverage và kết quả riêng theo nguồn. |
| EXP-04 | Dashboard lấy số từ fixture | Hiển thị FIXTURE/TARGET rõ ràng; không xuất vào bảng kết quả thực nghiệm thật. |
| EXP-05 | Model thay hoặc policy threshold thay | Tăng version, ghi run mới, giữ kết quả cũ có nguồn. |

## 6. Giao thức thực nghiệm ENG01

Khóa bài toán và ý nghĩa nhãn trước khi báo cáo. Nhãn nội dung đáng ngờ, vụ việc đã xác minh, cảnh báo tham chiếu và thông tin đăng ký tổ chức phải được phân biệt. Bộ kế hoạch dự án/ENG01 chưa tự chứng minh liên hệ giữa tất cả bản ghi và vụ lừa đảo đầu tư thực tế.

Tách train, validation và test theo nhóm trường hợp/thực thể/tên miền khi có căn cứ. Calibrator được fit trên phân vùng tách biệt hoặc dự đoán out-of-fold có thiết kế rõ; không fit và đánh giá trên cùng các nhãn. Khi làm stacking, meta-model phải dùng dự đoán out-of-fold hoặc tập riêng, tránh học từ dự đoán in-sample của nhánh con.

Ngưỡng/cổng, trọng số, lựa chọn encoder và calibrator chỉ chọn trên validation. Sau khi khóa, test dùng cho báo cáo cuối. Nếu phải thay đổi vì phát hiện lỗi dữ liệu/test, ghi rõ lý do và tạo protocol/run mới; không giữ tuyên bố test độc lập sau nhiều vòng tối ưu trên chính test đó.

| Nhóm đánh giá | Chỉ số và điều kiện |
| --- | --- |
| Phân loại nội dung | Precision/Recall/F1 từng lớp, Macro-F1, PR-AUC với lớp dương khai báo, confusion matrix và số mẫu. |
| Hiệu chỉnh | Brier/ECE, reliability plot và định nghĩa bins; báo trước/sau calibration. Chỉ áp dụng cho điểm có ý nghĩa xác suất đã được định nghĩa. |
| Từ chối kết luận | Coverage, abstention rate theo từng cổng, selective risk/accuracy trên phần được kết luận; mẫu số phải rõ. |
| Trích xuất | Precision/Recall/F1 theo FIN/URL rule trên tập được rà soát, gồm phủ định/trích dẫn và mẫu lành tính khó. |
| Giải thích | Locator accuracy, liên kết hợp lệ, nguồn hỗ trợ phát biểu, lỗi phát biểu pháp lý và tỷ lệ fallback; phân biệt evidence/attribution/report. |
| Hiệu năng | P50/P95, concurrency, warm/cold, CPU/GPU/RAM, kích thước đầu vào, timeout và tỷ lệ lỗi; đo riêng từng chế độ. |

Khoảng tin cậy nếu báo cáo phải có phương pháp bootstrap phù hợp cấu trúc nhóm và seed. heuristic_band_demo trong prototype không phải confidence interval và không được dùng làm khoảng tin cậy của từng vụ việc.

Random split so với group split là phân tích nhạy cảm về rò rỉ, không tự chứng minh group split hoàn toàn không rò rỉ. M4 không tăng chất lượng vẫn là kết quả hợp lệ; báo chi phí, lỗi, coverage và giới hạn. P2 theo delta heuristic cần đánh giá riêng như chính sách ưu tiên xác minh; không dùng Brier của P1 để tuyên bố P2 được hiệu chỉnh.

H1 A/B, AB/BA và ELA thuộc đánh giá MFI về giá trị giải thích đối với người dùng. Chúng không là điều kiện bắt buộc để hoàn thành phần thực nghiệm ENG01 độc lập. Khi thực hiện H1 thật, giữ cùng snapshot/điểm/trạng thái giữa A và B, khóa lựa chọn trước bước định vị ELA và dùng giao thức nghiên cứu đã được rà soát; không thay can thiệp bằng Agent/LLM mới giữa chừng.

## 7. Gate bàn giao không cần sửa tài liệu gốc

| Gate bổ sung | Đầu ra để kiểm tra | Điều kiện qua |
| --- | --- | --- |
| A0 — Baseline đặc tả | ADD-01/02/03, source manifest, danh sách issue | Người thực hiện biết nguồn chuẩn; không còn mơ hồ về policy/adapter trong phạm vi đã chốt. |
| A1 — Core ENG01 | Artifact thật, extractor, policy và API ENG01 | Ca POL đạt; phản hồi không dùng số fixture; dữ liệu/split có truy vết. |
| A2 — Giải thích và xác minh độc lập | Evidence, attribution nếu có, KN/fallback, Agent | Ca tương ứng đạt; thiếu thành phần phải giảm phạm vi tuyên bố, không giả hoàn thành. |
| A3 — Tích hợp MFI | Adapter thật, schema/semantic validation, snapshot | Ca ADP/Agent/KN tích hợp đạt; không gọi LLM chồng chéo; không cộng điểm ba engine. |
| A4 — Báo cáo thực nghiệm | Manifest, raw predictions, run records, bảng kết quả | Mã cấu hình nhất quán; số liệu truy được về run; hạn chế được công bố. |

Các gate A0–A4 là checklist bổ sung, không đổi tên hoặc thay biên bản G0–G5/AT01–AT30 cũ. Ánh xạ bằng nội dung khi bàn giao; không tự tuyên bố AT01–AT30 đã đủ chi tiết trong ba tệp Word MFI hiện có chỉ vì tiêu đề nhắc tới chúng.

## 8. Mẫu ghi kết quả

Mỗi ca ghi: test_id; document_version; policy/adapter/model/calibration/KN version; data/split manifest; fixture hoặc input hash được phép lưu; expected; actual; status; run_command; evidence_path; người thực hiện; người rà soát; issue liên quan. Không lưu raw dữ liệu nhạy cảm vào biểu mẫu mặc định.

Mỗi tuyên bố khoa học ghi claim_id, câu tuyên bố, phạm vi dữ liệu, chỉ số/mẫu số, run_id, artifact hash và trạng thái VERIFIED / CLAIM_REQUIRES_EVIDENCE / TARGET / FIXTURE. Chỉ VERIFIED khi bằng chứng tái lập hỗ trợ đúng phạm vi tuyên bố.

Trạng thái khởi tạo khi bàn giao bộ tài liệu này: các ca backend NOT_RUN, các gate NOT_ASSESSED; số lượng dữ liệu/chỉ số cũ CLAIM_REQUIRES_EVIDENCE; mục tiêu M2–M4 và hiệu năng chưa đo TARGET; ví dụ adapter FIXTURE. Việc kiểm tra tính nhất quán của bộ bổ sung được ghi riêng trong VALIDATION_REPORT.md, không thay cho các trạng thái trên.
