# Sửa đầu vào và assessment mới trước tích hợp ML

Ngày 16/12/2026. Đã hoàn thiện luồng tạo assessment có chủ tài khoản, chỉnh sửa từ phiếu trước và đóng phần còn thiếu của FE-06. Các trạng thái tiếp nhận phản ánh khả năng backend tại thời điểm chạy.

## Kết quả nghiệm thu

| Nhóm | Kết quả |
| --- | --- |
| Backend | 714/714 kiểm thử đạt trên PostgreSQL 17.5 và pgvector 0.8.0, gồm 6 nhóm assessment mới. |
| Client | 9/9 đạt. Kiểm nguồn Unicode, vị trí theo code point, chặn bằng chứng sai nguồn và retry đúng payload/khóa. |
| Browser | Ba bộ đối chứng Agent, lịch sử/phản hồi và assessment mới đạt. |
| Browser backend thật | Sửa một phiếu P1 0,60 → tạo hồ sơ thiếu ngữ cảnh → sửa tiếp với URL nhúng → tạo hồ sơ chờ model. Ba request_id khác nhau, revision tăng, phiếu gốc vẫn có P1 0,60. Nguồn Unicode và URL đọc lại đúng nội dung. |
| UI | Bản nháp đánh dấu rõ, khóa ghi phản hồi và điều hướng hồ sơ cũ khi đang chỉnh sửa. Xác nhận trước tạo mới, cho phép bỏ bản nháp. Mobile 390 px qua kiểm tràn ngang. |
| Kiểm mã | Typecheck, Vite production build và guard kiến trúc đạt. |

Không còn ca lệch trong các bộ kiểm thử cuối.

## Trạng thái thực tế

| Điều kiện | Phản hồi tiếp nhận |
| --- | --- |
| Input không hợp lệ | HTTP 422. Không tạo hồ sơ. |
| Nguồn ngắn, chưa URL và chưa có extractor đầy đủ | CONTEXT_REVIEW_REQUIRED, gate1 UNDETERMINED, result null. Hướng dẫn bổ sung ngữ cảnh và ghi rõ điều kiện Cổng 1 chưa xác định. |
| Độ dài đủ hoặc có URL, artifact chưa được cài | MODEL_UNAVAILABLE, result null. Assessment và nguồn được lưu để xem lại. |
| Extractor đủ và policy Cổng 1 xác nhận thiếu ngữ cảnh | ABSTAINED với guidance và P1 không điểm. Nhánh này đã kiểm bằng extractor fixture có nhãn trong harness. |

Không suy “không có FIN” từ việc extractor vắng mặt. Không kích hoạt luật hoặc giả điểm để tạo kết quả. Quyết định ADD-01 tiếp tục được thực thi qua AnalysisService khi đủ dependency. FE-02 phần inference với artifact thật và BE-11 phần Cổng 1 với extractor đủ trong runtime còn chờ các thành phần tương ứng. Ghi hai đầu việc ở IN_PROGRESS. ML vẫn tạm hoãn.

FE-06 đã đủ hành vi sửa đầu vào và tạo phiên bản mới trên các assessment được lưu. Giao diện nguồn dùng code point, React hiển thị văn bản và mark các đoạn hợp lệ. Runtime hiện chưa có detector phát evidence cho đầu vào mới. Đối chứng highlight dùng đoạn Unicode tổng hợp, không được tính là chất lượng detector.

## API, lưu trữ và quyền

Migration 0012 tạo case_assessments, receipt bất biến và lineage. POST /api/v1/scam/case-assessments nhận AnalyzeRequest mở rộng với parent_request_id và expected_input_revision tùy chọn. Account Bearer và Idempotency-Key bắt buộc. GET /api/v1/scam/case-assessments/{request_id} trả nguồn gốc và receipt khi chủ còn quyền, request và source còn hạn.

Mỗi request mới có nguồn riêng, hash và TTL 10 phút. Sửa đầu vào tạo request mới với parent_request_id và input_revision tăng, giữ nguyên P1, feedback và phiên cũ. Key tạo mới có phạm vi tài khoản. Retry đúng khóa lấy biên nhận đã lưu trước khi chạy phân tích lại. Ghi đồng thời cùng khóa trả cùng assessment. Payload đổi cùng khóa hoặc revision parent sai trả 409.

Dữ liệu nguồn nằm trong analysis_sources và chỉ đọc trong TTL. Case_assessments lưu metadata trạng thái và receipt. Bản chụp Gate 1 chỉ cho phép P1 không điểm và không evidence ở giai đoạn này. Xóa request làm nguồn và receipt bị xóa theo cascade. Các grant runtime chỉ mở hàm kiểm quyền. Chủ khác, Admin vận hành và reviewer không được tạo/đọc assessment của chủ tài khoản.

Các route mới dùng cờ ENG01_AGENT_VERIFICATION hiện có, mặc định false. Dữ liệu nghiệm thu là tổng hợp. Không có gọi provider hoặc train model trong block này.

## Sai khác phát hiện và sửa

- Kiểm retry ban đầu còn chạy lại phân tích trước khi tra biên nhận. Thêm LOOKUP có kiểm quyền và hạn dùng trước thực thi. Kiểm đếm extractor xác nhận retry không tăng số lần chạy.
- Khi cập nhật hàm SQL trên DB riêng trong lúc phát triển, lệnh driver đọc ký hiệu phần trăm trong ROWTYPE thành placeholder, khiến hàm cũ chưa có LOOKUP. Đổi qua SQLAlchemy text, cập nhật lại và chạy lại 6 nhóm assessment đều đạt. Chuỗi migration gốc cũng được kiểm trên DB mới bởi suite tích hợp.

## Tái lập

Chạy Alembic tới 0012_case_assessments trên database riêng có pgvector, dùng bộ biến môi trường kiểm thử hiện có. Chạy pytest, guard kiến trúc, frontend test/build và test:browser khi Vite đang chạy. Các schema JSON mới nằm trong contracts.

## Change Ledger

| Tệp | Thành phần | Lý do |
| --- | --- | --- |
| [Migration](../migrations/versions/0012_case_assessments.sql) | case_assessments, eng01_assessment | Receipt, lineage, quyền và replay |
| [Application](../src/eng01/application/assessment.py) | CaseAssessmentService | Chuẩn hóa, trạng thái capability và AnalysisService |
| [API](../src/eng01/interfaces/http/assessment.py), [contracts](../src/eng01/contracts/assessment.py) | Intake create/read | Hợp đồng typed cho tiếp nhận có chủ |
| [Editor](../frontend/src/AssessmentEditor.tsx), [client](../frontend/src/assessment-api.ts) | Draft/create/source | Sửa thành hồ sơ mới và hiển thị nguồn |
| [Kiểm thử backend](../tests/test_case_assessment.py), [client](../frontend/src/assessment-api.test.ts), [browser](../frontend/tests/assessment-browser.mjs) | Đối chứng | Quyền, Cổng 1, Unicode, retry và bảo toàn phiếu cũ |
