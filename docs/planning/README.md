# Kế hoạch triển khai

**Cập nhật kế hoạch 17/12/2026:** [Kế hoạch đầy đủ bốn khối, 13 block, chờ duyệt; thay ưu tiên cắt phạm vi theo ngày MVP.](AI_AGENT_DELIVERY_PLAN.md)


Từ ngày 13/12/2026, theo dõi công việc tại đây thay cho thư mục kế hoạch ngoài repo.

- [Baseline áp dụng](00_AP_DUNG_BASELINE.md).
- [ADD-04 — Phạm vi hồ sơ tình huống đã chấp thuận](../baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md): chặng B0–B4 và ca nghiệm thu bổ sung; chưa đổi trạng thái các đầu việc cũ.
- [Kế hoạch theo phần chính và giai đoạn](01_KE_HOACH_TRIEN_KHAI.md).
- [Kế hoạch thực hiện điều chỉnh — ML tạm hoãn](../superpowers/plans/2026-12-13-eng01-project-execution.md).
- [Backlog hiện hành](BACKLOG.md), bản xem của [BACKLOG.csv](BACKLOG.csv); [traceability](AI_AGENT_TRACEABILITY.csv) map 78 đầu việc hiện có vào block. Trạng thái chỉ đổi theo minh chứng thực thi.
- [Ưu tiên và tiêu chí nghiệm thu](UU_TIEN_PHAN_CON_THIEU.md) · [Feature 003 về vận hành](../../specs/003-pipeline-operations/spec.md) · [Feature 003 về điều phối phân tích](../../specs/003-analysis-orchestration/spec.md).
- [Feature 002 — Case input contracts](../../specs/002-case-input-contracts/spec.md), [kiểm chứng và ảnh hưởng đến phần đã làm](../../reports/CASE_INPUT_CONTRACTS.md).
- [Việc tiếp theo trong môi trường đã setup](../NEXT_STEPS.md).

Chín phần chính: nền tảng, dữ liệu/MLOps, Rulebase, CORE, BE, Agent/Knowledge, FE, kiểm thử/thực nghiệm và tích hợp MFI. Phân biệt khung module đã tạo với tính năng đã hoàn thành theo definition of done.

Đường dẫn trong `evidence_path` được tính từ gốc repo. CSV là nguồn cập nhật; sau khi sửa, chạy `python scripts/sync_doc_tables.py` từ gốc repo để tạo lại các bản xem Markdown.

[Trở về mục lục](../README.md).
