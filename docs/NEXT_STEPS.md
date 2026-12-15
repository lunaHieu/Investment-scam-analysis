# Thứ tự ưu tiên triển khai ENG01

**Cập nhật 16/12/2026 theo [v4.1](specs/eng01/v4.1/README.md).** Bắt đầu bằng detector có ca đối chứng, BE-11 cho Cổng 1 và BE-10 cho trace từng lượt. Khi thử hai chủ hồ sơ, cần BE-08 kiểm quyền trước khi mở lịch sử, phản hồi và export. Đợt kế tiếp nối U03 → A13 → U03 để người dùng xem kết luận trên đúng phiếu. Kế hoạch chọn model vẫn chờ bàn giao.

Ngày 13/12/2026: chủ đề tài đã chấp thuận phương án B tại [ADD-04](baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md). Phía ML đã được báo tìm dataset; chưa có bàn giao dữ liệu/model được xác minh. Worktree hiện tại tiếp tục phần không ML, chưa acquisition/train. [Kế hoạch điều chỉnh](superpowers/plans/2026-12-13-eng01-project-execution.md) và chặng B0–B4 của ADD-04 xác định thứ tự làm việc.

Trước khi tiếp tục detector/ML, áp dụng [bốn ADR lựa chọn kỹ thuật](adr/README.md) và [audit rulebase](reviews/2026-12-13-rulebase-audit.md). Phần thiết kế/protocol đã chốt, phần xác nhận chất lượng còn chờ dữ liệu/evaluation. Ưu tiên rule card/ngữ cảnh/negative cases và review severity; không bật rule chỉ vì đã có tên trong catalog.

Đã bắt đầu B0 tại [Feature 002](../specs/002-case-input-contracts/spec.md): contract input case/messages/events/snapshot, giới hạn, provenance/UNKNOWN và boundary relation output. [Báo cáo](../reports/CASE_INPUT_CONTRACTS.md) phân biệt phần đã kiểm chứng và runtime còn thiếu. B1 vẫn là lõi đơn trước khi nối case end-to-end; CAS-03–08 theo dõi normalize/relations/persistence/UI/evaluation/integration. Live fetch, live registry và bank connector là optional.

## Các chặng triển khai

Tra [danh sách đầy đủ phần còn thiếu theo bốn mức ưu tiên](planning/UU_TIEN_PHAN_CON_THIEU.md) để chọn đầu việc cụ thể, xem điều kiện bắt đầu và cách kiểm tra từng đầu ra.

Chủ đề tài sẽ chọn model sau. Dùng bảng này để lấy việc từ [backlog](planning/BACKLOG.md). Cột cuối là kết quả cần kiểm tra khi triển khai. Các phần của cùng một task có thể hoàn thành ở các mốc khác nhau. Xem [đối chiếu ENG02 và ENG03](proposals/2026-12-15-doi-chieu-pipeline-eng02-eng03.md) để tra nguồn và ví dụ.

| Ưu tiên | Chặng và đầu việc | Kết quả cần kiểm tra |
| --- | --- | --- |
| 1 · Lõi đơn | B1. Dùng lại [normalizer đã kiểm thử](../reports/INPUT_NORMALIZATION.md). Hoàn thiện rule card và ca đối chứng trước khi nối detector FIN/URL với Cổng 1 trong application service. Phần liên quan ở RUL-01–03, CORE-02, CORE-04 và BE-03. | Qua cùng endpoint, phân biệt input sai, thiếu ngữ cảnh và cần model nhưng chưa có artifact. Kiểm cả URL nhúng và tín hiệu FIN trong text ngắn. |
| 2 · Bằng chứng đến giao diện | B1. CORE-05, FE-02, BE-06. Nối trạng thái, lý do, source và offset do backend cấp với màn hình kết quả. Sau luồng đơn mới dùng lại validation cho batch và export (BE-04, FE-03). | Thử cặp lời mời nộp phí/bài cảnh báo trích dẫn cùng câu. Chọn đúng đoạn gốc, phân biệt từng lần xuất hiện URL. Kiểm quyền truy xuất và TTL khi đọc lại. |
| 3 · Hồ sơ nhiều tin | B2. CAS-03 → CAS-04, đồng thời chuẩn bị CAS-05 theo contract. Nối timeline CAS-06 khi nguồn, relation và snapshot có thể truy lại. | Mỗi observation trỏ về đúng tin. Giữ UNKNOWN khi thiếu thứ tự. Bổ sung tin sinh revision có lineage, gửi lặp cùng yêu cầu giữ đúng tính idempotent. |
| 4 · Xác minh và hướng dẫn | B1–B2. Chuẩn bị question bank, fact mapping và mẫu đã duyệt song song từ ưu tiên 2. Nối luồng sửa đáp án, P2, KN và fallback khi có service phiên (RUL-04, AGK-01–07, BE-05, FE-05). | Kiểm sửa đáp án, fact trùng, tối đa ba câu, P2 null khi ABSTAINED, mẫu bị thu hồi và quota khi timeout. Dùng fixture trong kiểm thử cho nhánh cần P1 số. |
| 5 · Đánh giá hồ sơ | B3. Soạn ca E2 và expected từ B1, chạy lại theo từng prefix khi CAS-03–06 sẵn sàng (VAL-01, CAS-07). E3 cần căn cứ được người rà soát gán nhãn. | Ghi tin đầu tiên tạo cảnh báo, đoạn làm căn cứ, cảnh báo nhầm và số ca thiếu tín hiệu. Chỉ cung cấp các tin đã có ở prefix đang xét. Ghi loại dữ liệu và mẫu số trên từng bảng kết quả. |
| 6 · Bàn giao MFI | B4. Chuẩn bị mapping/fixture INT-01 khi contract ổn định. Nối adapter và xác minh với phía nhận ở INT-02–03, CAS-08. | Kiểm offset UTF-16, quy ước null/rỗng khi ABSTAINED và LLM cục bộ tắt. Ghi riêng kết quả kiểm contract cục bộ và lần đối soát hai đầu. |

**Mốc phụ thuộc model.** Khi có quyết định chọn model và bàn giao hợp lệ, kiểm quyền, checksum, split theo nhóm, preprocessing, nhãn, calibrator, artifact hash và profile hỗ trợ. Khi đó mới nối scoring, kiểm Cổng 2 bằng đầu ra thực, đo E1/calibration/coverage và hiển thị số liệu trong Model Inspector. Trong thời gian chờ, các ưu tiên 1–5 có thể triển khai và kiểm tra những nhánh độc lập nêu trên. Thứ tự thực nghiệm và điều kiện chọn ứng viên nằm trong [ADR](adr/README.md).

Chín phần chính của dự án: nền tảng; dữ liệu/MLOps; Rulebase; CORE; BE; Agent/Knowledge; FE; kiểm thử/thực nghiệm; adapter NCKH. Rulebase quản lý định nghĩa/config/source/version; CORE và Agent thực thi các nhóm luật tương ứng.
