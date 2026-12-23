# B05.02 — Bản v2 chờ review

Release ứng viên kn-b05-block-b-v2 dùng 26 đoạn của corpus cha và 20 ghi chú pháp lý bổ sung. Trong 20 ghi chú có 5 từ v1 và 15 mới về quy định quỹ mở và đại diện dân sự. Xem [phạm vi và quyền nguồn](RIGHTS.md).

Tập có 63 câu, 61 nhóm tác giả phân loại độc lập và 80 vế. Dev có 15 nhóm, validation 14 nhóm, confirmation 32 nhóm. Riêng confirmation có 34 câu gồm 16 FULL, 5 PARTIAL, 11 NO_EVIDENCE và 2 OOS. Sáu nhóm FULL bắt buộc cần nhiều văn bản theo tất cả phương án đáp án chấp nhận. Hai cặp về mốc hiệu lực dùng cùng nhóm trong mỗi cặp. Tác giả biên tập bộ nhãn và chủ dự án đã duyệt toàn bộ v2. [Biên bản duyệt](REVIEW_APPROVAL.json) gắn với hash gốc. Dữ liệu gold giữ trạng thái tác giả trong từng dòng để bảo toàn bản khóa đã được review. Chưa đủ mục tiêu 510 nhóm và chưa đo chất lượng retrieval.

## Thay đổi nhãn so với v1

- BB-022 chốt ngữ cảnh tố tụng hình sự. Chỉ procedure-99 đủ cho vế giá trị chứng cứ theo Bộ luật Tố tụng hình sự. electronic-11 chỉ liên quan.
- BB-023 chốt câu hỏi theo Luật Giao dịch điện tử. Chỉ electronic-11 đủ cho vế chứng cứ được hỏi. procedure-99 chỉ liên quan.
- Các câu v1 còn lại giữ nguyên. BB-006 vẫn thiếu điều khoản của quỹ cụ thể. BB-027 vẫn thiếu chứng cứ xác thực quyền nhận khoản tiền dù kho có quy định chung về phạm vi đại diện.
- 29 câu B2 mới có các ca đối chiếu loại dịch vụ, đích trước và sau giao dịch, giờ/mốc thanh toán, ngày áp dụng và hợp đồng chưa có. B2-024 yêu cầu đủ cả chứng từ thanh toán và tuyến nhận tiền, cộng căn cứ riêng về đại diện.

## Bàn giao

Khóa ở 30bfc94 trước kiểm. Hash của manifest theo LF là `7a55e00d7264b98656550a5b06a8fb5a8ef0843626d266296b6d1122d76adb4c`. Nạp và kiểm bằng `python scripts/score_b05_retrieval.py data/reference/kn_b05_block_b_v2`. Lệnh ở dạng này chỉ kiểm manifest và schema nhãn.

Chủ dự án đã duyệt toàn bộ nhãn v2 ngày 19/12/2026, không yêu cầu sửa vế cụ thể. Nếu đổi gold về sau, khóa một bản mới và ghi quyết định tương ứng. Câu hỏi cần số phí thực tế, danh tính người thu hoặc hiệu lực hợp đồng riêng chỉ được gán đủ khi có đủ nguồn và dữ kiện tương ứng.
