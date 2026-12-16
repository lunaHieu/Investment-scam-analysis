# Feature Specification: Vận hành và truy vết pipeline ENG01

**Feature** `003-pipeline-operations` · **Created** 15/12/2026 · **Status** Draft

**Mục tiêu.** Khi một lượt phân tích dừng, người vận hành cần biết nó dừng ở bước nào, vì sao và phiên bản nào đã xử lý. Khi có đề nghị đưa dữ liệu, tri thức hoặc model mới vào sử dụng, người duyệt cần lần được về nguồn và minh chứng đánh giá. Hai nhu cầu này dùng chung quy ước truy vết nhưng có vòng đời riêng.

## User Scenarios & Testing

Cập nhật 16/12/2026 theo [thiết kế ENG01 v4.1](../../docs/specs/eng01/v4.1/README.md). Các mã U/A là màn hình tham chiếu. Các yêu cầu dưới đây mô tả hành vi cần kiểm trên dịch vụ.

| Thứ tự | Người dùng và giá trị | Kịch bản nghiệm thu độc lập |
| --- | --- | --- |
| 1 · B1, làm ngay | Người vận hành giải thích được một lượt phân tích kể cả khi chưa có model. | Gửi riêng input sai, text ngắn thiếu ngữ cảnh và input hợp lệ cần suy luận khi thiếu artifact. Tra mã yêu cầu để thấy lần lượt lỗi validation, ABSTAINED do Cổng 1 và MODEL_UNAVAILABLE. Mỗi lượt có đúng một kết cục, kể cả khi chưa tạo assessment. |
| 2 · B1, song song | Người quản lý dữ liệu lập được hồ sơ nguồn trước khi cho phép thu thập. | Dùng bộ nguồn mẫu gồm một nguồn có quyền sử dụng, một bản trùng và một nguồn thiếu quyền. Chạy lại cùng lô, đối chiếu số mới/trùng/bị chặn và trạng thái duyệt. Có thể kiểm bằng bản ghi ngoại tuyến. |
| 3 · B1–B2 | Người rà soát Agent giải thích được vì sao hệ thống hỏi, dừng hỏi, chọn mẫu hướng dẫn hoặc dùng dự phòng. | Trên ca mô phỏng, sửa một đáp án, gửi xác nhận lặp, thử KN HIT, KN MISS đủ nguồn và timeout. Đối chiếu P1 gốc, phiên bản P2, số câu, lượt gọi thực tế và căn cứ của hướng dẫn. |
| 4 · B3, khi có bàn giao | Người phụ trách ML so ứng viên với baseline và quyết định có phát hành cho từng profile hay không. | Dùng hồ sơ phát hành mẫu để kiểm luồng duyệt và quay lui. Để kết luận chất lượng, cần kết quả trên dữ liệu có quyền và tập test khóa. Thiếu kết quả cho URL_ONLY thì profile này vẫn chưa đủ điều kiện phát hành. |

### Kịch bản bổ sung từ v4.1

5. **Chủ hồ sơ và người rà soát (U03, U04, A13).** Chủ hồ sơ gửi phản hồi tự nguyện. Người có quyền xử lý ghi lý do và kết luận. Khi mở lại phiếu, chủ hồ sơ thấy trạng thái RESOLVED của đúng lượt. Kiểm thêm hai người cùng xử lý một revision, một người khác thử đọc phiếu và một lượt gửi lặp.
6. **Người vận hành (A01–A05, A16–A17).** Chọn cùng khoảng thời gian, nhóm lượt chạy và bản KB trên biểu đồ, danh sách và bản xuất. Mở một lượt để đối chiếu bước cha, lý do dừng và dữ liệu bị lược. Thử một cửa sổ chỉ có kịch bản mô phỏng.
7. **Người duyệt tri thức (A10–A12).** Chạy kiểm thử một bản nháp rồi sửa điều kiện áp dụng. Thử phát hành lại trước và sau kiểm thử mới. Thu hồi nguồn giữa phiên rồi yêu cầu hướng dẫn tiếp theo.

### Edge Cases

- Nguồn trả giới hạn tần suất hoặc tạm ngừng giữa lô. Lần chạy sau tiếp tục từ mục đã xác nhận, ghi riêng phần chưa lấy được. Một lỗi thu thập ngoại tuyến không làm gián đoạn luồng phân tích online.
- Người dùng gửi lại yêu cầu trong lúc lượt giải thích đang chờ. Các lần thử cùng lượt gốc dùng chung ngân sách, kể cả khi nhà cung cấp hết thời gian phản hồi.
- Raw input hết TTL trong lúc rà soát. Người có quyền vẫn đối chiếu được trạng thái và phiên bản theo chính sách lưu metadata, giao diện báo rõ đoạn gốc đã hết hạn.
- Cửa sổ giám sát không có lượt chấm điểm hoặc chưa có nhãn đối chứng. Báo số mẫu bằng 0 hoặc thiếu nhãn và để trống chỉ số không tính được.

## Requirements

### Functional Requirements

| Mã | Yêu cầu có thể kiểm chứng |
| --- | --- |
| FR-001 · Orchestrator | Tầng application điều phối validation → chuẩn hóa và trích dấu hiệu → Cổng 1 → suy luận khi có artifact đúng profile → Cổng 2 và policy → bằng chứng/hướng dẫn. Ghi bước dừng, lý do và các bước thực sự đã chạy. Luật HIGH áp dụng theo policy, P1 đã phát hành bất biến. Adapter MFI giữ quyền điều phối liên engine ở phía MFI. |
| FR-002 · Trace và log | Một mã tương quan nối các bước trong một yêu cầu. Khi đã có assessment, liên kết mã lượt gốc, revision, bước cha, thời điểm, thời lượng, trạng thái, mã lý do và phiên bản policy/model/KB áp dụng. Mỗi lượt thử lại phân biệt được với một lượt phân tích mới. Giới hạn log ở metadata theo vai trò. Loại text, URL gốc, prompt, câu trả lời nguyên văn, credential và định danh cá nhân khỏi log, trace và nhãn metric. |
| FR-003 · Monitoring | Theo cửa sổ thời gian và profile, hiển thị tổng lượt, số lỗi từng loại, tỷ lệ ABSTAINED theo cổng, độ phủ quyết định, độ trễ P95 và cỡ mẫu. Mỗi tỷ lệ ghi tử số, mẫu số và phạm vi. Tách lỗi hạ tầng khỏi kết quả nghiệp vụ. Với ngưỡng cảnh báo đã cấu hình, người vận hành thấy cửa sổ vi phạm, người phụ trách, trace mẫu được phép xem và trạng thái xử lý. |
| FR-004 · Thu thập/crawl | Chủ dữ liệu đăng ký nguồn, mục đích (nghiên cứu hoặc tri thức), quyền sử dụng, giới hạn truy cập, lịch và điều kiện dừng. Chỉ thu từ nguồn đã duyệt trong phạm vi cho phép. Lưu mã nguồn, thời điểm lấy, phiên bản/checksum, số mới/trùng/lỗi và điểm tiếp tục. Chạy lại cùng phiên bản giữ nguyên số mục duy nhất. URL do người dùng gửi vào analyze chỉ đi qua luồng phân tích đã duyệt. |
| FR-005 · Duyệt dữ liệu và tri thức | Kiểm ngôn ngữ, miền đầu tư, nguồn nhãn, dữ liệu nhận diện cá nhân, trùng lặp và quyền trước khi nhận vào tập nghiên cứu. Nội dung dùng cho hướng dẫn qua trạng thái chờ duyệt → duyệt → xuất bản, có thể thu hồi. Khi thu hồi, chặn sử dụng mục đó cho hướng dẫn tiếp theo và giữ dấu vết phiên bản. Dữ liệu thu thập, tri thức và feedback có mục đích sử dụng riêng. |
| FR-006 · AgentOps | Ghi mã câu hỏi, lý do chọn/dừng, mã fact đã xác nhận, revision và nguồn dữ kiện. Tối đa ba câu phù hợp mỗi phiên. Khi sửa đáp án, tính lại P2 shadow từ các fact hiện hành, mỗi fact tính một lần, UNKNOWN/SKIPPED không cộng điểm. ABSTAINED giữ P2 null. Báo tỷ lệ câu hỏi trùng và số lần chạm giới hạn trên bộ ca đánh giá. |
| FR-007 · LLMOps | KN HIT dùng mẫu đã duyệt. KN MISS chỉ được thử diễn giải khi người dùng yêu cầu, đủ nguồn, đủ điều kiện theo policy và còn quota. Ghi phiên bản mẫu/prompt/provider, mã nguồn dẫn, số lần thử, độ trễ, kết cục và lý do fallback. Báo token/chi phí theo số liệu sẵn có, đánh dấu thiếu khi provider không trả. Tối đa một lần thử mỗi lượt gốc, tính cả timeout. ABSTAINED và tuyến MFI có 0 lần gọi cục bộ. |
| FR-008 · MLOps | Mỗi run ngoại tuyến ghi data/split hash, nhãn và profile, cấu hình tiền xử lý, seed, phiên bản code, môi trường, tài nguyên và hash artifact/calibrator. Chủ phát hành thấy được kết quả duyệt và profile có minh chứng. Khi quay lui, lượt mới dùng đúng bộ model/calibrator tương thích đã duyệt trước đó, lịch sử vẫn trỏ về bản cũ của từng lượt. |
| FR-009 · ML, DL và XAI | Baseline ML theo ADR trước, khi có dữ liệu mới xét một encoder DL trên cùng tập và ngân sách. Nhóm theo case/chiến dịch trước khi chia, giữ prefix cùng nhóm, fit calibration trên partition riêng hoặc dự đoán ngoài fold. So recall tại ngân sách FPR, PR-AUC, calibration, coverage, P95 và bộ nhớ. Báo riêng tiếng Việt, URL_ONLY và hard negative. Nếu xét fusion, phải chứng minh phần cải thiện so với nhánh đơn. Đánh giá attribution trên đúng model bằng ca có evidence gán nhãn và phép bỏ đoạn liên quan, ghi riêng quan sát theo luật. |
| FR-010 · Theo dõi sau phát hành | So phân bố profile, độ dài, tỷ lệ thiếu tín hiệu và coverage với cửa sổ tham chiếu cùng phiên bản. Sai lệch đầu vào mở yêu cầu rà soát. Chỉ báo suy giảm chất lượng khi có nhãn phù hợp và mẫu số. Người phụ trách ghi quyết định tiếp tục theo dõi, đánh giá lại hoặc quay lui. |

### Phân quyền, phản hồi và tính nhất quán của số đo

| Mã | Yêu cầu có thể kiểm chứng |
| --- | --- |
| FR-011 · Quyền và riêng tư | Kiểm phạm vi người dùng, đối tượng và thao tác khi đọc, sửa, xóa hoặc xuất. Tách quyền xuất phiếu có nguồn khỏi quyền xem telemetry. Phiếu báo rõ khi bản xuất chứa input. Log và bản xuất vận hành loại cả ghi chú, tên tệp và nội dung tự khai. |
| FR-012 · Phản hồi | Phản hồi gắn lượt gốc, revision, loại và trạng thái OPEN. Khép lại bằng RESOLVED có người xử lý, thời điểm, lý do và kết luận. Gửi lặp cùng yêu cầu chỉ tạo một phản hồi. Xử lý revision cũ báo xung đột và bảo toàn kết luận đã ghi. Giữ P1, P2 và nguồn nhãn độc lập với phản hồi. |
| FR-013 · Trace và thống kê | Tách lượt runtime, lượt chạy M0 trong trình duyệt và kịch bản dựng sẵn. Áp bộ lọc trước khi tổng hợp hoặc xuất. Chỉ tính P50/P95 trên thời lượng hữu hạn cùng phạm vi đo, kèm cỡ mẫu. Bước chưa đo giữ null. Phân biệt số lần thử đã tiêu ngân sách, số gửi thật và số gửi mô phỏng. |
| FR-014 · Hiệu lực tri thức | Kết quả kiểm gắn với phiên bản điều kiện, ví dụ, nguồn và luật. Sửa một thành phần làm mất hiệu lực kết quả cũ. Chỉ xuất bản bản đã duyệt, còn quyền và đạt kiểm thử hiện hành. Phân biệt gợi ý thiếu fact, khớp đủ điều kiện, không khớp và lỗi truy xuất. Lỗi không mở quyền gọi LLM theo nhánh MISS. |

### Key Entities

- **Lượt phân tích và trace** gắn một yêu cầu với chuỗi bước, assessment gốc nếu có và các revision liên quan.
- **Nguồn, lô thu thập và bản ghi duyệt** gắn quyền, checksum, trạng thái và mục đích sử dụng với từng phiên bản dữ liệu hoặc tri thức.
- **Run thực nghiệm và bản phát hành** gắn dữ liệu, model, calibrator, capability và bằng chứng đánh giá với người duyệt.
- **Phiên xác minh và lượt diễn giải** liên kết fact, câu hỏi, phiên bản hướng dẫn và ngân sách gọi với assessment gốc.
- **Cửa sổ giám sát và sự cố** lưu phạm vi, cỡ mẫu, mốc tham chiếu và kết quả xử lý.
- **Phiếu phản hồi** liên kết chủ hồ sơ, lượt gốc, phiên bản, người xử lý và lịch sử kết luận.

## Success Criteria

### Measurable Outcomes

| Mã | Kết quả nghiệm thu mục tiêu |
| --- | --- |
| SC-001 | Trong cả ba ca của kịch bản 1, người vận hành tìm được kết cục và bước dừng bằng mã yêu cầu. Kiểm cả log lỗi và trace của các ca có dữ liệu đánh dấu thử, số lần lộ giá trị gốc bằng 0. |
| SC-002 | Với hai lượt thu cùng một lô, số mục duy nhất khớp danh sách kỳ vọng. Mọi mục được nhận đều truy được quyền và nguồn; số mục thiếu quyền được đưa vào tập hoặc xuất bản bằng 0. |
| SC-003 | Trong bộ ca sửa đáp án, gửi lặp, timeout, ABSTAINED và MFI, toàn bộ P1 gốc giữ nguyên, số câu và lượt thử nằm trong giới hạn FR-006/007. Người rà soát tìm được lý do cho từng nhánh dự phòng. |
| SC-004 | Với cửa sổ có lỗi, từ chối, quyết định hợp lệ và cửa sổ rỗng, các tổng và mẫu số khớp sổ lượt thử. Tình huống vượt ngưỡng cấu hình dẫn tới một sự cố có chủ xử lý; cửa sổ thiếu nhãn thể hiện rõ giới hạn đánh giá. |
| SC-005 | Mọi profile đề nghị phát hành đều truy được run, split, calibration và đánh giá của chính profile đó. Khi diễn tập quay lui, toàn bộ lượt kiểm trước/sau trỏ đúng bản phát hành. Với phép so ML/DL, báo cáo có cùng tập đối chứng, kết quả XAI và chi phí tài nguyên, hoặc ghi rõ thiếu minh chứng. |
| SC-006 | Trong kịch bản 5, số lần đọc hoặc xuất thành công ngoài quyền bằng 0. Gửi lặp cho một phản hồi duy nhất. Hai xử lý đồng thời trên cùng phiên bản chỉ có một kết luận được ghi, đúng người gửi đọc được kết quả. |
| SC-007 | Trong kịch bản 6, tổng số lượt khớp tập ID sau lọc trên cả ba cách xem. Cửa sổ chỉ có kịch bản có 0 lượt gửi thật, 0 mẫu thời gian runtime và P50/P95 runtime bằng null. Bản xuất vận hành có 0 trường nhạy cảm trong danh sách loại trừ. |
| SC-008 | Trong kịch bản 7, mọi lần phát hành dùng kết quả kiểm cũ đều bị chặn. Khi nguồn bị thu hồi, số trích dẫn mới tới nguồn đó bằng 0. Thử lỗi truy xuất và xác nhận 0 lượt gửi LLM do lỗi đó. |

## Assumptions

- Ưu tiên trên áp dụng cho phần vận hành của [lộ trình ENG01](../../docs/NEXT_STEPS.md). Có thể đặc tả, chuẩn bị fixture và diễn tập luồng duyệt trước khi nhận dữ liệu. Crawl thực tế phụ thuộc nguồn được phép và quyết định mở acquisition. Dữ liệu phiên người dùng tuân thủ [quyền và TTL hiện hành](../../docs/DATABASE.md).
- Text ENG02 gợi ý tách baseline, DL, fusion, XAI và ngân sách LLM. ENG01 dùng text/URL và hồ sơ lừa đảo đầu tư theo [ADD-04](../../docs/baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md). Model sẽ chọn sau theo [ADR](../../docs/adr/README.md). DOM, OCR, vision, multi-agent và một phân hệ DLOps riêng nằm ngoài feature này.
- FR-006 đối chiếu [đề xuất 010](../010-agent-verification/spec.md) và [tiêu chí V1–V7](../010-agent-verification/tasks.md). Đã duyệt [ADD-06](../../docs/baseline/06_AGENT_CONTEXT_PILOT.md) riêng cho V1–V3 ngoại tuyến.
- Các quy tắc P1/P2, quota và fallback theo [quyết định nghiệp vụ](../../docs/baseline/01_QUYET_DINH_THONG_NHAT.md). Drill/fixture, số đo trên dữ liệu thật và kiểm tích hợp được ghi minh chứng riêng. Các SC là tiêu chí dự kiến cho giai đoạn triển khai.
