# Baseline bổ sung v1.0

Bộ bổ sung đã được chủ đề tài xác nhận áp dụng ngày 13/12/2026, để xử lý xung đột mà không sửa lại toàn bộ tài liệu nguồn. Bản làm việc hiện nằm trong repo.

| Tài liệu | Vai trò |
| --- | --- |
| [00 Đọc trước](00_DOC_TRUOC.md) | Cách áp dụng và giới hạn |
| [01 Quyết định thống nhất](01_QUYET_DINH_THONG_NHAT.md) | Quyết định D01–D09 |
| [02 Hợp đồng tích hợp](02_HOP_DONG_TICH_HOP.md) | EngineResponse, adapter và AnalysisChannel |
| [03 Nghiệm thu và minh chứng](03_NGHIEM_THU_VA_MINH_CHUNG.md) | Điều kiện kiểm tra và báo cáo |
| [04 Phạm vi hồ sơ tình huống](04_PHAM_VI_HO_SO_TINH_HUONG.md) | ADD-04 v1.0, phương án B đã được chủ đề tài chấp thuận; case/hội thoại/sự kiện/snapshot, mock và evaluation |
| [05 Nâng cấp rulebase](05_NANG_CAP_RULEBASE.md) | ADD-05 v1.0, thiết kế 0.2 theo yêu cầu nâng cấp ngày 14/12; D17–D21, chưa activation runtime |
| [06 Chỉ số ngữ cảnh](06_AGENT_CONTEXT_PILOT.md) | ADD-06, phương án B ngoại tuyến cho 010 V1–V3 |
| [Acceptance tracker](ACCEPTANCE_TRACKER.md) | Bản xem 58 ca; nguồn theo dõi là CSV cùng tên |
| [Claim register](CLAIM_REGISTER.md) | Tuyên bố và tình trạng minh chứng |
| [Examples](examples/) | Fixture JSON giả lập cho adapter |
| [Validation report gốc](VALIDATION_REPORT.md) | Kiểm tra bộ bổ sung khi được tạo; không phải kiểm thử backend |
| [Source manifest gốc](SOURCE_MANIFEST.json) | Phiên bản 14 tài liệu đầu vào |

ADD-01/02/03 được mang vào từ bộ bổ sung đã chốt; ADD-04 được tạo mới trong repo ngày 13/12/2026 theo xác nhận của chủ đề tài. Khi phát triển hồ sơ tình huống, áp dụng bảng D10–D16 tại ADD-04; D01–D09 và các bất biến ADD-01/02/03 vẫn giữ. Những nhắc tới bản Word/HTML trong nội dung mô tả bộ xuất trước đây; repo sử dụng Markdown. Không thay đổi trạng thái nghiệm thu khi chỉ chuyển định dạng hoặc chốt phạm vi; 16 ca CAS-AT là định nghĩa bổ sung chưa chạy, không thay 58 ca ADD-03.

[Trở về mục lục](../README.md).

ADD-05 ghi thay đổi rulebase được thực hiện theo yêu cầu chủ dự án ngày 14/12/2026: áp dụng D17–D21 trong thiết kế; không đổi score thresholds/delta baseline hoặc trạng thái nghiệm thu. Source/quality/evaluation và quyền activation được tách rõ trong tài liệu đó.
