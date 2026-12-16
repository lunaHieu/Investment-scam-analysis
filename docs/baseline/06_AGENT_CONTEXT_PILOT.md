# ADD-06 · Chỉ số ngữ cảnh thử nghiệm

Ngày 16/12/2026 · Chủ dự án duyệt phương án B cho V1–V3 ngoại tuyến.

Trong [010](../../specs/010-agent-verification/spec.md), thay công thức ADD-01 §5 bằng tổng đóng góp dương của fact mới đủ điều kiện trên phiên hiện hành, giới hạn 1. Dùng đơn vị 0,01 và phiên bản `ctx-index-pilot-1`. Tham chiếu P1 bất biến. Giữ cổng ADD-01, nguồn và loại trùng ADD-05. Không áp delta âm. ABSTAINED hoặc không có câu trả lời xác định thì P2 null. Chỉ số là heuristic chưa hiệu chỉnh.

Phê duyệt giới hạn ở fixture tổng hợp, chính sách chọn câu và tính lại theo sự kiện. Không bật rule CTX, sửa EngineResponse, lưu DB, đổi chính sách production, cấp quyền dùng dữ liệu hay huấn luyện ML. V4–V7 cần nghiệm thu riêng.
