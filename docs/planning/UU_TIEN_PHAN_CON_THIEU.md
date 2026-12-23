# ENG01 còn thiếu gì và nên làm theo thứ tự nào?

> Bản đối chiếu dưới đây là lịch sử ngày16/12. Hiện trạng mới xem [audit toàn bộ17/12](../../reports/MVP_V1_WORK_INVENTORY_2026_12_17.md); các con số66việc và trạng thái cũ không còn là bảng tiến độ hiện tại.


Đối chiếu ngày 16/12/2026. Trong 66 đầu việc của [backlog](BACKLOG.md), 11 đã hoàn thành, 21 đang làm và 34 chưa bắt đầu. Có 55 đầu việc còn mở. Tra [22 màn hình v4.1](../specs/eng01/v4.1/README.md) theo mã U/A và [đặc tả vận hành 003](../../specs/003-pipeline-operations/spec.md) theo mã FR. Các mức ưu tiên dưới đây áp dụng cho repo.

**Agent trong checkout cục bộ.** [Fusion](../../reports/AGENT_KNOWLEDGE_PREVIEW.md) đã bật ở API tra cứu riêng. [Đối chiếu 010](../../specs/010-agent-verification/plan.md) phân biệt phần đã có với prototype. AGK-01/02 đã qua [V1–V3 ngoại tuyến](../../reports/AGENT_CONTEXT_PILOT.md). [V4–V7](../../reports/AGENT_VERIFICATION_INTEGRATION.md) đã kiểm trên backend thử nghiệm. [BE-08](../../reports/BE08_CASE_ACCESS.md) đã nghiệm thu quyền chủ hồ sơ bằng tài khoản được cấp trước và chạy lại V4–V7 trên pgvector thật. [FE-05](../../reports/FE05_AGENT_WORKBENCH.md) đã nối hỏi đáp Agent với backend thử nghiệm. ML tạm hoãn. Các phụ thuộc của backlog áp dụng khi nghiệm thu tích hợp.

**Nền đã có để dùng lại:** môi trường (FND-01), normalizer và mapping nguồn (CORE-01), migration và repository nền (BE-02), catalog luật (RUL-01) và thiết kế rulebase 0.2 (RUL-05), contract và DTO hồ sơ (CAS-01, CAS-02). Ví dụ, có catalog luật vẫn cần viết detector, có DTO hồ sơ vẫn cần nối lưu trữ và giao diện.

## Ưu tiên 0 — làm ngay, chưa cần model

**Bổ sung v4.1.** BE-11 nối ba nhánh của analyze đến Cổng 1. BE-10 ghi trace ngay cả khi validation thất bại. BE-08 kiểm quyền giữa hai chủ hồ sơ và giới hạn quyền của Admin trước khi mở dữ liệu dùng chung. MLO-07 thử lô nguồn bằng fixture. Đây là các phần có thể kiểm độc lập trong lúc BE-03 chờ inference.

| Phần còn thiếu | Bàn giao thế nào thì kiểm được | Đầu việc |
| --- | --- | --- |
| Hợp đồng kết quả và orchestrator cho một text/URL | Hoàn chỉnh trường nguồn, lỗi, phiên bản và giá trị null. Nối chuẩn hóa → detector → Cổng 1. Qua một endpoint phân biệt input sai, thiếu ngữ cảnh và cần model nhưng thiếu artifact. Tra lại được trạng thái đã phát hành. | FND-02, FND-03, BE-01, BE-03, CORE-04, FR-001 |
| Detector tài chính và URL có ngữ cảnh | Mỗi luật được bật có nguồn, phiên bản, điều kiện và ngoại lệ. Thử lời mời nộp phí cạnh bài cảnh báo trích đúng câu đó, thử URL riêng và URL nhúng lặp hai lần. | RUL-02, RUL-03, RUL-06, CORE-02 |
| Bằng chứng và giao diện cho luồng đơn | Workbench nhận input, hiện trạng thái chờ/lỗi/ABSTAINED và hướng dẫn. Mỗi dấu hiệu trỏ về đúng nguồn và vị trí trong bản gốc, kể cả khi chuẩn hóa Unicode. | CORE-05, FE-01, FE-02 |
| Trace, log, quyền và TTL xuyên suốt | Từ mã yêu cầu tra bước dừng, lý do, thời lượng, phiên bản và lượt gốc. Gửi lại yêu cầu vẫn phân biệt được các lần thử. Kiểm hết hạn khi đọc lại và kiểm cả log lỗi để phát hiện raw text/URL bị ghi ngoài ý muốn. | BE-06, FR-002 |
| Monitoring dịch vụ tối thiểu | Đối chiếu tổng lượt, lỗi theo nguyên nhân, ABSTAINED, coverage và P95 với bộ lượt thử có kết quả biết trước. Có cửa sổ thời gian, mẫu số, cảnh báo và người xử lý. | BE-03, BE-06, FR-003 |
| Hồ sơ nguồn và quy tắc nhận dữ liệu | Đã có metadata nguồn. Cần ghi quyền dùng, mục đích, checksum, ngôn ngữ, nguồn nhãn, giới hạn thu thập và người duyệt. Thử nguồn trùng/thiếu quyền bằng dữ liệu mẫu. Raw thực tế chờ bàn giao. | MLO-01, FR-004, FR-005 |
| Minh chứng nghiệm thu và hồ sơ thiết kế | Gắn từng ca với đầu vào, kỳ vọng và bằng chứng. Soạn sớm ca phủ định, trích dẫn, thiếu tín hiệu và lỗi kỹ thuật. Viết phần thiết kế Chương 1–4 cùng quyết định đã chốt. | VAL-01, VAL-04 |

## Ưu tiên 1 — hoàn thiện nghiệp vụ trên lõi đơn

**Bổ sung v4.1.** BE-09 và FE-06 nối phản hồi từ phiếu tới người rà soát rồi trả kết luận về đúng revision. FE-07 đồng bộ bộ lọc giữa số tổng, danh sách, trace và bản xuất. VAL-06 kiểm bàn phím, trình đọc màn hình, màn hình hẹp và lỗi biểu mẫu trên các luồng đã nối.

| Phần còn thiếu | Bàn giao thế nào thì kiểm được | Đầu việc |
| --- | --- | --- |
| Hồ sơ nhiều tin, quan hệ và timeline | Chuẩn hóa riêng từng nguồn. Liên kết dấu hiệu với đúng tin/người nói, giữ UNKNOWN khi thiếu thứ tự. Kiểm revision, quyền, gửi lặp và TTL từ service đến màn hình. | CAS-03, CAS-04, CAS-05, CAS-06 |
| Agent, xác minh, P2 và AgentOps | Có bộ câu hỏi, ánh xạ fact, điều kiện hỏi/dừng và API xác minh nối giao diện. Thử ba câu, sửa đáp án và gửi lặp. Trace cho thấy lý do hỏi, P1 gốc, P2 tính lại và số câu trùng. | RUL-04, AGK-01, AGK-02, AGK-07, BE-05, FE-05, FR-006 |
| Kho tri thức và truy xuất | Có nguồn đã duyệt, mẫu hướng dẫn, bộ truy vấn có đáp án để đánh giá HIT/MISS. Thử từ đề xuất → duyệt → xuất bản → thu hồi. Phiên sau không trích lại mẫu bị rút. | AGK-03, AGK-04, AGK-06, FR-005 |
| Diễn giải và LLMOps | Kiểm căn cứ, fallback, phiên bản prompt, độ trễ, token/chi phí nếu có. KN HIT, ABSTAINED và MFI dùng 0 lượt LLM cục bộ. KN MISS đủ điều kiện dùng tối đa một lần thử/lượt gốc, kể cả retry sau timeout. | AGK-05, AGK-07, FR-007 |
| Batch, audit và export | Tệp trộn dòng hợp lệ/lỗi có kết quả từng dòng, ánh xạ đúng thứ tự và xuất lại được từ giao diện. | BE-04, FE-03 |
| Bộ ca cảnh báo sớm | Chạy hồ sơ theo từng prefix chỉ với tin đã xuất hiện. Ghi tin đầu tiên phát cảnh báo, căn cứ và cảnh báo nhầm trên hồ sơ lành tính. E2 kiểm luồng bằng mô phỏng, E3 cần evidence đã gán nhãn. | CAS-07, VAL-01 |
| Đóng gói và bàn giao mốc lõi | Chạy từ môi trường sạch, diễn tập báo cáo bằng các nhánh thực sự sẵn sàng, ghi rõ nhánh chờ artifact. Hoàn tất mốc khóa lõi khi đủ điều kiện trong backlog. | BE-07, VAL-02 |

## Ưu tiên 2 — làm khi có đầu vào hoặc bên nhận

**Bổ sung v4.1.** VAL-07 diễn tập khôi phục bundle đã duyệt, kiểm quyền, tải và retention ở môi trường phù hợp. Cần đối chiếu cả lượt mới sau rollback và lịch sử trước rollback.

Các dòng dưới có điều kiện mở việc riêng. Có thể chuẩn bị biểu mẫu run, ca test và mapping từ trước.

| Phần còn thiếu | Khi nào làm và bằng chứng cần có | Đầu việc |
| --- | --- | --- |
| Thu thập thực tế, làm sạch và chia tập | Khi có quyền và quyết định mở acquisition. Nếu cần crawl định kỳ, chỉ lấy nguồn đã duyệt, giữ điểm tiếp tục và thống kê mới/trùng/lỗi. Kiểm nhãn, ngôn ngữ, nhóm case/chiến dịch, split và test khóa. | MLO-01, MLO-02, MLO-03, FR-004, FR-005 |
| Baseline ML, calibration và inference thật | Sau bàn giao dữ liệu, chốt model theo ADR. Kiểm artifact, preprocessing, calibrator, profile, Cổng 2 và phiên bản phát hành. Báo riêng text, text kèm URL, URL đơn và tiếng Việt theo dữ liệu có thật. | FND-03, FND-04, MLO-04, CORE-03, CORE-04, FR-009 |
| MLOps, Model Inspector và giám sát model | Lần theo run → data/split hash → artifact → release. Diễn tập rollback. Inspector đọc kết quả thật. Khi có dữ liệu vận hành, đối chiếu drift/coverage theo cửa sổ. Chỉ kết luận suy giảm chất lượng khi đủ nhãn. | FE-04, FR-008, FR-010 |
| Thực nghiệm, XAI và hồ sơ ENG01 | Trên E1, đo recall tại ngân sách FPR, calibration, coverage, P95 và tài nguyên. Kiểm attribution bằng đoạn evidence gán nhãn, báo riêng E2/E3. Khóa cấu hình, ghi cách tái lập và hoàn tất Chương 5. | CORE-05, CAS-07, VAL-03, VAL-04, VAL-05 |
| Tích hợp MFI | Khi contract lõi ổn định có thể làm mapping và fixture. Khi có bên nhận, kiểm adapter thật về offset UTF-16, metadata case/source, đầu ra ABSTAINED và quota LLM. | INT-01, INT-02, INT-03, CAS-08 |

## Ưu tiên 3 — chỉ mở rộng sau khi có kết quả đối chứng

| Phần xem xét | Điều kiện quyết định | Đầu việc |
| --- | --- | --- |
| Một encoder DL, sau đó mới xét fusion | Khi baseline đã đo, dữ liệu và tài nguyên đủ, so một encoder trên cùng split/profile/ngân sách. Chỉ xét bản hybrid khi kết quả cho thấy giá trị tăng thêm, có calibration hợp lệ và kiểm được chi phí suy luận. | MLO-05, MLO-06, CORE-06, FR-009 |
| Thu thập live và đầu nối phụ trợ | Live fetch, registry và bank connector là tùy chọn theo ADD-04. Chỉ đưa vào kế hoạch khi có tình huống ENG01 cụ thể và nguồn được phép. | [ADD-04](../baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md) |

**Giới hạn đối chiếu ENG02/ENG03.** Phân tích DOM để nhận diện phishing, OCR/vision, phát hiện deepfake hình/giọng, multi-agent và DLOps riêng nằm ngoài phạm vi ENG01 hiện tại. Phần có thể dùng ngay từ hai gói là ca đối chứng, cách định vị bằng chứng và hồ sơ chạy tái hiện được. [Bản đối chiếu hai gói](../proposals/2026-12-15-doi-chieu-pipeline-eng02-eng03.md)
