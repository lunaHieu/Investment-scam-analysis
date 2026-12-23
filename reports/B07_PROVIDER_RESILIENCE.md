# B07 — Xử lý provider chậm/quá tải

**SOFTWARE_VERIFIED · NOT_ACTIVATED.** Đã hoàn thành toàn bộ block được duyệt, từ baseline `7704f0c`, trên nhánh `feature/b07-grounded-llm`. Bản source cuối kiểm bằng git archive: **`bbb0c1f`**. Không push/merge, không gọi API thật trong block này.

## Kết quả triển khai

- Dùng một deadline tổng 3 giây qua load, quyền, lookup, count, generate và publish. Giữ 200 ms cuối cho kiểm tra/lưu kết quả hoặc fallback; count tối đa 600 ms. Kiểm lại cửa sổ tối thiểu 600 ms ngay tại bước phát lệnh, kể cả sau DB transition chậm. Không retry, đổi provider hoặc tăng quota.
- Runtime dùng chung circuit theo provider/model/profile do server chọn. Khởi động HALF_OPEN, chỉ một foreground probe; hai lỗi transient trong 30 giây mở circuit 30 giây. HTTP429 mở ngay; Retry-After được xử lý theo policy. Lỗi cấu hình/TLS/protocol giữ chặn tới khi operator xử lý. Kết quả về muộn không đóng circuit hoặc publish lại.
- Hai worker provider tách khỏi hai worker điều phối/DB. Timeout chỉ kết thúc chờ của caller; execution lease giữ slot tới khi I/O vật lý kết thúc. Read-only lookup chạy trước admission, giữ replay khi circuit mở hoặc budget inactive. Migration mới `0015_llm_attempt_lookup` chỉ thêm hàm đọc, không sửa migration0014, không thêm bảng hoặc trả dispatch token.

Giữ nguyên validator nội dung, request/draft, grounding, prompt, thư viện claim và Gemini wire. Chỉ mở metadata lỗi vận hành của GenerationResponse. Fallback nói phần diễn giải chưa sẵn sàng; không đổi điểm/mức, assessment, câu hỏi hoặc biến lỗi provider thành kết luận vụ việc.

## Kiểm chứng trên commit

| Hạng mục | Kết quả | Source |
|---|---|---|
| 40 ca fault đã khóa trước integration | 40/40 khớp, không ca lệch | bbb0c1f |
| 96 ca logic B07 cũ | 96/96 khớp, không sửa gold | bbb0c1f |
| Full non-integration | 4.720 PASS, 4 SKIP, 177 deselected; 39,52 giây | bbb0c1f |
| Full PostgreSQL/integration | 162 PASS, 15 SKIP, 4.724 deselected; 56,57 giây | bbb0c1f |
| Kiểm tra ranh giới kiến trúc | PASS | bbb0c1f |
| Export contract | 27/27 khớp source đã commit | bbb0c1f |
| FE typecheck / test / build | PASS / 15 PASS / PASS | a432247; FE không đổi ởbbb0c1f |

PostgreSQL17.12/pgvector1.0.0, DB/container riêng đã dọn sau chạy. Bao gồm 14 test PG trực tiếp của B07: owner/scope, concurrent origin chỉ một dispatch, HTTP replay không đổi CORE, replay qua shared factory khi OPEN và budget inactive, lookup không reserve/không dispatch token, pending quá hạn, upgrade/downgrade và thiếu function làm readiness không đạt. Không migrate DB người dùng.

4 SKIP non-DB do ba bundle M1 và một processed dataset không có trong source archive. 15 SKIP integration gồm 14 thí nghiệm B05 opt-in và một test live provider cần quyền gọi thật. Hai cảnh báo scikit-learn đã có từ trước; không train ML hoặc sửa phần Anti/B05.

40 ca do tác giả đặt nhãn để kiểm logic lỗi, **không phải đánh giá chất lượng mô hình độc lập**. Khóa gold tại `ff029d8`, SHA256 LF `cc8eac2697df398195fe7ef95900912e37b1c89da747361aa1648de3059f6626`. [Từng ca và kết quả thực tế](B07_PROVIDER_RESILIENCE_CASES.csv), [số liệu máy đọc](B07_PROVIDER_RESILIENCE.json). Wall time trong CSV đo harness ngoại tuyến, không đại diện latency provider thật hoặc tải production.

## Lỗi phát hiện và đã sửa

1. Review toàn nhánh phát hiện `claim_count` hoặc `mark_sent` có thể dùng hết cửa sổ 600 ms sau admission. Tái hiện hai ca bằng clock điều khiển; trước sửa vẫn phát count/generate. `0454f19` kiểm lại ngay trong worker trước HTTP, trả fallback với INSUFFICIENT_BUDGET và không gán thành outage. Hai ca RED→GREEN; 147 kiểm thử liên quan PASS.
2. HTTP503 không có header gây AttributeError và mất phân loại transient. Tái hiện một ca RED; `a432247` giữ HTTP503 cùng Retry-After trống. 17 kiểm thử provider/metadata PASS.

3. Rà soát cuối tái hiện Future.result trả trước callback, làm lượt kế tiếp bị từ chối nhầm. `bbb0c1f` gắn cleanup với token riêng từng invocation, xử lý completion đồng bộ khi future đã xong và bỏ callback cũ. Một ca RED→GREEN kiểm cả việc callback count cũ không trả slot generate còn chạy; 147 kiểm thử liên quan PASS. Full suite/PG được chạy lại trên archive commit này.

Không còn ID lệch trong 40 ca mới và 96 ca cũ. Không giữ Critical/Important đã biết chưa xử lý trong phạm vi block. Một review fresh-context đã hoàn tất trên `7704f0c..441704f`; phát hiện được xử lý bằng test tái hiện, không tuyên bố đã có review lần hai. Những phần reviewer không tự kiểm được được đối chiếu bằng full suite/PG trên archive; live/deployment/multi-process giữ ngoài nghiệm thu.

## Bất biến và giới hạn

- Checksum GroundedGenerationRequest/GroundedExplanationDraft, grounding, prompt/library và migration0014 không đổi. AST của payload/Gemini schema builder/draft adapter không đổi. Server draft hash: `4552a75c78897889a27bababd09831fb01808cdbc05477830953221573a36d2b`; wire hash: `b9fe8051cebff83a327bf8df6ba9696e8cc073ad9d4091c387377ec7e13b42f8`.
- Campaign giữ **18 generate / 18 count / 59.400 microUSD reserve (0,0594 USD)**; đây là reserve, không phải hóa đơn thực. Không dùng hai lượt đo còn lại, không đọc key, không tăng cap hay bật billing.
- Luật, classifier, dense index và LLM **mặc định tắt**. Chưa bật release, chưa thêm UI activation hoặc chạy live benchmark. AGK-05 giữ IN_PROGRESS, B07.04 giữ PARTIAL vì latency/chất lượng thật chưa đạt.
- Circuit/slot chỉ được nghiệm thu cho **một backend process**. Timeout không chứng minh HTTP vật lý đã hủy hoặc phí bằng0; usage chưa biết giữ UNKNOWN và reserve không tự hoàn. Chưa có durable reconciliation usage muộn.
- Hạn 3 giây là deadline ngân sách đang thực thi, không phải bảo đảm thời gian thực cứng của OS/DB/network. Chưa có phép đo provider thật mới nên các timeout/503 đã ghi trong [báo cáo latency trước](B07_LATENCY_ANALYSIS.md) vẫn còn nguyên giá trị. Không thể kết luận Gemini đã nhanh hơn hoặc vượt quality gate.

Log đầy đủ nằm tại `reports/local/b07-resilience-bbb0c1f/`; log RED/GREEN phát triển tại `reports/local/tasks/B07/resilience/`. Các đường dẫn local được Git ignore; report JSON/CSV được commit để review.

## Bước tiếp theo

Đưa phương án **B08 hợp nhất hợp đồng/capability và vòng đời API** để chủ dự án duyệt, sử dụng trạng thái OFF/UNAVAILABLE và fallback đã kiểm. Chất lượng LLM/cohort và kiểm provider thật cần kế hoạch, nhãn và quyền gọi riêng; không chặn việc tiếp tục phần mềm bằng một vòng tuning nhỏ lẻ khác.

## Change Ledger

| File/nhóm | Symbol | Tác động |
|---|---|---|
| application/provider_resilience.py | ResiliencePolicy, ProviderGate | Circuit chia sẻ, cooldown, epoch, phân loại lỗi |
| application/provider_execution.py | ProviderExecutionPool, ExecutionLease | Giới hạn I/O vật lý, giữ slot sau caller timeout |
| application/llm_explanation.py; core_postcommit_explanation.py | explain, explain_committed, make_llm_explanation_factory | Deadline/tail, lookup trước reserve, dispatch/fallback/publish |
| application/llm_ports.py; facades; bootstrap.py | ProviderCallFailure, exports | Metadata lỗi hữu hạn và composition seam |
| contracts/llm_generation.py; contracts/GenerationResponse.schema.json | GenerationResponse | Chỉ bổ sung mã lỗi và retry_after_s |
| infrastructure/llm_provider.py | post_json, parse_retry_after | Typed transport error, không lộ raw body/header |
| infrastructure/llm_attempt_store.py; postgres.py; migration0015 | lookup_generation, readiness, eng01_llm_lookup | Replay read-only theo owner/scope và kiểm migration |
| tests/test_provider_*; test_b07_resilience_*; test_delivery_b07_resilience.py | gate/pool/DB/fault assertions | Tái hiện lỗi, đối chứng40 ca và hồi quy |
| Test B07 cũ và live harness | injected shared runtime, fake lookup | Theo port mới; live harness chỉ cập nhật source, không chạy |
| reports/B07*; docs/planning/*; approved plan | trạng thái/nghiệm thu | Phân biệt phần mềm đạt với live/quality còn thiếu |
