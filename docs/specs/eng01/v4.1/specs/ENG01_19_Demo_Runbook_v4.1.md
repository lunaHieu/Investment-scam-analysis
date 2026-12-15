# ENG01 v4.1 — Kịch bản trình bày và kiểm tra nhanh

Các bước dưới đây sử dụng nội dung mẫu tổng hợp trong ứng dụng. Mục tiêu là trình bày luồng phần mềm; không chứng minh Recall/FPR hoặc hiệu quả ML. Bắt đầu bằng tab mới để số đếm dễ đối chiếu.

## 1. User thẩm định và bổ sung ngữ cảnh

1. Mở HTML, giữ không gian Người dùng, vào Kiểm tra lời mời.
2. Chọn mẫu cam kết lợi nhuận và phân tích. Quan sát kết quả, đoạn bằng chứng và giới hạn điểm quy tắc.
3. Mở Bổ sung ngữ cảnh, trả lời Không rõ cho các câu. P1 giữ nguyên, UNKNOWN không tự tăng P2.
4. Sửa một câu phù hợp thành Có; P2 có thể thay đổi theo ca, P1 gốc không đổi.
5. Mở Phiếu đánh giá; đối chiếu input, request, revision và phiên bản trước khi xuất.

## 2. Phản hồi nối User/Admin

1. Trong Phiếu đánh giá, gửi một phản hồi thử với ghi chú không có dữ liệu riêng.
2. Đổi Không gian demo sang Quản trị viên; mở Phản hồi & rà soát.
3. Chọn ca, ghi kết luận và lý do, lưu xử lý.
4. Quay lại User và phiếu cùng mã; thấy kết luận Admin. Nhắc rõ kết luận review chưa phải nhãn kiểm định.

## 3. Lô CSV, monitoring, orchestrator và trace

1. Admin → Rà soát lô CSV → Nạp 10 mẫu minh họa → Phân tích lô.
2. Kiểm tra 10 dòng; mẫu hiện hành cho 3 HIGH_RISK/WARNING, 5 ABSTAINED/OUT_OF_SCOPE và 2 NO_STRONG_SIGNAL. Đây là kỳ vọng fixture, không phải benchmark.
3. Giám sát phiên → session; số lượt bao gồm các ca đơn và batch đã chạy trong tab. Dùng cửa sổ thời gian và KB để lọc.
4. Mở Luồng xử lý của một dòng; xem reason ở từng bước. Duration span phải để chưa đo.
5. Mở Trace & hồ sơ chạy; kiểm tra ID đúng dòng, version và event. Scenario không được cộng vào mẫu số session.

## 4. Tri thức và kiểm soát thay đổi

1. Nguồn tham chiếu → quét fixture lần đầu và lần hai; kiểm tra candidate không tăng trùng.
2. Tri thức & thẩm duyệt → chọn candidate → kiểm tra regression → approve → publish.
3. Phiên bản & phát hành → xem snapshot mới; quay lại phiếu cũ để thấy snapshot lịch sử.
4. Revoke candidate; giữ P1 lịch sử. Nêu rõ candidate chưa tham gia retrieval và rollback chỉ là preview.

## 5. AgentOps và phần cần triển khai

Chạy kịch bản LLM timeout, rồi xem actual/modeled sends. Actual vẫn0 vì chưa nối provider. Mở Model registry và Đánh giá để chỉ trạng thái M1–M3 NOT_RUN, plan DRAFT_ONLY và metrics null. Mở Tích hợp MFI/API để xem include_explanation=false.

## 6. Kết thúc demo

Xuất hồ sơ cần giữ trước khi reload. Admin → Cài đặt & riêng tư → xóa toàn bộ phiên. Xác minh trạng thái rỗng; file đã tải ra máy vẫn là bản riêng. Lần trình bày sau dùng tab mới để tránh trộn số đếm.

## Cách trình bày kết quả

Nói: “Đây là prototype 22 màn hình có shared state, feedback, KB lifecycle và trace logic.” Khi nói về số kiểm thử, dẫn báo cáo validation và phạm vi tương ứng. Không nói “hệ thống production”, “AI accuracy đã đạt” hoặc “LLM đã xử lý” dựa trên các số trong demo.
