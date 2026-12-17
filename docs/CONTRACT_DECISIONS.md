# Quyết định triển khai chặng khởi tạo

Ngày 13/12/2026. Baseline kỹ thuật: ADD-01/02/03 v1.0.

## Đối chiếu v4.1 ngày 16/12/2026

| Điểm khác biệt | Quyết định cho repo và kiểm tra trước khi thay đổi |
| --- | --- |
| [Protocol v4.1](specs/eng01/v4.1/docs_md/ENG01_03_Core_Features_and_Protocol_v4.1.md) dùng text 20.000, URL 2.048, có kênh, chất lượng OCR/ASR và revision | Dịch vụ giữ text tối đa 10.000 code point và URL 2.048 theo ADD-01/02. Kiểm biên 10.000/10.001, từ chối rõ ràng khi vượt. Mở trường mới cần chốt mapping, nullability, capability và tương thích với CaseInput. |
| Prototype giữ offset trên bản gốc, normalization=NONE | Feature 001 tiếp tục NFC và ánh xạ ngược. Kiểm emoji, dấu tổ hợp, khoảng trắng và cùng URL xuất hiện nhiều lần trước khi chuyển UTF-16 cho MFI. |
| Demo có M0, heuristic, OUT_OF_SCOPE và ERROR. Tài liệu nguồn coi ngưỡng v3 là giả thuyết | Dịch vụ giữ policy đã duyệt và Problem HTTP. Đầu vào cần inference khi thiếu artifact trả 503. Điểm demo chỉ dùng trong Workbench ngoại tuyến. Đề xuất ngưỡng mới cần validation, phiên bản policy và nghiệm thu lại các ca biên trước phát hành. |
| EngineResponse 4.0 của ZIP và OperationsSnapshot 4.1 | Phân biệt kết quả phân tích và dữ liệu quan sát. Chỉ sinh contract runtime từ [schema Python](../src/eng01/contracts/schemas.py). API Admin ở tài liệu 17 là đề xuất. Khi đổi wire cần đối chiếu consumer, quyền theo đối tượng và test adapter. |
| Sửa input, đáp án, feedback hoặc KB | Sửa input làm phiếu cũ hết hiệu lực cho nội dung mới. Phân tích mới có lineage. Đáp án chỉ tính lại P2 từ fact hiện hành. Feedback và KB giữ P1 cũ. ABSTAINED giữ P2 null. |

## Agent · đối chiếu ngày 16/12/2026

[009](../reports/AGENT_KNOWLEDGE_PREVIEW.md) bật fusion mặc định ở API tra cứu riêng trong checkout cục bộ. Mô tả chưa có KN tại Feature 003 bên dưới phản ánh luồng analyze. [010](../specs/010-agent-verification/spec.md) đã duyệt B cho V1–V3 theo [ADD-06](baseline/06_AGENT_CONTEXT_PILOT.md). ADD-01 §5 vẫn có hiệu lực ngoài thử nghiệm. P2 runtime vẫn null. [Kế hoạch tương thích](../specs/010-agent-verification/plan.md) giữ nguyên dữ liệu và hợp đồng cũ.

## Các quyết định khởi tạo

1. Python 3.12 và codebase riêng trong thư mục eng01. Không sửa hoặc đặt logic vào các prototype HTML cũ.
2. EngineResponse nội bộ giữ các nhóm p1_assessment, xai_tier1, agent_ctx và xai_tier2. Mẫu JSON trong Protocol chưa phải schema hoàn chỉnh; bản bootstrap dùng schema chặt sinh từ contracts.py, version 0.1.0. Các thay đổi cấu trúc này phải được adapter chuyển đổi, không được công bố wire compatibility hoàn toàn với prototype cũ.
3. feature_contributions dùng danh sách attribution có method/evidence_ids/limitation, thay vì một dict trọng số fusion. retrieved_precedents hiện chỉ là ID; record tham chiếu đầy đủ được thiết kế khi triển khai KN. P2 hiện chỉ chấp nhận null đến khi có module verification. Không phát hành các trường này như năng lực đã hoàn thành.
4. Response thành công gồm COMPLETED/DEGRADED/ABSTAINED. Lỗi HTTP dùng Problem riêng với code/message/detail và HTTP 4xx/5xx; không trả P1 giả hoặc một đối tượng thành công chứa ERROR. Quyết định này cụ thể hóa nhánh lỗi của ADD-02, phải giữ khi viết adapter.
5. ABSTAINED có thể giữ điểm kỹ thuật nội bộ nếu có model/calibrator version. Khi sang MFI, adapter vẫn phải null/rỗng theo ADD-02. ABSTAINED không gọi LLM. Các invariant về thang điểm, trạng thái và guidance được kiểm tra bằng Pydantic.
6. Offset nội bộ tính theo code point trên Source gốc. Converter UTF-16 yêu cầu matched_text khớp tuyệt đối; normalizer sau này phải cung cấp mapping về bản gốc trước khi gọi converter.
7. Chặng core ban đầu dùng một request đồng bộ trả kết quả hoàn chỉnh. Không tuyên bố FE nhận điểm trước khi request kết thúc. Giao thức hai nhịp thật là quyết định riêng cần bổ sung khi triển khai UI/API, không được tự thêm endpoint ngầm.
8. Danh mục Rulebase đầy đủ về mã luật nhưng tất cả detector tắt. Chỉ bật từng luật khi có extractor, cấu hình/nguồn phù hợp và ca đánh giá. CTX là chính sách heuristic chưa triển khai tính P2; không phải hệ số học từ dữ liệu.
9. API khung chưa có đủ extractor hoặc artifact. Mọi input hợp lệ hiện trả MODEL_UNAVAILABLE. Hàm policy được kiểm thử bằng score inject nội bộ, không phải endpoint cho người dùng tự cấp điểm.

## Feature 001 — Source và normalizer (13/12/2026)

10. Source/SourceInterval/NormalizedTextContext là DTO nội bộ mới; AnalyzeRequest và EngineResponse hiện chưa đổi. Source giữ content gốc; source_id `text`/`url` có phạm vi trong một lượt. Khi tích hợp MFI phải ánh xạ sang ID của analysis MFI, không coi ID này là duy nhất toàn hệ thống.
11. `domain.normalize_text` tạo NFC, trim/gộp whitespace và mapping theo code point. Ký tự cùng đơn vị NFC dùng chung khoảng gốc; span chuẩn hóa ánh xạ về khoảng bao phủ các đơn vị. Dấu tổ hợp/Hangul có thể cần nhiều code point gốc, nên mapping không được giả định một-một. Luôn lấy matched_text từ Source gốc trước khi chuyển UTF-16.
12. `domain.normalize_request` nhận diện URL riêng/nhúng bằng parse cục bộ; từng lần xuất hiện giữ Source/offset, không fetch, không gộp mất provenance. Trích URL nhúng dùng quy ước bỏ dấu câu cuối token được mô tả tại `specs/001-input-normalization/spec.md`; URL trường riêng giữ nguyên. Profile phản ánh hình thức đầu vào, không chứng minh model hỗ trợ. Rules và score không được suy ra chỉ từ việc tìm thấy URL.
13. ML tạm hoãn theo yêu cầu chủ dự án. Feature này chưa nối normalizer vào AnalysisService, chưa bật detector; mọi input hợp lệ gửi analyze vẫn nhận 503 MODEL_UNAVAILABLE như chặng bootstrap. Inference port và tích hợp Cổng 1 là công việc tiếp theo theo feature riêng.
14. Review Feature 001 phát hiện `urlsplit` chưa đủ để xác nhận cú pháp URL. Validator chung bổ sung kiểm tra IDNA/IPv6 host, percent escape và ký tự cấm/control; URL sai bị từ chối tại AnalyzeRequest/Source hoặc không được tính has_url khi trích từ text. Đây là thay đổi validation có chủ đích, không đổi request/response schema. URL có dấu bao khớp giữ nguyên dấu câu thuộc path/query/fragment; quy ước bỏ dấu câu cuối chỉ dành cho URL trần trong câu văn.

## Rà lựa chọn kỹ thuật và rulebase (13/12/2026)

15. Bốn quyết định phân loại, embedding KN, retrieval và calibration/fusion nằm tại [ADR index](adr/README.md). Chốt baseline, shortlist hữu hạn và protocol chọn; model/pipeline thắng còn PENDING_EVALUATION, ML chưa được mở lại. Không đồng nhất PhoBERT/BGE-M3, tsvector/BM25, vector 768/1024 hoặc similarity/xác suất. Không đổi runtime/dependency/schema/policy trong lần rà này.
16. [Audit rulebase](reviews/2026-12-13-rulebase-audit.md) xác nhận 9 FIN/URL và 7 CTX đều DEFINITION_ONLY/disabled; chỉ decision policy đã được code, không có detector được nghiệm thu. Các gap/severity/weights là kiến nghị cần validation/version riêng; không tự thay catalog. Có nguồn mô tả thủ đoạn không đồng nghĩa có precision hay prevalence định lượng.

## Chấp thuận phạm vi hồ sơ tình huống (13/12/2026)

17. Chủ đề tài đã đồng ý phương án B và chọn cập nhật bằng tài liệu bổ sung [ADD-04 v1.0](baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md). Áp dụng scope D10–D16: hội thoại/sự kiện nạp-rút/snapshot và provenance, giữ luồng đơn/P1/P2/TTL/adapter. Public fetch/live registry/bank mock connector optional, không tự thêm case fields vào wire cũ. Ghi nhận này không thay phê duyệt chuyên môn hoặc nghiệm thu phần mềm.
18. Phía ML đã được người dùng báo tìm dataset text đầu tư có nhãn, URL/HTML bổ sung nếu có; Agent/question bank và KN là nguồn dữ liệu riêng theo ADD-04 §9. Chưa có dữ liệu/model bàn giao mới hoặc quyền train/cài dependency trong luồng hiện tại. Mô tả ML hoãn ở các báo cáo trước phản ánh thời điểm trước, không cấm việc khảo sát dataset đã được giao phía ML.

## Feature 002 — Case input foundation

19. [CaseInput case-input-0.1.0](../specs/002-case-input-contracts/spec.md) là DTO/schema standalone trong contracts; AnalyzeRequest/EngineResponse/OpenAPI chưa thay và chưa có endpoint case. Source/normalizer/policy giữ nguyên; case wrapper ràng buộc ID/graph/tổng TEXT và provenance. Input không có official verification hoặc score; REFERENCE chỉ do phía Knowledge/service cấp ở boundary riêng. Revision khai báo trong DTO chưa là quyền update hoặc optimistic locking.
20. Thời gian giữ UNKNOWN/DATE/INSTANT, không tự đổi epoch/naive datetime/ngày thành instant. Event dựa trên source SIMULATED bắt buộc giữ SIMULATED, dữ liệu thật/mock cùng case vẫn có provenance từng nguồn. Quan hệ là output có evidence của feature sau, không nhận client-supplied relation như ground truth. Tiếp tục B1 và CAS-03–08; DTO đã có không đồng nghĩa 16 ca CAS-AT hoặc case runtime đã được nghiệm thu.

## Feature 003 — Điều phối luồng đơn (14/12/2026)

21. [Feature 003](../specs/003-analysis-orchestration/spec.md) nối normalizer thật với các ports `RuleExtractor`/`CalibratedInference` do application sở hữu. Extraction chỉ được dùng để phát hành quyết định khi `complete=True` theo ruleset vận hành đã được phê duyệt. Catalog disabled, adapter vắng mặt hoặc extraction chưa đủ không được diễn giải thành “không có FIN/HIGH”. Service kiểm tra Source/substring/offset/version và duplicate evidence trước khi dùng kết quả. HTTP không nhận score, flags hoặc manifest do client cấp.
22. Cổng 1 dùng chung predicate với `domain.decide`; có extraction đầy đủ thì có thể trả guidance không cần model. Nếu cần inference nhưng chưa có adapter, vẫn `503 MODEL_UNAVAILABLE`; đã cấp model mà thiếu extraction đầy đủ hoặc dependency trả lỗi/kết quả không hợp lệ là `503 ANALYSIS_UNAVAILABLE`. Profile không nằm trong manifest là `422 UNSUPPORTED_PROFILE`, kiểm tra trước predict. Các mã lỗi này dùng Problem hiện có, không phản chiếu exception/input. Request/response schema và HTTP status set không đổi.
23. Service giữ score/model/calibration/rulebase version, Source locator, request UUID và latency đo thật. Chưa có KN/LLM nên xai_tier2 luôn SKIPPED, attribution/precedent/P2 rỗng; ABSTAINED luôn có guidance kể cả include_explanation=false. Production chưa cấp extractor/model nên giữ mọi request hợp lệ ở MODEL_UNAVAILABLE và health readiness=false. Kiểm thử orchestration bằng doubles không chứng minh loader/checksum/preprocessing/ngôn ngữ/calibration hoặc chất lượng detector đã đạt; adapter artifact và persistence là công việc tiếp theo.

## Feature 004 — Rulebase 0.2 theo nguồn (14/12/2026)

24. Theo yêu cầu chủ dự án rà nguồn uy tín và cải tiến bộ luật, áp dụng [ADD-05 D17–D21](baseline/05_NANG_CAP_RULEBASE.md). Catalog `eng01-rulebase-0.2.0` là DESIGN_ONLY: 9 FIN/URL + 7 OBS + 4 REL + 7 CTX, tất cả disabled/policy_eligible=false. OBS/REL là namespace thiết kế, không thêm RuleId/RuleMatch/CaseEvent hoặc endpoint. Guard catalog chặn activation bằng config, nguồn unread, ID/graph sai và quality metrics chưa đo.
25. URL_R02/R03/R04 là SUPPORT_ONLY; severity thiết kế URL_R03 HIGH → MEDIUM được ghi tại change record, không tác động runtime vì chưa bật detector. Không thay `eng01-policy-1.0`, các ngưỡng hoặc delta CTX. CTX hỏi slot thiếu và reuse canonical fact/provenance, không auto-confirm từ văn bản và không coi FIN_R03 tương đương CTX_R01. Nguồn cảnh báo hỗ trợ family, không xác nhận precision/prevalence hoặc weights.


## B00 — release review nội bộ (17/12/2026)
Kế hoạch tổng thể được duyệt; [gói DP01–DP10 và ngưỡng](planning/B00_DECISION_PACKAGE.md) vẫn chờ chủ dự án duyệt nội dung.

ProductReleaseManifest/CapabilityState/MetricGatePolicy/MetricEvidence/ReleaseApproval/ReleaseReadiness là DTO nội bộ mới. check_product_release chỉ tính readiness từ nguồn record đáng tin cậy, không xác thực một chuỗi approval do client tự khai và không bật runtime. Không thêm endpoint hoặc thay EngineResponse/P1/P2/CaseInput. [ADR005](adr/005-product-release-gates.md).

Giữ giới hạn runtime hiện có, routing v0.3 bản2 và production rules/ML thật/CORE API tắt mặc định. Batch100 dòng/1.000.000bytes là đề xuất cho B08, không phải tính năng đã có. Dataset/profile/hardware phải khóa trước đánh giá; signature/registry authority và composition runtime thuộc B08.
