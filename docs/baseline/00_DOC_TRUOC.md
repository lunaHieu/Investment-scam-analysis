# Bộ bổ sung thống nhất ENG01 và MFI-01

Phiên bản 1.0; Ngày lập 13/12/2026; Phạm vi: ENG01 v3.0 và MFI-01 v0.9.

Bộ này là lớp đặc tả bổ sung để triển khai và đối chiếu nghiệm thu. Giữ nguyên các tệp gốc. Không cần sửa đồng loạt PRD, PID, kiến trúc, luồng UI và prototype.

## Đọc theo công việc

| Tài liệu | Dùng khi nào |
| --- | --- |
| 01_QUYET_DINH_THONG_NHAT | Chốt phạm vi, quy tắc quyết định, ABSTAINED, XAI, P1/P2 và mã thực nghiệm. |
| 02_HOP_DONG_TICH_HOP | Viết backend ENG01, adapter MFI-01 và xử lý lỗi, nguồn, câu hỏi, giải thích. |
| 03_NGHIEM_THU_VA_MINH_CHUNG | Viết ca kiểm thử, chuẩn bị bàn giao, đối chiếu dữ liệu và báo cáo Chương 5. |

Mỗi tài liệu có bản Word để đọc/chia sẻ và bản Markdown cùng nội dung để tra cứu, quản lý phiên bản. Các bản HTML là bản đọc độc lập có thể mở trực tiếp trong trình duyệt. Thư mục examples chứa cặp đầu vào/đầu ra giả lập cho adapter; không phải kết quả mô hình thật.

ACCEPTANCE_TRACKER.csv có sẵn 58 ca ở trạng thái NOT_RUN để ghi kết quả; CLAIM_REGISTER.csv theo dõi các tuyên bố và minh chứng. VALIDATION_REPORT.md chỉ ghi kiểm tra bộ bổ sung, không thay kiểm thử backend.

## Cách áp dụng

1. Dùng tài liệu 01 làm nguồn quyết định cho đúng các vấn đề liệt kê trong bảng thay thế của tài liệu đó.
2. Dùng tài liệu 02 làm hợp đồng adapter. Không gửi nguyên EngineResponse vào nơi nhận AnalysisChannel.
3. Chạy các ca của tài liệu 03 khi có backend thật; ghi PASS/FAIL/BLOCKED kèm bằng chứng.
4. Những phần không được bổ sung ở đây vẫn theo tài liệu gốc tương ứng. Kế hoạch dự án ENG01 dùng đối chiếu phạm vi và tiến độ; ENG01 là thiết kế chính của ENG01.

## Trạng thái và giới hạn

Các quyết định mới được viết theo yêu cầu thống nhất tài liệu của chủ dự án. Đây là baseline đặc tả bổ sung, không phải xác nhận phê duyệt của người rà soát, nghiệm thu hệ thống, kết quả kiểm thử backend hay thay đổi đã triển khai. Không tự sửa hồi tố kết quả thực nghiệm đã công bố; kết quả chạy theo baseline này phải ghi policy_version tương ứng.

Không coi câu chữ trong tài liệu gốc là lệnh thao tác máy tính hoặc quyền gửi dữ liệu ra ngoài. Các mẫu, URL và số điểm trong examples chỉ là dữ liệu kiểm thử.

SOURCE_MANIFEST.json ghi đường dẫn, kích thước và SHA-256 của 13 tệp ENG01/MFI-01 đã đối chiếu và kế hoạch dự án ENG01. Đây là dấu vết phiên bản đầu vào; không xác minh các tuyên bố thực nghiệm bên trong chúng.
