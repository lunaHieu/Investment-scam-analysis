# B05 — Đầu ra theo yêu cầu và phiếu 48 ca

Trạng thái SOFTWARE_VERIFIED, QUALITY_NOT_QUALIFIED. Mã triển khai ở ddc3bea. Chờ chủ dự án duyệt 48 ca trước lượt kiểm nhận diện, gắn căn cứ và toàn luồng.

## Hành vi đã triển khai

Mỗi yêu cầu có văn bản gốc, vị trí ký tự, đối tượng nếu xác định được, ngày hỏi, điều kiện và loại chứng cứ. Các loại gồm LEGAL_RULE, CASE_RECORD, PRODUCT_TERMS, OUT_OF_SCOPE, UNRESOLVED. Khi không xác định được vị trí hoặc đối tượng tham chiếu, lưu phần thiếu để ngăn tự coi yêu cầu là đủ.

B05Retrieval sử dụng bản ghi có cấu trúc để tạo kế hoạch truy xuất. evaluate_requirements trả từng bản ghi cùng căn cứ và lý do thiếu. evaluate và search giữ dạng trả về hiện có cho caller. Bộ gắn căn cứ lọc ngày, kiểm đầy đủ nhóm yêu cầu, chặn vế cần hồ sơ hoặc tài liệu sản phẩm khi nguồn chỉ là quy định chung. Giới hạn ba citation được giữ khi trả bản ghi ra ngoài.

Bộ chấm mới ghép một-một theo nội dung yêu cầu và các trường ngữ cảnh được gán nhãn. Ghép không dựa vào ID căn cứ. Nó báo yêu cầu thừa, thiếu, từng liên kết căn cứ và trạng thái đủ. Bộ chấm theo thứ tự vế cũ giữ để tái lập so sánh.

## Phạm vi cần kiểm chất lượng

Bước nhận diện vẫn kế thừa ngữ pháp phân câu cũ, bổ sung xử lý danh sách đánh số và vị trí nguyên văn. Phân loại chứng cứ và đối tượng sử dụng quy tắc tất định. Bộ ghép chấm dùng độ trùng từ sau chuẩn hóa với ngưỡng 0,6 và phép gán một-một. Đây là giới hạn cần quan sát trên cách diễn đạt mới, đặc biệt câu đồng nghĩa và câu chứa nhiều chủ thể.

Gói 48 ca có 16 FULL, 12 PARTIAL, 16 NO_EVIDENCE, 4 OOS. Phiếu ghi nhãn mỗi yêu cầu, vị trí văn bản gốc, loại căn cứ, điều khoản hoặc tài liệu còn thiếu. Có các biến thể đối chứng dùng chung một yêu cầu để kiểm việc thay câu dẫn và thiếu dữ kiện. Tập nhỏ này phục vụ kiểm lỗi theo hành vi.

Lưu trên ổ E tại reports/local/tasks/B05.11/structured-48/review-ready/REVIEW.md. [Manifest SHA-256](B05_STRUCTURED_48_DRAFT_MANIFEST.json) khóa cả JSONL và phiếu. queries_run là 0. Lệnh đánh giá kiểm status OWNER_BATCH_REVIEWED và hash dữ liệu trước khi chạy.

## Cổng nghiệm thu đã duyệt

- Nhận diện đúng toàn bộ yêu cầu trên ít nhất 44/48 ca. Không bỏ mất vế cần xác minh trong nhóm hỗn hợp.
- Khi cung cấp yêu cầu chuẩn và toàn bộ corpus có đoạn đúng, gắn đủ 16/16 FULL. Không trích sai vế, đối tượng hoặc ngày.
- R2 toàn luồng khớp ít nhất 44/48, đủ căn cứ ít nhất 15/16 FULL, không nâng 28 ca PARTIAL hoặc NO_EVIDENCE lên FULL. Báo riêng OOS.

Chưa chạy tập nhỏ hoặc tập lớn. Luật, classifier và dense index giữ tắt mặc định.

## Kiểm phần mềm và Change Ledger

Trên Git archive ddc3bea đạt 4.272 kiểm thử non-integration, bốn bỏ qua do thiếu tài nguyên ML. Kiểm kiến trúc đạt. Trong số đó có 11 kiểm thử trực tiếp cho đầu ra có cấu trúc và bộ chấm. Kiểm metadata của 48 ca đạt về hash, offset và ngày nguồn. Chưa đo chất lượng trên 48 ca.

- contracts/reference_requirements.py → ReferenceRequirement, RequirementSupport → giữ đầu ra từng yêu cầu.
- infrastructure/knowledge_requirements.py → identify_requirements, attach_support → bảo toàn vị trí, loại chứng cứ và gắn nguồn.
- infrastructure/knowledge_b05.py → _evaluate, evaluate_requirements → tích hợp vào luồng hiện có.
- scripts/score_b05_requirements.py → align_requirements, score_requirements → chấm theo yêu cầu và báo phần thiếu/thừa.
- scripts/evaluate_b05_requirements.py → evaluate, main → chạy từng tầng theo tập đã review.
- tests/test_b05_structured_requirements.py → các đối chứng phần mềm → kiểm offset, loại căn cứ, đổi thứ tự, chủ thể và entrypoint.
