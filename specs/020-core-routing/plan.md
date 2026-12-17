# 020 · Kế hoạch thực hiện CORE

[Tiêu chí](spec.md) · [Đầu việc](tasks.md) · [Đối chứng đã khóa](../../docs/rulebase/v0.3/08-routing-tests.md)

1. **A — khóa đầu vào và kỳ vọng.** Dùng hai hội thoại tổng hợp độc lập, mỗi hội thoại có bản đối chứng đổi một yếu tố. Một hồ sơ đảo điều kiện rút, một hồ sơ đòi khoản tiếp theo. Ghi mốc từng lượt, locator, chủ thể và phiên bản cấu hình. Tách dữ liệu đầu vào khỏi nhãn và mốc mong đợi. Chuẩn bị kiểm thử hồi quy trước khi sửa logic.
2. **B — hoàn thiện đường chạy.** Dùng lại [chuẩn hóa](../../src/eng01/domain/normalization.py), [phạm vi phát ngôn](../../src/eng01/domain/fin_scope.py) và [ứng viên FIN](../../src/eng01/domain/fin_candidates.py) khi hợp đồng phù hợp. Domain kiểm sự kiện, liên kết, ngoại lệ và điểm. Application điều phối cấu hình, Agent, cổng, lượt và kết quả. Giữ nghiệp vụ thuần, tránh phụ thuộc ngược vào tài liệu. Dùng đầu ra giả lập tại ranh giới ML và nguồn ngoài, ghi số lần gọi. Không giả lập kết quả C01/C02 trong phép thử xuyên suốt.
3. **Đối chiếu.** Chạy cả hai hồ sơ theo từng lượt, kiểm tuyến chuyển từ F05 sang C01/C02 và chiều ngược khi có phản chứng. Đối chiếu các bước với bộ ca G01–G22. Thử cùng MEDIUM ở chế độ bật, tắt rõ, thiếu cấu hình và lỗi nội bộ. Lưu sai lệch theo từng khoản, lý do và bước đầu tiên bị lệch.
4. **Dừng sau A–B.** Chỉ hoàn tất khi các tiêu chí của đặc tả có kết quả tái hiện được, không phát sinh quyền vận hành mới. Kiểm độc lập trước mở rộng. Chỉ mở rộng công cụ khi thiếu phép đo cần thiết. Để T và các luật còn lại cho C–D. Kiểm DB đồng thời, dữ liệu kênh thật và quyền phát hành thuộc giai đoạn sau.

## Kết quả ngày 17/12/2026

A1–B5 đã được nghiệm thu ngoại tuyến tại `34c38d2`. [Nghiệm thu và kế hoạch C–E](acceptance-and-next.md). C–E chờ duyệt, ML tiếp tục hoãn.

## Kiểm tra tại gốc repo

- Hợp đồng tài liệu — `.venv/Scripts/python.exe -B docs/rulebase/v0.3/shadow_contract.py`.
- Chạy test đích và `python scripts/replay_core_020.py`, sau đó `.venv/Scripts/python.exe -m pytest -q -m "not integration"` và `.venv/Scripts/python.exe -m eng01.architecture_check`. Ghi lệnh phát lại hai hồ sơ cùng báo cáo.
- Nếu hồi quy, ngừng đường chạy thử và giữ bản hiện hành. Tách thay đổi theo dữ liệu, logic, điều phối và minh chứng để dễ review.
