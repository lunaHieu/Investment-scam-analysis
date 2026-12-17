# Áp dụng baseline ENG01 từ ngày 13/12/2026

**17/12/2026 · [Luồng ENG01 bản 2](../rulebase/v0.3/README.md)** đã hoàn thành [nghiệm thu A1–B5 ngoại tuyến](../../specs/020-core-routing/acceptance-and-next.md) tại `34c38d2`. C–E đã bàn giao ngoại tuyến theo [báo cáo](../../reports/CORE_020_DE_ACCEPTANCE.md), chưa bật luật. MEDIUM tắt ML rõ theo cấu hình → Agent rà trực tiếp. Lỗi ML giữ 07b nếu mức RB còn giá trị. Các quyết định vận hành cũ vẫn có hiệu lực đến khi phát hành riêng.

**Cập nhật 16/12/2026.** Áp dụng [ADD-04](../baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md) cho hồ sơ nhiều nguồn. [Thiết kế v4.1](../specs/eng01/v4.1/README.md) bổ sung hành trình User/Admin, kiểm thử, nghiên cứu và vận hành. Các khác biệt về phiên bản, ngưỡng và giới hạn đầu vào được ghi tại [quyết định hợp đồng](../CONTRACT_DECISIONS.md).

Theo xác nhận của chủ dự án trong cuộc trao đổi ngày 13/12/2026, kế hoạch thực hiện ENG01 áp dụng bộ ENG01_MFI_Addendum_v1.0 (ADD-01, ADD-02, ADD-03).

Các điểm xung đột D01–D09 dùng quyết định trong bộ bổ sung; các phần khác tiếp tục theo ENG01 v3.0. MFI-01 là bối cảnh tích hợp MFI. Kế hoạch dự án ENG01 dùng giám sát phạm vi, mục tiêu và tiến độ.

Policy baseline: eng01-policy-1.0. Adapter baseline: eng01-mfi-adapter-1.0. Các tên phiên bản này xác định thiết kế cần triển khai, không chứng minh artifact hoặc dịch vụ đã tồn tại.

Trạng thái khởi đầu được người dùng xác nhận: chưa có mã nguồn/dữ liệu được chuẩn bị cho dự án. Cấu hình phần cứng, GPU và quỹ thời gian hằng tuần chưa xác định. Tài liệu hiện có là đặc tả và prototype; không được coi là backend hoặc mô hình đã chạy.

Việc áp dụng baseline là quyết định làm việc của chủ dự án. Không ghi nhận thay cho phê duyệt của người rà soát hoặc biên bản nghiệm thu. Không sửa các tệp gốc, các kết quả cũ hoặc trạng thái kiểm thử backend thành PASS.

Đọc 01_KE_HOACH_TRIEN_KHAI.md cho kế hoạch tổng thể; dùng BACKLOG.csv để theo dõi công việc. Kế hoạch này tổ chức triển khai, không thay đổi quy tắc kỹ thuật ADD-01/02/03.
