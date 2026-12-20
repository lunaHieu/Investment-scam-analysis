# B05 — Bàn giao bản nháp xác nhận R3

**Trạng thái `DRAFT_FROZEN_AWAITING_INDEPENDENT_REVIEW`.** Bản nháp đạt cơ cấu mẫu trước review, gồm 200 nhóm `FULL`, trong đó 177 liên văn bản, và 150 nhóm `NO_EVIDENCE` trong phạm vi. Có 8 ca `PARTIAL` và 4 ca `OOS` để kiểm đối chứng, ngoài mẫu số 350. Dự phòng gồm 23 `FULL` và 9 `NO_EVIDENCE`.

- Tập mới dùng 46 đoạn từ 13 nguồn trong corpus KN v2 được phép dùng ngoại tuyến. Căn cứ ghi từng vế, vị trí điều khoản, nguồn và ngày áp dụng. Ca thiếu căn cứ nêu dữ kiện hoặc tài liệu còn thiếu. Đoạn gần nghĩa được đánh dấu riêng.
- Đối chiếu 918 dòng từ 24 bộ dữ liệu đã có, gồm 362 ca dev. Đã loại 62 đề xuất, trong đó 34 đề xuất lặp tổ hợp căn cứ và một tổ hợp không có ngày phù hợp chung. Tập chốt không còn câu trùng sau chuẩn hóa hoặc tổ hợp căn cứ FULL trùng với tập đã mở. Gắn cờ B05-K016 để rà thêm vì có cụm từ gần mẫu cũ.
- Nhóm FULL là tình huống biên soạn. 177 nhóm ghép hai văn bản để thử phân vế và chọn căn cứ trong một hồ sơ. Việc xác nhận nhóm độc lập theo nội dung và chốt nhãn cần qua review. Chưa dùng các nhóm này để tính khoảng tin cậy hoặc đánh giá chất lượng.
- Phiếu trên ổ E ở `reports/local/tasks/B05.11/confirmation-r3-draft/review-final/BAT_DAU.md`. Một gói có câu hỏi ẩn nhãn, phiếu nhãn và căn cứ, trang dự phòng và nhật ký rà trùng. Người duyệt có thể đọc và xác nhận theo lô qua hội thoại, kèm mã ca cần sửa, gộp hoặc loại.
- [Manifest](B05_CONFIRMATION_R3_DRAFT_MANIFEST.json) giữ hash SHA-256 của dữ liệu, từng phần của phiếu và corpus. Hash của `proposal.jsonl` là `8e6ed10e48d913f6a37dbd9c30e88517212dab8aff5eaaa02fbbdc7c0d24ac73`. Kiểm lại hash, mã nhóm, số lượng, vị trí nguồn, cửa sổ ngày và đọc lại toàn bộ phiếu đều đạt.

Chờ duyệt nhãn theo lô trước khi cấp quyền chạy benchmark. Luật, classifier và dense index vẫn tắt mặc định.
