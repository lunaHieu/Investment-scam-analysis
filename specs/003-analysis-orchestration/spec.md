# Feature 003 — Điều phối phân tích đơn và inference port

Ngày: 14/12/2026. Nhánh: `eng01-input-normalization`.
Nguồn: ADD-01 D03/D04, ADD-02, ARC-01, Feature 001 và kế hoạch B1. ML vẫn tạm hoãn.

## Phạm vi

Triển khai `AnalysisService.execute(AnalyzeRequest) -> EngineResponse` theo thứ tự normalize → extract → Cổng 1 khi có đủ extractor → kiểm tra capability → inference → decision policy → response. Ports do application sở hữu; composition root chọn dependencies. Không tạo endpoint nhận score, detector giả, model giả hoặc artifact mới trong runtime.

## Ports và điều kiện tin cậy

- `RuleExtractor.extract(NormalizedInput) -> ExtractionResult`: version của ruleset, tuple RuleMatch và `complete: bool`. `complete=True` nghĩa là extractor đã kiểm tra đủ ruleset vận hành được phê duyệt cho input này. Catalog disabled hoặc extractor chưa triển khai không chứng minh không có FIN/HIGH. Không nhận cờ này từ HTTP.
- `CalibratedInference.manifest: ModelManifest`, `predict(NormalizedInput) -> float`: adapter phải giữ manifest/artifact cố định suốt lượt và chỉ công bố score đã qua calibration phù hợp. Adapter tương lai chịu trách nhiệm checksum, preprocessing, ngôn ngữ, nhãn dương, release và calibration validity. Có manifest trong test không chứng minh những điều đó đã được kiểm chứng.
- Service xác nhận evidence trỏ đúng Source gốc, substring/offset/version khớp, span ID và cùng rule/locator không bị trùng. FIN/HIGH chỉ suy từ matches hợp lệ; không nhận flags do client cấp.
- Kết quả extraction thiếu hoặc chưa complete không được dùng để phát hành Cổng 1 hay quyết định có điểm. Nếu chưa có model, giữ `503 MODEL_UNAVAILABLE` như bootstrap; nếu đã cấp model nhưng thiếu extraction đầy đủ, trả `503 ANALYSIS_UNAVAILABLE`.

## Tiêu chí chấp nhận

1. Normalizer thật được gọi trước extractor; giữ NFC/mapping, URL nhúng/riêng và profile của Feature 001. Không fetch URL hoặc ghép mất nguồn.
2. Extraction đầy đủ, `(words < 15 OR chars < 75) AND no URL AND no FIN` trả ABSTAINED/INSUFFICIENT_CONTEXT, không score/model/calibration version, có guidance; không gọi inference, kể cả khi chưa có model.
3. URL riêng/nhúng hoặc FIN hợp lệ miễn Cổng 1. Nếu cần inference mà chưa có adapter, trả lỗi model; không thay bằng xác suất mặc định.
4. Trước khi predict, kiểm tra profile thuộc `manifest.supported_profiles`; nếu không, trả `422 UNSUPPORTED_PROFILE`. Không suy capability từ CaseInput hoặc từ tên model. Không bổ sung language detection trong lượt này.
5. Dùng `domain.decide` hiện có cho Cổng 2 và nhãn. Kiểm tra 0,42/0,58/0,80, HIGH chỉ đổi nhãn chứ không đổi score. Từ chối bool/NaN/Inf/ngoài [0,1] và kết quả extraction sai bằng lỗi kỹ thuật.
6. Response có version đúng manifest/ruleset, UUID request riêng và latency đo bằng monotonic clock. Evidence theo Source gốc; attribution/precedent/P2 để rỗng. XAI tier 2 SKIPPED, không gọi KN/LLM; ABSTAINED luôn có guidance kể cả `include_explanation=false`.
7. HTTP giữ schema request/response và validation hiện có, map lỗi không phản chiếu input/exception nội bộ. Test doubles chỉ trong tests. Production chưa có extractor/artifact nên mọi request hợp lệ vẫn nhận MODEL_UNAVAILABLE; health chưa công bố model/detectors ready.

## Ngoài phạm vi

Không triển khai detector FIN/URL, loader/checksum artifact, training/calibration, DB/persistence, Agent/KN, FE, case runtime hay dependency mới. Hoàn thành feature chỉ nghiệm thu orchestration qua harness; không đóng CORE-02/03/04/05 hoặc BE-03 toàn bộ, không đổi các ca ADD-03 thành PASS.
