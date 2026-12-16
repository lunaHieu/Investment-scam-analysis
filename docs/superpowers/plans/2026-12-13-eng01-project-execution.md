# ENG01 Project Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Hoàn thành ENG01 chạy độc lập cho ENG01, có phân tích và thực nghiệm thật; sau đó bàn giao adapter MFI theo ADD-02.

**Architecture:** Giữ modular monolith hiện có. MLOps xử lý dữ liệu/train ngoại tuyến; application điều phối domain và các port, infrastructure nạp model/DB/provider, HTTP và FE chỉ chuyển giao và hiển thị kết quả. Triển khai core trước, sau đó hybrid, Agent/Knowledge và tích hợp MFI.

**Tech Stack:** Python/FastAPI/Pydantic, scikit-learn baseline, PostgreSQL 17/pgvector, React/TypeScript/Vite theo dependency đã khóa trong repo; chưa lựa chọn thêm dependency encoder/provider.

**Spec:** [PRD](../../specs/eng01/ENG01_01_PRD_v3.0.md), [PID](../../specs/eng01/ENG01_02_PID_v3.0.md), [ADD-01](../../baseline/01_QUYET_DINH_THONG_NHAT.md), [ADD-02](../../baseline/02_HOP_DONG_TICH_HOP.md), [ADD-03](../../baseline/03_NGHIEM_THU_VA_MINH_CHUNG.md).

Ngày lập: 13/12/2026. Đây là kế hoạch điều hành từ hiện trạng repo, bổ sung cho [kế hoạch ban đầu](../../planning/01_KE_HOACH_TRIEN_KHAI.md). Không ước lượng theo giờ/tuần. Các mốc lấy từ PID/kế hoạch dự án, chưa xác nhận là lịch chính thức của trường.

**Điều chỉnh phạm vi ngày 13/12/2026:** Theo yêu cầu chủ dự án, phần ML có người khác tìm dataset và thực hiện nên tạm hoãn trong luồng công việc hiện tại. Không tiếp tục acquisition, làm sạch/split, train/calibration hoặc encoder/fusion. Giữ các task này làm yêu cầu bàn giao; ưu tiên contract, normalizer/rules, backend, frontend và chính sách Agent/Knowledge có thể kiểm thử độc lập. Chưa có ngày bàn giao ML nên các mốc phát hành có model dưới đây là có điều kiện.

**Rà soát kỹ thuật trước khi tiếp tục:** Bốn quyết định được chốt về phương pháp trong [ADR index](../../adr/README.md), winner thực nghiệm còn chờ ML/KB evaluation. Đọc [audit rulebase](../../reviews/2026-12-13-rulebase-audit.md) trước khi viết/bật detector; rà độ rộng, ngữ cảnh, precision/prevalence và tác động severity. Chưa đổi catalog/weights/policy hoặc mở lại ML.

**Cập nhật phạm vi đã chấp thuận:** Phương án B áp dụng theo [ADD-04 v1.0](../../baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md), chặng B0–B4 bổ sung cho kế hoạch ban đầu. Ưu tiên khóa spec case/relations/provenance rồi hoàn thiện lõi đơn và case extension. Người dùng đã báo phía ML tìm dataset; phần acquisition/train trong worktree này vẫn chưa mở và model winner chưa chốt. Các đoạn ML tạm hoãn ở kế hoạch gốc phản ánh việc tách luồng thực hiện, không phải dừng khảo sát đã giao phía ML. Việc chấp thuận không đánh dấu task/acceptance đã hoàn thành.

**B0 triển khai dần:** [Feature 002](../../../specs/002-case-input-contracts/spec.md) chốt input contract và boundary relation; standalone CaseInput không đổi wire/API đang có. BACKLOG.csv bổ sung CAS-01–08 (tổng 55 task); B1 dùng task core cũ, CAS-03–08 bao normalize/relation, persistence, UI, E1/E2/E3 và adapter. Xem [reuse/verify report](../../../reports/CASE_INPUT_CONTRACTS.md); không suy B2 runtime hoàn tất từ DTO.

**Cập nhật 16/12/2026.** Sau B0, [backlog](../../planning/BACKLOG.md) tăng từ 55 lên 66 đầu việc, gồm 2 đầu việc rulebase 0.2 và 9 đầu việc bổ sung từ v4.1. [Bộ v4.1](../../specs/eng01/v4.1/README.md) cung cấp mẫu UI và luồng đối chiếu. B1 có thể nghiệm thu riêng phần đến Cổng 1 (BE-11) và trace (BE-10) khi chưa nhận artifact.

## Global Constraints

Từ 15/12/2026, chọn đầu việc theo [thứ tự ưu tiên và tiêu chí kiểm tra từng chặng](../../NEXT_STEPS.md). Các task chi tiết dưới đây tiếp tục mô tả phạm vi và phụ thuộc của từng phần.

- Áp dụng ENG01 v3.0 và ADD-01/02/03 cho D01–D09; giữ kiến trúc [ARC-01](../../ARCHITECTURE.md) và [constitution](../../../.specify/memory/constitution.md).
- Text tối đa 10.000 Unicode code point; URL tối đa 2.048 code point; không cắt ngầm.
- NFC, trim và gộp khoảng trắng; giữ Source gốc và mapping. Offset nội bộ theo code point, adapter chuyển UTF-16.
- Cổng 1: `(word_count < 15 OR char_count < 75) AND NOT has_url AND NOT has_fin_rule`.
- Cổng 2: `0,42 ≤ p_cal ≤ 0,58 AND NOT has_high_rule`; HIGH rule chỉ đặt sàn nhãn WARNING, không sửa xác suất.
- P1 bất biến; P2 riêng, không phải calibrated probability; ABSTAINED có `P2=null`.
- Agent tối đa 3 câu; LLM 0–1 lần thử/lượt phân tích gốc, timeout standalone tối đa 3 giây; ABSTAINED và chế độ MFI không gọi LLM cục bộ.
- Raw/snapshot TTL tối đa 10 phút từ tiếp nhận, GET không gia hạn; kiểm tra cả cache, tệp, worker và log.
- Chỉ train sau khi kiểm tra quyền dùng/checksum/nhãn/ngôn ngữ và khóa split. Không dùng test để chọn threshold/calibrator.
- Không cài/thêm/nâng dependency khi chưa được xác nhận cho dependency đó; không commit raw/model binary/secret.
- Không tự ghi PASS cho 58 ca ADD-03, không lấy fixture/prototype làm số liệu thực nghiệm.

## Review Focus

| Trường hợp dễ sai | Hành vi cần kiểm chứng | Task sở hữu |
| --- | --- | --- |
| Nguồn dữ liệu không phù hợp tiếng Việt hoặc nhãn bị diễn giải quá mức | Báo đúng miền/ngôn ngữ/ý nghĩa nhãn; chặn phát hành ngoài phạm vi đánh giá | 1, 2, 5 |
| Mẫu cùng nội dung/chiến dịch nằm ở nhiều partition | Kiểm tra giao nhóm và duplicate trước train; không coi hash record_id là chống leakage | 2 |
| Emoji, Unicode tổ hợp, URL nhúng và URL riêng | Highlight đúng Source gốc; URL trong text được tính ở Cổng 1 | 3, 5, 11 |
| Thiếu/hỏng artifact và profile URL_ONLY chưa được đánh giá | Lỗi khả năng phục vụ rõ ràng; không P1 giả, không dùng ABSTAINED che lỗi | 4, 5 |
| Retry/concurrency, sửa câu trả lời hoặc nguồn hết TTL | Không cộng fact/call LLM hai lần, P1 giữ nguyên, nguồn hết hạn không được phục hồi qua GET | 6, 8, 9 |

## 1. Hiện trạng và phạm vi bàn giao

Đã đọc mã và hồ sơ hiện có; chưa chạy lại application tests trong lần lập kế hoạch này.

| Phần | Hiện trạng quan sát | Việc còn lại |
| --- | --- | --- |
| Nền tảng | Có môi trường, schema, policy thuần, rule catalog, architecture guard | Hoàn thiện Source/capability và các contract còn khuyết |
| Dữ liệu | `reports/acquisition_status.json`: BLOCKED_ACQUISITION, timeout 90s, raw chưa xác minh | Acquisition, review, clean, dedup, split |
| Model/CORE | Có `domain.decide`, chưa có artifact, normalizer và detector thực | M1/calibration, extractors, inference, evidence |
| Backend/DB | Có health/analyze khung và 15 bảng; AnalysisService luôn báo thiếu model | Use case phân tích/lưu/truy xuất/batch, vận hành toàn luồng |
| Agent/KN | Có hạ tầng repository phiên và quản trị release ở DB | State machine, P2, retrieval, giải thích và provider |
| Frontend | Có React shell/health | Single Investigation, batch, inspector, hỏi đáp |
| Tích hợp | Có converter UTF-16 | Adapter đầy đủ và test với phía MFI |

Không dựng lại setup/DB đã có. Không đổi trạng thái backlog chỉ vì tạo kế hoạch. Nguồn theo dõi tiếp tục là [BACKLOG.csv](../../planning/BACKLOG.csv) và [ACCEPTANCE_TRACKER.csv](../../baseline/ACCEPTANCE_TRACKER.csv).

Ba mức bàn giao:

1. **Core cho báo cáo tiến độ:** data/split manifest, M1/calibrator, detector được nghiệm thu, policy, API, lưu/truy xuất, FE đơn, batch cơ bản và demo tái lập.
2. **ENG01 hoàn chỉnh:** các nhánh hybrid có đối chứng, Agent/P2, KN/template/fallback, luồng LLM có kiểm soát, báo cáo thực nghiệm và tài liệu tái lập. Thành phần chưa đạt phải được công khai; thay phạm vi cam kết cần quyết định riêng.
3. **MFI-ready:** adapter và bàn giao kiểm chứng với phía nhận; không xây thay ENG02/03 hay ORC.

## 2. Lộ trình và cổng chuyển chặng

| Chặng | Mốc mục tiêu | Công việc chính | Điều kiện chuyển chặng |
| --- | --- | --- | --- |
| S0 | 13–15/12/2026 | Contract input/Source, inference port và yêu cầu bàn giao ML | Ranh giới ML/runtime rõ; schema và trạng thái chưa có model kiểm thử được |
| S1 | 16–22/12/2026 | Task 3; FE input/error; cấu trúc service/store của Task 5 | Normalizer/mapping và detector đủ điều kiện có test; API/FE phản ánh đúng thiếu model |
| S2 | 23–31/12/2026 | Phần độc lập Task 5–6; question bank/Agent thuần và KN/template của Task 8–9 | Luồng input/validation/error, persistence/TTL và UI kiểm chứng được; scoring thật chờ ML |
| S3 | 01–07/01/2027 | Task 7 theo capability đã có; tích hợp artifact nếu được bàn giao | Chỉ khóa release core có score khi artifact hợp lệ và end-to-end đã đạt; nếu chưa có thì bàn giao bản không ML |
| Báo cáo | 08–09/01/2027 | Demo phần đã hoàn thành và trạng thái chờ bàn giao ML | Không cam kết demo model thật khi chưa nhận artifact; theo lịch PID |
| S4 | 10–22/01/2027 | Hoàn thiện Task 8–9; tích hợp baseline/hybrid nếu ML bàn giao | Chính sách độc lập có thể nghiệm thu bằng harness; runtime có score phải có model thật |
| Rà soát người rà soát | 23–26/01/2027 | Bản thảo và kết quả hiện có | Ghi nhận góp ý thực tế, không tự nhận đã được duyệt |
| S5 | 23/01–10/02/2027 | Task 11 phần hệ thống/báo cáo; thực nghiệm ML khi có bàn giao | Đánh giá model chờ artifact/data/split/run records; phần hệ thống tiếp tục độc lập |
| S6 | 11–25/02/2027, dự kiến | Sửa bản thảo, đóng gói và diễn tập | Bộ bàn giao tái lập, feature freeze |
| S7 | Sau nghiệm thu ENG01, dự kiến 03/2027 | Task 12 | Test adapter và biên bản nhận bàn giao thực tế |

Đường ưu tiên hiện tại: **contract input/Source và inference port → normalizer/mapping → rules → backend/persistence → FE/batch → Agent/Knowledge → tích hợp artifact khi bàn giao**. Task 1 phần dữ liệu, Task 2, Task 4 và Task 10 tạm hoãn. Giữ tối đa hai đầu việc đang mở; không khởi động đồng thời cả chín workstream.

Ngày 15/12: rà contract và checklist nhận ML, không mở lại việc tìm dataset. Ngày 22/12: rà tiến độ normalizer/rules/API/FE; nếu chưa có artifact thì tiếp tục phần độc lập. Ngày 07/01: chốt capability có thể demo; không thay model bằng fixture để đạt mốc. Lịch scoring/hybrid/thực nghiệm ML được cập nhật sau bàn giao, không tự ấn định ngày hoàn tất cho người phụ trách ML.

### Giao diện bàn giao ML → ứng dụng

Người phụ trách ML tìm dữ liệu và làm pipeline ML; chưa ghi tên hoặc ngày cam kết khi chưa được cung cấp. Phần ứng dụng sở hữu inference adapter, kiểm tra release và tích hợp vào API/FE. Hai bên thống nhất preprocessing, label mapping, ngôn ngữ/profile, kiểu input/output và quy ước version trước khi tích hợp.

Gói nhận tối thiểu gồm model/vectorizer/tokenizer cần thiết, calibrator, manifest/hash/version, label mapping, preprocessing và dependency đã khai báo; data/split provenance, quyền dùng, phương pháp chống leakage, metrics/run record và mẫu input/output tham chiếu. Kiểm tra runtime theo bộ mẫu tham chiếu và parity với kết quả ML trước khi bật score.

Trong lúc chờ: test policy/inference port dùng test double có nhãn rõ trong harness; UI có thể dùng fixture ở chế độ phát triển được đánh dấu. API chạy thật vẫn trả MODEL_UNAVAILABLE khi cần suy luận; Cổng 1 có thể trả guidance khi đã có input/extractor hợp lệ. Chưa có model thì chưa nghiệm thu accuracy/calibration/attribution mô hình, P2 gắn score thật hoặc demo scoring end-to-end. Mẫu kiểm thử rules và kho khuyến cáo KN vẫn được chuẩn bị độc lập, không đồng nghĩa mở lại việc tìm dataset ML.

## 3. Bản đồ thay đổi dự kiến

Các đường dẫn dưới đây tính từ gốc repo. Đây là phân công nơi sở hữu, chưa phải danh sách tệp đã sửa. Trước mỗi feature, tạo `specs/<feature>/spec.md`, `plan.md`, `tasks.md` theo quy trình repo; chốt signature/DTO/test ở kế hoạch feature trước khi code. Không khóa một lần toàn bộ interface Agent/KN khi schema hiện còn thiếu.

| Nhóm | Tệp có sẵn cần mở rộng | Tệp/thư mục dự kiến bổ sung |
| --- | --- | --- |
| Dữ liệu | `src/eng01/mlops/acquisition.py`, `scripts/acquire_mendeley.py` | `mlops/dataset.py`, `mlops/splitting.py`, `mlops/training.py`, `mlops/evaluation.py` dưới `src/eng01/`; manifests và reports tương ứng |
| Input/rules | `src/eng01/contracts/schemas.py`, `src/eng01/domain/__init__.py`, `src/eng01/rulebase/catalog.json` | `src/eng01/domain/normalization.py`, `src/eng01/domain/extractors.py` |
| Runtime | `src/eng01/application/ports.py`, `services.py`, `src/eng01/bootstrap.py`, `src/eng01/interfaces/http/app.py` | `src/eng01/infrastructure/inference.py`, `analysis_store.py` |
| Agent/KN | `src/eng01/agent/`, `knowledge/`, `infrastructure/verification_store.py`, `retention.py` | Module chính sách thuần trong agent/knowledge; adapter I/O trong infrastructure; DTO trong contracts |
| FE/MFI | `frontend/src/main.tsx`, `style.css`, `src/eng01/integrations/mfi/offsets.py` | Component theo chức năng trong `frontend/src/`; `src/eng01/integrations/mfi/adapter.py` |
| Kiểm chứng | `tests/test_policy.py`, `test_contracts_api.py`, `test_rulebase.py`, các test DB hiện có | Test feature và báo cáo có run ID; không sao chép raw vào fixture Git |

Giữ public facade và dependency guard; runtime không import `mlops`. Chỉ thêm migration nếu use case thực sự cần thay schema, không sửa lại migration đã áp dụng.

## 4. Gói công việc có thể nghiệm thu

### Task 1 — Chốt dữ liệu đầu vào và capability

**Tạm hoãn phần ML:** acquisition/review dataset và kết luận capability dựa trên đánh giá do phía ML bàn giao. Chỉ tách phần contract Source/normalized context, khai báo capability và lỗi để làm ngay; khai báo hỗ trợ chỉ bật sau khi có bằng chứng ML.

Backlog: MLO-01, FND-02/04, BE-01. Đầu vào: baseline và acquisition tool hiện có. Đầu ra: source review, raw checksum hợp lệ hoặc blocker có nguyên nhân; bảng capability theo ngôn ngữ/profile.

- [ ] Chạy acquisition hiện có; chỉ chấp nhận tệp đủ checksum, ghi trạng thái vào `reports/acquisition_status.json` và source review tại `data/manifests/`.
- [ ] Đọc mẫu raw tại máy, thống kê nhãn/ngôn ngữ/field/placeholder URL/quyền dùng; ghi báo cáo tổng hợp, không commit từng mẫu raw.
- [ ] Quyết định TEXT, TEXT+URL, URL_ONLY được đánh giá bằng dữ liệu nào. Đặc biệt không suy ra khả năng URL_ONLY từ URL đã anonymize hoặc khả năng tiếng Việt từ tên đề tài.
- [ ] Bổ sung contract Source/normalized context và error/capability trong feature spec; ghi quyết định vào `docs/CONTRACT_DECISIONS.md` trước khi thay schema.
- [ ] Kiểm chứng bằng `tests/test_acquisition.py`, contract tests và đối chiếu manifest với tệp thật. Chỉ đóng MLO-01 khi review raw hoàn tất.

### Task 2 — Loader, làm sạch và khóa split

**Tạm hoãn — thuộc nhánh ML.** Các bước bên dưới giữ làm tiêu chí đối chiếu khi nhận bàn giao; không triển khai trong lượt công việc hiện tại.

Backlog: MLO-02/03. Phụ thuộc Task 1. Đầu ra: data dictionary, clean manifest, split manifest và báo cáo chống leakage.

- [ ] Triển khai loader giữ ID và nhãn gốc; whitelist feature baseline chỉ dùng text_content, không dùng nguồn/nhãn/split/điểm lọc làm feature.
- [ ] Ghi lý do loại mẫu, duplicate exact và near-duplicate theo tiêu chí có version; không tự đảo nhãn.
- [ ] Chọn group từ thông tin có căn cứ; mọi biến thể cùng mẫu phải cùng group. Tách train/validation/calibration/test; số lượng/tỷ lệ chốt sau profile dữ liệu, không ép stratify khi số nhóm không đủ.
- [ ] Kiểm thử mẫu trùng khác ID, biến thể cùng nhóm, thiếu trường và split thiếu lớp; yêu cầu giao group/duplicate bằng 0 theo tiêu chí đã khóa hoặc báo giới hạn rõ.
- [ ] Chạy pipeline hai lần cùng input/config/seed, đối chiếu checksum và counts. Đóng băng test holdout; lưu manifest, không mở test để chọn cấu hình.

### Task 3 — Normalizer, mapping và detector thật

Backlog: CORE-01/02, RUL-02/03. Làm ngay sau khi chốt contract input, không phụ thuộc Task 2. Dùng bộ ca kiểm thử rules có nguồn và review riêng; không chờ dataset train. Những ngưỡng cần validation thực tế vẫn chưa được coi là đã nghiệm thu chất lượng khi thiếu đánh giá.

- [ ] Viết normalizer NFC/trim/gộp whitespace và mapping span về Source gốc; tách URL trong text và trường riêng bằng kiểm tra cú pháp, không fetch URL.
- [ ] Kiểm thử tiếng Việt tổ hợp, emoji, khoảng trắng lặp, URL nhúng, URL riêng và text/URL ở giới hạn độ dài.
- [ ] Triển khai FIN_R01–R05 từng luật với ngữ cảnh phủ định/cảnh báo/trích dẫn; ngưỡng tỷ lệ/kỳ hạn phải có config/version và review validation.
- [ ] Triển khai URL_R01–R04 khi có danh sách/config/nguồn cần thiết; kiểm thử thương hiệu ở path, URL lành tính và trường hợp thiếu dữ liệu danh sách. Luật chưa đủ điều kiện tiếp tục tắt.
- [ ] Chạy test detector/offset/policy và architecture guard; từng RuleMatch phải cắt đúng matched_text từ Source. Không dùng việc có catalog để đóng task detector.

### Task 4 — Train M1, calibration và artifact release

**Tạm hoãn — phía ML thực hiện.** Phần ứng dụng chỉ chuẩn bị yêu cầu artifact/interface; các bước bên dưới là tiêu chí bàn giao, không phải việc cần mở ngay.

Backlog: MLO-04, FND-03. Phụ thuộc Task 2. Đầu ra: M1_STAT TF-IDF + Logistic Regression, calibrator, ModelManifest, config và validation report.

- [ ] Chốt feature spec cho lệnh train/evaluate và cấu trúc release; dùng dependency scikit-learn/joblib đã có.
- [ ] Fit TF-IDF và classifier chỉ trên train; chọn cấu hình trên validation; calibrator dùng calibration partition hoặc quy trình out-of-fold đã mô tả, không dùng test.
- [ ] Xuất artifact/hash, positive class mapping, preprocessing version, supported profiles, data/split ID, seed, lệnh chạy và hardware record.
- [ ] Tính Macro-F1, precision/recall, PR-AUC, Brier/ECE trên validation; ghi phương pháp và mẫu số. Không đặt chỉ tiêu điểm tùy ý để gọi là đạt.
- [ ] Kiểm thử label mapping, checksum hỏng, thiếu calibrator, vectorizer fit nhầm split và tái lập predictions trong sai số số học đã khai báo. Không phát hành calibrated_probability nếu quy trình không hợp lệ.

### Task 5 — Phân tích thật qua CORE/API/DB

Backlog: CORE-03/04/05, BE-03, FND-02/03. Contract/ports, service orchestration, Cổng 1, lỗi, repository và test policy làm sau Task 3 mà không chờ Task 4. Nạp model/scoring/attribution và nghiệm thu end-to-end phụ thuộc gói ML hợp lệ; chưa đóng toàn bộ task khi mới có test double.

- [ ] Định nghĩa inference/store ports trong application; nạp artifact tại infrastructure và nối trong bootstrap. Giữ `AnalysisService.execute(request: AnalyzeRequest) -> EngineResponse` làm use case vào.
- [ ] Tổ chức thứ tự normalize/extract → Cổng 1 → inference khi cần → `domain.decide` → evidence → persistence/response. Không cần model để đưa guidance Cổng 1 nếu đủ căn cứ input/extractor.
- [ ] Kiểm tra manifest/hash/profile/ngôn ngữ; lỗi kỹ thuật trả Problem phù hợp, không ép sang ABSTAINED hoặc tạo score mặc định. Chốt mã lỗi profile trong spec trước khi code.
- [ ] Lưu P1/version bất biến và Source TTL qua repository/roles hiện có; API truy xuất không gia hạn TTL. Ghi latency đo thật.
- [ ] Evidence phải có Source/locator hợp lệ. Attribution chỉ xuất khi có phương pháp thực; nếu chưa có để rỗng và nêu giới hạn.
- [ ] Kiểm thử end-to-end bằng artifact thật và extractor thật: hai cổng, 0,42/0,58/0,80, HIGH không nâng điểm, thiếu/hỏng model, profile chưa hỗ trợ, source hết hạn và lỗi DB. Run tests Python/architecture; test DB chỉ trên DB test cô lập theo quyền được cấp.

### Task 6 — Workbench, batch và vận hành core

Backlog: FE-01/02/03/04, BE-04/06/07. Làm input/error/result components, batch validation/export và TTL theo contract ngay; fixture chỉ dùng trong harness/chế độ phát triển có nhãn. Inspector chưa có metrics ghi chưa đánh giá. Nghiệm thu phân tích thật đơn/batch phụ thuộc phần scoring Task 5 sau bàn giao ML.

- [ ] Tách component input/result/evidence trong `frontend/src/`; nối API thật và hiển thị loading, validation, unavailable, ABSTAINED/guidance, score/version.
- [ ] Highlight theo Source gốc, kiểm thử thủ công emoji/Unicode/URL riêng/nội dung dài; không hiển thị HTML người dùng như HTML tin cậy.
- [ ] Chốt batch limits/encoding/required columns trong feature spec; xử lý lỗi từng dòng, export kết quả an toàn khi mở bảng tính, không gọi LLM mặc định.
- [ ] Inspector đọc metrics/run thật; chưa có số liệu ghi chưa đánh giá. Không dùng biểu đồ fixture làm số đo model.
- [ ] Kiểm tra TTL cả DB/cache/tệp/log, request timeout và retry; chạy smoke từ FE đến DB/model. Verify FE bằng typecheck/build và thao tác UI, batch bằng integration tests phù hợp.

### Task 7 — Khóa release core và báo cáo tiến độ

Backlog: VAL-01/02, BE-07; phụ thuộc Task 5–6.

Khi chưa có artifact: bàn giao phiên bản không ML gồm capability/error/validation, normalizer/rules đã kiểm chứng, API/FE và chính sách độc lập; báo rõ các ca scoring chưa chạy. Giữ các bước release core bên dưới cho thời điểm đã tích hợp ML, không đổi nghĩa core thành bản có điểm giả.

- [ ] Đối chiếu POL, DATA, LIFE và phần ADP/EXP liên quan với ADD-03; mỗi PASS có test/run/evidence, phần chưa triển khai giữ NOT_RUN/BLOCKED.
- [ ] Chốt release manifest core và danh sách profile/luật hỗ trợ; ghi rõ phần chưa có hybrid/Agent/KN đầy đủ.
- [ ] Diễn tập ba kịch bản: phân tích có kết quả thật, thiếu ngữ cảnh, artifact/service lỗi; khởi động lại theo `docs/LOCAL_SETUP.md` bằng môi trường đã duyệt.
- [ ] Chuẩn bị demo, bảng validation, sơ đồ kiến trúc và phần dữ liệu/thiết kế Chương 1–4. Mốc 08–09/01 là demo kết quả đang có, chưa phải kết luận test cuối.

### Task 8 — Agent, fact mapping và P2 Shadow

Backlog: AGK-01/02/07 phần verification, RUL-04, BE-05, FE-05 phần hỏi đáp. Question bank, state machine, tính P2 thuần và test phiên có thể làm với P1 inject trong harness; tận dụng verification_store hiện có. Luồng thực với P1/P2 số chỉ nghiệm thu sau tích hợp model; input Cổng 1 ABSTAINED vẫn có thể đi theo guidance, P2=null.

- [ ] Chốt question bank CTX_R01–R07, fact_id, YES/NO/UNKNOWN/SKIPPED, provenance và ctx_policy_version; bổ sung DTO P2 đúng kiểu thay vì trường hiện chỉ nhận null.
- [ ] Cài state machine tối đa ba câu phù hợp, chọn ở ABSTAINED hoặc `0,35 ≤ P1 < 0,85`; không hỏi lại fact đã biết.
- [ ] Tính lại P2 từ tập fact hiện tại, dedup theo fact, giữ sàn P2 ≥ P1; CTX_R05 tự khai YES chưa có xác minh không nhận delta âm.
- [ ] Nối service/API/FE với revision/idempotency/source/session; không thay P1 và không tạo P2 số cho ABSTAINED.
- [ ] Kiểm thử AGT-01–08, retry đồng thời, cùng key khác payload, đổi YES→NO và source hết TTL; kiểm chứng UI giữ hai kết quả P1/P2 riêng.

### Task 9 — Knowledge, giải thích và ngân sách LLM

Backlog: AGK-03/04/05/06/07 phần explanation, FE-05 phần giải thích. Nguồn KN, retrieval/template, fallback, candidate review và quota policy có thể làm độc lập với ML. Harness được dùng evidence/P1 fixture có nhãn; tích hợp lời giải thích cho kết quả scoring thật chờ core/model. Không gọi LLM để bù cho việc chưa có model.

- [ ] Chuẩn bị nguồn UBCKNN/NHNN/SEC/FTC với provenance/quyền/locator/version và mẫu được duyệt; lúc thu thập phải mở nguồn gốc để xác minh nội dung còn phù hợp.
- [ ] Triển khai retrieval bằng DB/tool đã có, threshold chọn trên bộ review; HIT trả template, MISS không ép đủ Top-3. Giải thích chỉ viện dẫn nguồn thực sự hỗ trợ câu.
- [ ] Cài deterministic fallback trước, chạy được khi không cấu hình provider. Candidate khử PII, PENDING_REVIEW; publish qua review record và kb_version.
- [ ] Nếu cần dependency/provider mới, trình tên/phiên bản/mục đích/tác động trước khi cài hoặc cấu hình. Sau đó thực hiện call reservation nguyên tử 0–1 lần/lượt gốc; timeout/lỗi vẫn tính một lần, không retry ngầm.
- [ ] Nối giải thích vào API/FE; verify/poll/revision không reset quota. Chạy KN-01–08 bằng test counter/concurrency và test grounding/fallback; provider thật chưa được chạy không coi là đã nghiệm thu live integration.

### Task 10 — Encoder và hybrid có đối chứng

**Tạm hoãn — thuộc nhánh ML.** Phía ứng dụng chỉ nhận artifact/manifest khi sẵn sàng, kiểm tra tương thích và tích hợp runtime; không tự tìm dataset hoặc khởi động train/fusion.

Backlog: MLO-05/06, CORE-06. Phụ thuộc baseline/split ổn định; không chặn release core.

- [ ] Ghi hardware/resource probe và chọn một checkpoint phù hợp ngôn ngữ/dữ liệu; không mặc định PhoBERT/BGE-M3 phù hợp như nhau.
- [ ] Chốt dependency và khả năng chạy trước khi train; ghi rõ CPU/GPU, license/checkpoint/hash, chi phí tài nguyên và giới hạn input.
- [ ] Train M2_ENC, xây fusion từ OOF predictions hoặc tập riêng; calibration độc lập, không stacking bằng predictions in-sample.
- [ ] So sánh M1_STAT/M2_ENC/M3_RULE/M4_HYBRID trên cùng tập đủ tín hiệu và báo coverage; thiếu encoder thì gọi biến thể M4_CORE.
- [ ] Verify inference/evaluation parity và latency; chỉ phát hành version mới khi artifact/test đủ. Không có cải thiện thì báo nguyên kết quả, giữ cấu hình core để demo.

### Task 11 — Thực nghiệm cuối và hồ sơ ENG01

Backlog: VAL-03/04/05. Viết Chương 1–4 xuyên suốt; phần thực nghiệm cuối phụ thuộc cấu hình đã khóa ở Task 8–10.

Trong thời gian hoãn ML, tiếp tục kiểm thử hệ thống, contract, TTL, Agent/KN bằng harness và viết kiến trúc/thiết kế. TN-1/2/3, metrics phân loại/calibration và số đo end-to-end có model chờ đầu ra phía ML; không đưa kết quả harness vào bảng chất lượng mô hình.

- [ ] Khóa data/split/model/calibrator/policy/KB và protocol đo trước khi dùng test holdout; thay đổi sau khóa tạo run/version mới, ghi tác động tới tính độc lập của test.
- [ ] Thực hiện TN-1 random vs group split, TN-2 ablation M1–M4, TN-3 calibration/risk–coverage, TN-4 XAI/KN/LLM theo PID; thiếu nhánh nào báo thiếu nhánh đó.
- [ ] Xuất raw predictions, confusion matrix, metrics theo ngôn ngữ/nguồn/profile, run records và benchmark P95 có hardware/tải/điểm bắt đầu-kết thúc rõ.
- [ ] Review 100 mẫu XAI theo protocol cố định như PID nếu dữ liệu đủ; báo cách chọn, grounding/vi phạm/KN hit/call count, không coi citation whitelist là đủ chứng minh nội dung bám nguồn.
- [ ] Hoàn thiện Chương 5, giới hạn, hướng dẫn tái lập và demo; mỗi bảng số liệu truy về run. Rà 58 ca ADD-03 và trách nhiệm từng phía, không mặc định tất cả thuộc ENG01 standalone.
- [ ] Đóng băng tính năng, đóng gói release và kiểm tra khởi chạy theo hướng dẫn; không coi lock Windows là bằng chứng Linux/GPU đã chạy được.

### Task 12 — Adapter và bàn giao MFI

Backlog: INT-01/02/03. Thiết kế mapping có thể chuẩn bị sớm; tích hợp thực sau core và theo readiness MFI.

- [ ] Lập mapping EngineResponse→AnalysisChannel theo ADD-02, metadata Agent/KN đi riêng; converter UTF-16 dùng Source/matched_text thật.
- [ ] Giữ nguyên score/version; ABSTAINED projection null điểm/priority và rỗng evidence/attributions như contract; `include_explanation=false` bắt buộc cho engine trong MFI.
- [ ] Kiểm thử ADP-01–15; phân biệt test adapter cục bộ với ca cần ORC/ENG02/03. Fixture chỉ chứng minh mapping trong harness.
- [ ] Bàn giao release/manifest/OpenAPI/run record và issue mở; chỉ ghi tích hợp hoàn tất khi test với backend phía nhận và có biên bản thực tế.

## 5. Bắt đầu thực hiện và quản lý tiến độ

Thứ tự mở việc ngay: **contract input/Source + inference port → Task 3 → phần không ML của Task 5–6 → phần độc lập Task 8–9**. Thiết kế mapping Task 12 và viết tài liệu/kiểm thử hệ thống Task 11 làm khi cần. Task 1 phần dữ liệu, Task 2/4/10 và thực nghiệm ML Task 11 tạm hoãn, chờ bàn giao.

- [X] Mở feature đầu `specs/001-input-normalization/` với spec/plan/tasks cho Source/normalizer/mapping và test Unicode/URL. CORE-01 hoàn thành phần thuần; xem `reports/INPUT_NORMALIZATION.md`. Detector và API wiring còn pending.
- [ ] Chuẩn bị inference port và checklist nhận ML, kiểm thử thiếu artifact/profile chưa hỗ trợ; không retry acquisition hoặc mở pipeline train trong phạm vi đang làm.
- [ ] Hoàn thiện service/API/FE theo contract, hiển thị đúng trạng thái chưa có model; fixture có nhãn chỉ phục vụ phát triển/test.
- [ ] Sau mỗi deliverable, cập nhật BACKLOG.csv và evidence_path, sinh lại Markdown bằng `scripts/sync_doc_tables.py`; không tạo một backlog trạng thái thứ hai trong kế hoạch này.

Một đầu việc DONE cần đủ: deliverable đúng spec, kiểm chứng đạt, evidence truy được, tài liệu chạy cập nhật. Commit/push do người dùng quyết định; kế hoạch không tự cấp quyền thực hiện.

## 6. Verification và Constitution Check

Khi triển khai, chạy từ gốc repo và chỉ chạy kiểm tra liên quan:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -m "not integration"
.\.venv\Scripts\python.exe -m eng01.architecture_check
npm.cmd --prefix frontend run check
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe scripts/sync_doc_tables.py --check
```

Schema đổi: sinh lại bằng `python -m eng01.export_contracts`, kiểm tra diff và contract tests. DB đổi: integration tests theo `AGENTS.md`, trên DB cô lập; thao tác tạo/drop test DB phải theo quyền được cấp, không dùng dữ liệu thật. Không báo PASS khi test chưa chạy hoặc bị skip.

| Nguyên tắc | Kết luận cho lần lập kế hoạch | Bằng chứng/phạm vi |
| --- | --- | --- |
| I — Minimal diff | PASS | Lần điều chỉnh này chỉ sửa kế hoạch theo yêu cầu hoãn ML; không thay code, baseline hoặc trạng thái tracker |
| II — Kiến trúc | PASS | Phân công theo ARC-01, runtime không train/import MLOps, DTO qua contracts |
| III — Dependency | PASS | Không cài hoặc sửa dependency; encoder/provider là bước quyết định riêng |
| IV — Verify | PASS | Đã kiểm tra liên kết nội bộ, mã backlog, 58 mã nghiệm thu và diff tài liệu bằng lệnh ở lần bàn giao; không chạy application tests vì không đổi code |

## 7. Rà soát bao phủ

FR-01: Task 1/3/5/6/12; FR-02: Task 2/4/5/10; FR-03: Task 3/5/9; FR-04: Task 3/5/7; FR-05: Task 8; FR-06: Task 9; FR-07: Task 9/12. NFR về hiệu năng, grounding và lưu trữ: Task 5/6/9/11. TN-1–4: Task 11. Mục tiêu chất lượng/latency là nội dung phải đo, chưa phải kết quả đạt.

Review Focus đã gắn với test/deliverable ở từng task. Các interface mới phải được khóa trong feature plan trước implementation; bản này là kế hoạch toàn dự án, không thay thế đặc tả kỹ thuật của từng feature.

Việc hoãn ML thay thứ tự thực hiện và phân công, không xóa các yêu cầu chất lượng cuối dự án. Những task đang hoãn không phải DONE; báo cáo acquisition cũ chỉ phản ánh lần kiểm tra trước, không phải yêu cầu tiếp tục tải dữ liệu trong luồng hiện tại.
