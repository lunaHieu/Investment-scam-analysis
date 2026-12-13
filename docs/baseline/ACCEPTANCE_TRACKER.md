# ACCEPTANCE_TRACKER

> Bản xem Markdown của [ACCEPTANCE_TRACKER.csv](<ACCEPTANCE_TRACKER.csv>). CSV là nguồn theo dõi; cập nhật CSV rồi chạy `python scripts/sync_doc_tables.py` từ gốc repo.

| test_id | condition | expected | actual | status | policy_version | adapter_version | model_version | run_id | evidence_path | reviewer | issue_id |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| POL-01 | Không text, không URL | Lỗi đầu vào; không tạo ABSTAINED hoặc điểm 0,50. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-02 | 14 từ, 100 ký tự, không URL/FIN | ABSTAINED do Cổng 1, chứng minh toán tử OR. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-03 | 15 từ, 74 ký tự, không URL/FIN | ABSTAINED do Cổng 1. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-04 | 15 từ, 75 ký tự, không URL/FIN | Qua Cổng 1; quyết định theo điểm/Cổng 2. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-05 | Văn bản ngắn, URL hợp lệ nằm trong text, ô URL trống | Không bị Cổng 1 chặn chỉ vì ô URL trống. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-06 | URL độc lập hợp lệ | Qua Cổng 1; mode MFI=URL_CONTEXT. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-07 | Văn bản ngắn, FIN hợp lệ | Qua Cổng 1; giữ evidence theo ngữ cảnh. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-08 | p=0,419999, không HIGH | SAFE. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-09 | p=0,42; 0,50; 0,58, không HIGH | ABSTAINED ở cả ba giá trị. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-10 | p=0,580001 và 0,795, không HIGH | WARNING, không có khoảng trống ngưỡng. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-11 | p=0,80 và 1,0 | HIGH_RISK. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-12 | p=0,20 hoặc 0,50, có HIGH | WARNING/HIGH_RULE_REVIEW; điểm vẫn 0,20 hoặc 0,50. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-13 | p=0,50, chỉ MEDIUM | ABSTAINED; MEDIUM không miễn Cổng 2. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-14 | p=0,20, chỉ MEDIUM | SAFE; không ép WARNING, vẫn có thể hiển thị dấu hiệu để rà soát. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-15 | Score NaN, âm, &gt;1 hoặc thiếu calibrator | Lỗi hợp lệ hóa/không sẵn sàng; không ép về [0,1] để che lỗi. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-16 | “Cảnh báo: không tin lời hứa bao lỗ 100%” | Không kích hoạt FIN_HIGH chỉ bằng substring; ghi kỳ vọng extractor đã duyệt. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| POL-17 | URL có thương hiệu trong path nhưng host không giả mạo theo rule | Không gán URL_R01 chỉ vì substring. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-01 | EngineResponse HIGH_RISK/COMPLETED | AnalysisChannel ENG-01, priority HIGH, score sao chép đúng và đủ trường bắt buộc. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-02 | EngineResponse ABSTAINED có điểm nội bộ và spans | MFI score_type/score/priority/threshold/audio/forgery_category=null; evidence/attributions rỗng; trace riêng không đưa vào triage. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-03 | SAFE/WARNING hợp lệ | LOW/MEDIUM; threshold=null; không hiệu chỉnh lần hai. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-04 | status toàn response mâu thuẫn decision_status | ERROR và audit; không chọn ngẫu nhiên một trạng thái. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-05 | scope=eng02/eng03 hoặc thiếu input ENG01 trong nckh | OUT_OF_SCOPE hoặc NOT_SUBMITTED; không gọi ENG01. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-06 | Engine timeout sau nhận job | Kênh ERROR; các kênh khác tiếp tục, revision tăng. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-07 | Gửi nguyên EngineResponse vào schema AnalysisChannel strict | Validation thất bại; adapter projection hợp lệ phải pass. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-08 | Text 10.000 và 10.001 code point | 10.000 được nhận nếu hợp lệ; 10.001 bị chặn rõ ràng ở tuyến ENG01; không truncation. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-09 | Span sau emoji hoặc sau chuẩn hóa Unicode/khoảng trắng | Chuyển đúng về Source gốc rồi UTF-16; phần highlight khớp matched_text. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-10 | URL chỉ có trong trường riêng | Evidence trỏ Source URL; không dùng offset giả trong text. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-11 | Span sai, source không tồn tại hoặc attribution trỏ ID lạ | Loại liên kết sai, warning/audit; không đạt nghiệm thu XAI nếu thiếu căn cứ thiết yếu. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-12 | Một URL trùng chat và OCR | Hợp provenance và source_id; triage không dẫn trùng nguồn. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-13 | Hai URL khác query/path case/http–https | Không gộp ngoài quy tắc chuẩn hóa bảo thủ. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-14 | Fusion weights có nhưng chưa có attribution thực | attributions=[]; không giả TF-IDF/SHAP từ trọng số cấu hình. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| ADP-15 | metadata có candidate_questions/reference | ORC nhận qua service layer; wire AnalysisChannel không có trường ngoài schema. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| AGT-01 | P1=0,35/0,849999/0,85 hoặc ABSTAINED | Xem xét câu hỏi ở hai giá trị đầu và ABSTAINED; 0,85 không tự kích hoạt. Không có câu phù hợp thì dừng. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| AGT-02 | Nhiều engine đề nghị cùng fact | Hỏi tối đa ba câu khác nhau; dedup theo ID/fact đã duyệt. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| AGT-03 | YES lặp cùng request hoặc HTTP retry | Không cộng delta hai lần; trả kết quả idempotent. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| AGT-04 | Đổi YES sang NO | Tính lại từ fact hiện tại; không cộng dồn lịch sử. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| AGT-05 | UNKNOWN/SKIPPED | Không cộng điểm; vẫn có thể yêu cầu bổ sung thông tin. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| AGT-06 | ABSTAINED rồi có trả lời | P2=null; chỉ thêm guidance; P1/triage không đổi. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| AGT-07 | Cùng key khác payload, sai session/source/revision | 409 hoặc lỗi contract phù hợp; không ghi fact vào lượt khác. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| AGT-08 | Người dùng nói “đã kiểm tra giấy phép” chưa có xác minh | Không tự áp delta âm CTX_R05. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| KN-01 | KN HIT có mẫu/nguồn phù hợp | 0 provider call; đúng generation_mode và phiên bản KN. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| KN-02 | KN MISS độc lập, bật giải thích, không ABSTAINED | Tối đa một lần thử; schema/whitelist/nguồn hỗ trợ nội dung. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| KN-03 | MFI gọi ba engine, KN MISS | 0 provider call ở mọi engine; tối đa một ở ORC-02. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| KN-04 | Poll/retry/đổi góc nhìn/revision sau khi đã dùng ngân sách | Không phát sinh call thứ hai; fallback phù hợp revision mới. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| KN-05 | Timeout, mã nguồn lạ, source hợp lệ nhưng không hỗ trợ câu | Reject/fallback; không retry ngầm, không thay điểm. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| KN-06 | ABSTAINED hoặc không có reference phù hợp | Guidance/fallback, không LLM cho ABSTAINED; không bịa Top-3 hoặc similarity. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| KN-07 | Candidate mới chưa review | PENDING_REVIEW; không xuất hiện trong active KN/train/test. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| KN-08 | Hai request giải thích đồng thời cùng analysis_id | Đặt chỗ ngân sách nguyên tử; tối đa một lần thử tổng cộng. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| LIFE-01 | GET nhiều lần gần hết TTL | expires_at không đổi; hết hạn trả 404 và thu hồi hiện vật/snapshot. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| LIFE-02 | Worker và tệp tạm còn chạy khi hết TTL | Có cơ chế dừng/thu hồi; kiểm tra cả RAM/cache/đĩa/log, không chỉ UI. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| LIFE-03 | Hủy theo dõi hoặc đổi scope | Client bỏ phản hồi cũ; không tuyên bố đã hủy job server nếu chỉ abort client. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| DATA-01 | Đối chiếu số 16.202 và 838 | Có count tái lập và quan hệ rõ giữa raw/clean/split/evaluation; thiếu thì CLAIM_REQUIRES_EVIDENCE. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| DATA-02 | Nhãn dataset đáng ngờ và dữ liệu cảnh báo cơ quan quản lý | Giữ ngữ nghĩa gốc, provenance và điều kiện gán nhãn; không biến mọi record thành vụ lừa đảo xác nhận. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| EXP-01 | Kết quả M1–M4 xuất từ nhiều tệp | Mã M1_STAT/M2_ENC/M3_RULE/M4_HYBRID nhất quán; không đổi tên cấu hình sau chạy. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| EXP-02 | Nhóm chiến dịch/tên miền/thực thể trùng giữa tập | Báo giao nhau và sửa split trước chạy chính thức; không dùng test để sửa ngưỡng. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| EXP-03 | So sánh mô hình cần số tín hiệu khác nhau | Dùng cùng tập có đủ tín hiệu, báo coverage và kết quả riêng theo nguồn. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| EXP-04 | Dashboard lấy số từ fixture | Hiển thị FIXTURE/TARGET rõ ràng; không xuất vào bảng kết quả thực nghiệm thật. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
| EXP-05 | Model thay hoặc policy threshold thay | Tăng version, ghi run mới, giữ kết quả cũ có nguồn. |  | NOT_RUN | eng01-policy-1.0 | eng01-mfi-adapter-1.0 |  |  |  |  |  |
