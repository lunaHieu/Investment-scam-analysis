# ENG01 — Xác minh, Agent và điều phối

**Phiên bản tài liệu:** 4.1, ngày 15/12/2026. **Trạng thái:** điều phối và hỏi đáp xác định chạy cục bộ; LLM, backend và tích hợp liên engine là **PROPOSED / NOT_RUN**. UI/engine v4.1 tiếp tục dùng hợp đồng EngineResponse và quy tắc tương thích v4.0.

## 1. Trách nhiệm của từng thành phần

v4.1 có năm trang User và 17 trang Admin, dùng chung dữ liệu trong tab. Lõi phân tích tạo P1; bridge nối thao tác User với kho vận hành; Admin đọc và quản lý snapshot. “Agent” hiện là state machine chọn câu hỏi, không phải một LLM đang tự lập kế hoạch hoặc gọi công cụ ngoài. Chuyển User/Admin chỉ đổi góc nhìn demo. [S1, S2]

| Thành phần | Đã triển khai cục bộ | Giới hạn |
|---|---|---|
| Evaluator | Kiểm đầu vào, luật M0, cổng chất lượng/phạm vi, P1. | Không huấn luyện hoặc hiệu chỉnh xác suất. |
| Hỏi đáp ngữ cảnh | Chọn tối đa ba câu, sửa/dừng, tính P2 riêng. | Lời khai chưa được xác minh độc lập. |
| Bridge/Ops | Đồng bộ đúng request, revision, sự kiện và feedback. | Bộ nhớ tab; chưa có transaction hay quyền máy chủ. |
| Orchestrator Admin | Xem đường đi logic và chạy năm kịch bản mô phỏng. | Chưa điều phối dịch vụ hoặc provider thật. |

Backend tương lai phải quyết định quyền, ngân sách gửi và tính hợp lệ của phiên. LLM chỉ được diễn đạt từ dữ kiện cấp phép; không sửa P1, luật, chính sách hoặc tự phát hành tri thức.

## 2. Một assessment và phiên ngữ cảnh

Mỗi lần phân tích hợp lệ tạo request_id mới và ghim input_revision. Chuyển trang không chạy lại evaluator. Sửa đầu vào làm giao diện yêu cầu phân tích mới; response lịch sử không bị ghi đè. Kho Ops từ chối đồng bộ verification nếu P1 hoặc revision khác snapshot đã ghi. [S2, S3]

| Trạng thái | Hành vi v4.1 | Điều cần giữ |
|---|---|---|
| NOT_APPLICABLE | Không mở hỏi đáp cho ca ngoài phạm vi. | Không ép trả lời câu đầu tư. |
| NOT_STARTED | Có bộ câu hỏi phù hợp, người dùng chưa bắt đầu. | P2 chưa có; dữ kiện thiếu vẫn thiếu. |
| ACTIVE | Hỏi lần lượt và cho chọn Có/Không/Chưa rõ. | Bộ hiện hành tối đa ba câu. |
| COMPLETED | Đã ghi các câu trong bộ; vẫn cho sửa. | Tính lại P2, giữ P1. |
| EARLY_STOPPED | Người dùng kết thúc sớm. | Câu chưa trả lời không thành câu phủ định. |
| Đầu vào đã đổi | Các thao tác hiện tại bị vô hiệu hóa. | Không sửa trạng thái response lịch sử để giả làm ca mới. |

CANCELLED, EXPIRED và kiểm quyền theo chủ phiên thuộc thiết kế backend. Nút “Làm lại” trong prototype đặt lại bộ câu hỏi hiện tại; chưa có ledger bền vững kiểm soát mở lại qua nhiều tab hoặc lần đăng nhập.

## 3. Câu hỏi và P2

Bộ chọn ưu tiên thông tin chưa quan sát: phí rút vốn, tài khoản nhận tiền, cam kết ngoài nội dung, cài ứng dụng và áp lực quyết định. Tín hiệu bảo toàn vốn và bảo đảm lợi nhuận được đối chiếu khi loại trùng. Nội dung đã xuất hiện không được cộng lại chỉ vì người dùng trả lời Có. [S2]

Mỗi fact lưu question_code, answer_code, loại sự kiện, nguồn user_reported, trạng thái UNVERIFIED và đóng góp minh họa. Sửa một câu thay giá trị hiện hành, tính lại từ tập fact; không cộng dồn qua các lần bấm. UNKNOWN không tăng điểm và không chứng minh an toàn. NO cũng không làm giảm P1. Ops kiểm số câu, mã câu cho phép và câu bị lặp trước khi đồng bộ. [S3]

P2 sử dụng **heuristic_context_index**; trọng số hiện tại là quy tắc demo. Nó không phải xác suất, không được cộng với P1 hoặc lấy max để tạo “rủi ro cuối”. Nghiên cứu mô hình ngữ cảnh về sau phải có nhãn, split và calibration riêng. Mâu thuẫn giữa lời khai và nội dung cần được ghi để kiểm tra, không âm thầm thay nguồn quan sát.

## 4. Nhánh giải thích và MFI-01

Prototype dùng mẫu xác định; **actual_llm_sends=0** cho mọi ca và kịch bản. API preview tạo AnalyzeRequest canonical và EngineResponse tại chỗ. include_explanation=false trả SKIPPED ở tầng 2, vẫn giữ bằng chứng tầng 1; không gửi HTTP tới MFI-01. Đổi chế độ preview không sửa P1 hoặc ledger của hồ sơ gốc. [S2, S4]

Adapter gắn client_request_id, input_revision và include_explanation; chuyển website→web, ocr→ocr_text, other→unknown, giữ chat riêng. source_quality được xử lý theo modality, độc lập với channel. OCR chưa biết/chất lượng thấp cần đối chiếu; ASR giữ ADAPTER_NOT_VALIDATED trong demo.

**PROPOSED:** nhánh MFI luôn có ngân sách gửi bằng 0. Nhánh engine độc lập chỉ được gửi tối đa một lần khi đủ điều kiện, chưa có template phù hợp và còn ngân sách. Ledger RESERVED/SENT/SUCCEEDED/FAILED phải đặt tại backend với ràng buộc nguyên tử. Timeout sau SENT vẫn tiêu lượt; mở lại phiên hoặc retry HTTP không cấp lượt thứ hai.

## 5. Năm kịch bản điều phối

Các nút AgentOps/Orchestrator tạo bản ghi **AUTHORED_SCENARIO**, cohort **scenario**, không chấm điểm nội dung và không tạo cuộc gọi provider. Cohort **session** giữ các ca thực sự chạy evaluator, kể cả fixture có nhãn tổng hợp. [S3]

| Kịch bản | Nhánh được mô hình hóa | Gửi mô hình hóa |
|---|---|---|
| knowledge_timeout | Kho tri thức lỗi; fallback, DEGRADED. | 0 |
| llm_timeout | Timeout sau SENT; fallback, không gửi lại. | 1 khi được phép |
| invalid_output | Validator chặn output sai schema. | 1 khi được phép |
| source_revoked | Chặn diễn giải dùng nguồn đã thu hồi trong kịch bản. | 1 khi được phép |
| mfi_zero | include_explanation=false; không diễn giải cục bộ. | 0 |

Số gửi thực luôn bằng 0. Khi cấu hình mô phỏng tắt diễn giải, các lỗi phụ thuộc LLM thành SKIPPED_BY_POLICY, không tạo sự cố LLM giả. Kho tri thức timeout vẫn là nhánh suy giảm riêng. Tham số timeout là cấu hình kịch bản, không phải thời gian đo được.

Các ca session có **LOGICAL_FLOW_SNAPSHOT** dựng từ response và sự kiện tương tác. Người xem chọn bước nhận đầu vào, trích xuất, gate, P1, nguồn, ngữ cảnh, ngân sách hoặc đóng gói để đọc lý do. duration_ms từng span là null; chưa có distributed tracing.

## 6. Feedback, tri thức và ranh giới tích hợp

User gửi phản hồi từ Phiếu; Admin tiếp nhận và ghi kết luận mô phỏng. Bridge cập nhật trạng thái xử lý về cùng hồ sơ, không đổi P1 hoặc dùng phản hồi làm nhãn huấn luyện. Xóa hồ sơ dọn các liên kết vận hành; xóa toàn bộ phiên còn xóa cache màn hình và dữ liệu quản trị cục bộ. [S2, S3]

Candidate được biên tập, kiểm regression, duyệt rồi phát hành; bước duyệt khác bước phát hành. Candidate hiện chưa tham gia retrieval hoặc scoring. Thu hồi tạo overlay snapshot lịch sử, không chứng minh nguồn hướng dẫn chung đã bị thu hồi thực tế.

**PROPOSED:** MFI-01 điều phối ENG01 về nội dung đầu tư, ENG02 về phishing URL/trang và ENG03 về tính xác thực media. Dùng source_event_id để nhận biết bằng chứng cùng nguồn; không cộng xác suất khác mục tiêu hoặc xem điểm deepfake là chứng minh mục đích lừa đảo. Caller phải được xác thực tại server, không lấy danh tính từ một trường tự khai.

## 7. Nghiệm thu và thay đổi phiên bản

v4.1 đã kiểm các luồng User→Ops→Admin, sửa câu trả lời, snapshot, cohort và MFI preview trong phạm vi ghi tại báo cáo. Đây là kiểm chứng phần mềm. Kiểm request đồng thời, quyền truy cập chéo, timeout provider thật, nguồn thu hồi giữa lúc gửi/nhận và tính bền vững của one-call ledger vẫn **NOT_RUN**. [S5]

So với v4.0, tài liệu bổ sung orchestration có dữ liệu phiên chung, trace có provenance, năm fault scenario và feedback liên thông. Thiết kế backend được giữ để triển khai tiếp, nhưng không được gọi trạng thái giao diện là bằng chứng tích hợp đã hoàn thành.

- **[S1]** [Hướng dẫn User/Admin v4.1](../ENG01_Prototype_User_Admin_v4.1.md), mục 2–6.
- **[S2]** [Lõi](../ENG01_Workbench_v4.1.html) (ZIP `prototype_src/base.html`) và [bridge](../ENG01_Workbench_v4.1.html) (ZIP `prototype_src/bridge.js`): evaluator, P2, adapter và các hook.
- **[S3]** [Kho vận hành](../ENG01_Workbench_v4.1.html) (ZIP `prototype_src/ops-store.js`): recordAnalysis, syncVerification, simulate, review và removeRun.
- **[S4]** [OpenAPI tương thích v4.0](../ENG01_OpenAPI_v4.0.json) và [EngineResponse schema](../contracts/EngineResponse.schema.json).
- **[S5]** [Báo cáo kiểm chứng v4.1](../validation/VALIDATION_REPORT.md), mục 1–4.
