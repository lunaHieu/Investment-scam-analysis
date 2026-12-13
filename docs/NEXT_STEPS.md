# Việc tiếp theo sau Feature 001

Ngày 13/12/2026: chủ đề tài đã chấp thuận phương án B tại [ADD-04](baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md). Phía ML đã được báo tìm dataset; chưa có bàn giao dữ liệu/model được xác minh. Worktree hiện tại tiếp tục phần không ML, chưa acquisition/train. [Kế hoạch điều chỉnh](superpowers/plans/2026-12-13-eng01-project-execution.md) và chặng B0–B4 của ADD-04 xác định thứ tự làm việc.

Trước khi tiếp tục detector/ML, áp dụng [bốn ADR lựa chọn kỹ thuật](adr/README.md) và [audit rulebase](reviews/2026-12-13-rulebase-audit.md). Phần thiết kế/protocol đã chốt, phần xác nhận chất lượng còn chờ dữ liệu/evaluation. Ưu tiên rule card/ngữ cảnh/negative cases và review severity; không bật rule chỉ vì đã có tên trong catalog.

Đã bắt đầu B0 tại [Feature 002](../specs/002-case-input-contracts/spec.md): contract input case/messages/events/snapshot, giới hạn, provenance/UNKNOWN và boundary relation output. [Báo cáo](../reports/CASE_INPUT_CONTRACTS.md) phân biệt phần đã kiểm chứng và runtime còn thiếu. B1 vẫn là lõi đơn trước khi nối case end-to-end; CAS-03–08 theo dõi normalize/relations/persistence/UI/evaluation/integration. Live fetch, live registry và bank connector là optional.

1. Source/NormalizedTextContext và normalizer/mapping đã có kiểm thử độc lập; xem [Feature 001](../specs/001-input-normalization/spec.md) và [báo cáo](../reports/INPUT_NORMALIZATION.md). API analyze chưa dùng normalizer, vẫn trả MODEL_UNAVAILABLE.
2. Chốt feature contract runtime/inference port và wiring service; xử lý Cổng 1 sau normalize/extract, lỗi thiếu artifact khi cần inference. Không mở endpoint inject score.
3. Triển khai từng FIN/URL detector với source/config/version và mẫu phủ định/cảnh báo/trích dẫn; chưa đủ điều kiện thì giữ tắt. Bộ mẫu rules độc lập với dataset train đang chờ.
4. Tiếp tục API/persistence/TTL, FE input/error/result, batch validation/export theo contract. Test double/fixture chỉ trong harness hoặc chế độ phát triển có nhãn, không thay score runtime.
5. Chuẩn bị question bank/state machine/P2 thuần và KN/template/fallback; luồng có P1/P2 số thật chờ model.
6. Khi phía ML bàn giao, kiểm tra quyền/checksum/data/split/calibrator/artifact/preprocessing/label mapping và supported profiles trước tích hợp. URL_ONLY/tiếng Việt cần đánh giá riêng; không phục hồi URL anonymize hoặc suy capability từ prototype.

Chín phần chính của dự án: nền tảng; dữ liệu/MLOps; Rulebase; CORE; BE; Agent/Knowledge; FE; kiểm thử/thực nghiệm; adapter NCKH. Rulebase quản lý định nghĩa/config/source/version; CORE và Agent thực thi các nhóm luật tương ứng.
