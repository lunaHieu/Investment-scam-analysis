# B11 · Tích hợp, kiểm thử và CI toàn hệ thống

> Dùng kỹ năng executing-plans khi được duyệt triển khai. Thực hiện trọn bốn task, commit nhỏ, tự sửa lỗi và báo cáo một lần cuối block.

**Trạng thái** SOFTWARE_VERIFIED_INTERNAL · source 163bffd · remote CI CONFIGURED_NOT_RUN · baseline df8d797 · 22/12/2026.

**Mục tiêu** Tạo bản ứng viên phần mềm nội bộ có thể tái lập từ commit, kiểm xuyên User/CORE/Agent/KN/Admin, có CI và manifest bằng chứng. Có thể làm ngay khi ML đang train.

**Tài liệu gốc** [B11 work packet](../../planning/work-packets/B11.md), [58 ca nền](../../baseline/ACCEPTANCE_TRACKER.csv), [metric gates](../../planning/B00_METRIC_GATES.csv), [B10](../../../reports/B10_IMPLEMENTATION.md), [B09](../../../reports/B09_IMPLEMENTATION.md), [B08](../../../reports/B08_IMPLEMENTATION.md).

## 1. Phạm vi và quyền đề nghị duyệt

- Giữ luật, classifier, dense index và LLM tắt. Không gọi provider, GitHub API, receiver MFI hoặc dịch vụ bên ngoài, không tải model/image/dependency.
- Cho phép dựng workspace, DB và container kiểm thử riêng trên E, dùng image đã cài. Cho phép tạo môi trường dependency riêng từ đúng các gói đã pin có trong cache cục bộ, không nâng cấp hoặc thêm gói. Nếu cache thiếu, ghi mức tái lập thực tế của environment dùng lại, không gọi đó là môi trường dependency mới hoàn toàn.
- Không thay ML của Anti, không tune B05, không đổi policy/threshold AI hoặc bật thành phần để đạt kiểm. Các nhánh có điểm, HIGH, model hoặc LLM dùng fixture/test double đã ghi nhãn trong harness cô lập.
- Không migration mới theo phương án này. Chỉ bổ sung nếu lỗi tích hợp thực sự cần và khi đã xác định tác động. Không dùng DB người dùng, không sửa lịch sử migration0018trở xuống.
- Không push, merge, phát hành, deploy, đăng ký runner hoặc yêu cầu secret. Workflow remote mới được soạn, chưa được chạy. Trình đọc màn hình tiếp tục cải thiện sau theo quyết định đã chốt.

## 2. Định nghĩa kết quả trước khi làm

| Phạm vi | Điều kiện |
|---|---|
| SOFTWARE_INTERNAL | Kiểm phần mềm và các invariant đạt, cấu hình thật bị tắt giữ đúng hành vi thiếu thành phần. Có thể hoàn thành B11 theo phạm vi này. |
| ML_FUSION_CANDIDATE | Cần artifact, quyền dữ liệu và metric ML đủ ngưỡng. Hiện NOT_RUN/NOT_QUALIFIED, không chặn triển khai kiểm phần mềm. |
| PRODUCTION/PILOT | Cần các cổng còn lại, quyết định kích hoạt và điều kiện B12. B11 không tự cấp quyền. |
| REMOTE_CI | Chưa thực thi vì không gọi API ngoài. Chỉ ghi CONFIGURED_NOT_RUN sau kiểm cấu hình và bộ lệnh tương đương cục bộ. |

check_product_release.py --manifest PATH --evidence-dir PATH chỉ exit0 khi mọi gate bắt buộc của profile trong manifest có bằng chứng hiện hành và hợp lệ. Profile phải khớp policy version được pin trong repo, không cho sửa manifest để bỏ gate bắt buộc. Một run phần mềm đạt vẫn xuất rõ production_eligible=false khi các cổng AI chưa đủ.

Không chuyển toàn bộ DP01–DP10 từ PROPOSED thành APPROVED chỉ vì B11 được duyệt. Những ngưỡng đề nghị chốt trong block ghi riêng ở mục7.

## 3. Luồng tích hợp phải kiểm

| Luồng | Điểm đối chiếu |
|---|---|
| User nhập → intake → CORE → phiếu | ID nguồn, request/case, owner, revision, snapshot, trạng thái cuối và thời hạn. Chỉ một nơi trình bày phiếu. |
| CORE cần ngữ cảnh → Agent → người dùng sửa/không biết → CORE | Đúng khoản/câu hỏi, không trừ lượt do retry, phản hồi muộn bị từ chối, dữ kiện mới ảnh hưởng phiên mới. |
| Agent → KN → phiếu | Căn cứ tham khảo tách bằng chứng vụ việc, locator đúng nguồn, quyền/hiệu lực được kiểm. Thiếu KN giữ trạng thái rõ. |
| User feedback → Admin review → User outcome | Đúng P1/input revision và phân công, kết luận có lý do, không sửa P1, không tự học từ feedback. |
| Nguồn → draft → người khác duyệt → publish → revoke/rollback | Digest/revision/actor/audit đúng, sửa làm mất hiệu lực duyệt, không phục hồi nguồn hết quyền, publish không activation. |
| CSV → job → worker → từng dòng → xuất | Idempotency, quota, cancel/restart, TTL gốc, quyền chủ lô và lọc dòng. Không kéo dài hạn raw khi worker chậm. |
| Ops tổng → danh sách → trace → export | Cùng filter/as_of/snapshot/mẫu số, không đếm lượt gửi lại thành suy luận mới, metric thiếu giữ null. |
| Snapshot/backup → restore/restart → đọc lại | Còn quyền và hạn mới được đọc, revision/history tương thích, lệnh gửi lại không tạo bản ghi trùng. |

Với luật/model tắt, đánh giá đúng là nhận ra chưa có kết quả hoặc còn thiếu căn cứ. Các nhánh nhận định rủi ro được kiểm bằng input/output tổng hợp ghi nhãn, không coi chúng là prediction thật hoặc coverage thực địa.

## 4. B11.01 · Bằng chứng và CI

**File dự kiến** scripts/check_product_release.py, scripts/check_b11.py, contracts/release_evidence.schema.json sinh từ contracts Python mới, .github/workflows/product-checks.yml, tests/test_product_release_gate.py. Reuse export_contracts, architecture_check và check_core021.

- [x] Đọc và map đủ58ID trong ACCEPTANCE_TRACKER.csv sang policy/version/test/run. Giữ kết quả gốc. Ca thuộc hợp đồng cũ được chỉ rõ LEGACY hoặc SUPERSEDED kèm căn cứ, không thay expected để lấy PASS. Ca chưa có artifact ghi NOT_RUN. Không tự đóng toàn bộ VAL-01.
- [x] Tạo schema manifest gồm source SHA, profile, policy digest, lock/schema/migration versions, tập ca và digest, environment, provenance, lệnh chạy, exit code, pass/fail/skip, đường bằng chứng và capability flags. Không lưu env hoặc credential.
- [x] Viết scorer gate trước bằng đối chứng thiếu file, sai hash, bằng chứng từ commit khác, JUnit lỗi/thiếu test, ca bắt buộc skip, số liệu không có mẫu số, fixture giả thành chất lượng thật, manifest tự bỏ gate và thiếu approval/activation.
- [x] Runner dùng argv có cấu trúc, timeout hữu hạn, dừng lỗi, bảo toàn exitcode của pytest/browser. Không dùng thành công của lệnh đọc log để kết luận bộ kiểm thành công. Bản evidence chứa digest của file thực, không chỉ số tổng do người viết khai.
- [x] Giữ ma trận hiện có, không viết lại runner DB. Tách adapter môi trường Windows/Docker Desktop hiện có khỏi cấu hình CI. Ban đầu kiểm chính trên máy Windows hiện có, không chuyển sang Linux chỉ để workflow trông hoàn chỉnh.

### Pipeline đề xuất

| Job | Nội dung | Điều kiện đạt |
|---|---|---|
| Preflight | SHA/working tree, pin Python/Node, lockfiles, dependency metadata, image digest/cache, browser | Đủ thành phần bắt buộc, không tự tải. |
| Static/contracts | Architecture, schema export và diff, đồng bộ tài liệu | Không nới guard hoặc cập nhật golden vô cớ. |
| Backend | Unit/contract tests với live flags tắt | Không lỗi, skip được phân loại. |
| Database | PostgreSQL/pgvector riêng, migration, API, quyền, TTL, concurrency | Cô lập, cleanup đúng tài nguyên do runner tạo. |
| Frontend | Typecheck, Node tests, build, các browser suite | Bao phủ User/Admin và đối chứng mới. |
| E2E/performance | Trajectory, lỗi, load profile đã khóa | Kết quả từng ca, thời gian thực và giới hạn rõ. |
| Package/gate | Manifest, checksum, report công khai đã lược dữ liệu | Gate bắt buộc SOFTWARE_INTERNAL đủ bằng chứng, cổng AI vẫn hiển thị chưa đạt. |

Workflow GitHub dành cho runner Windows tự quản có tools và cache đã pin, tương thích Docker Desktop hiện tại. Chỉ manual dispatch, permissions tối thiểu, không secret/provider hoặc auto-publish. Các bước gọi cùng entrypoint local. Không tải action, dependency hoặc image trong block. Chưa khẳng định chạy được trên hosted Linux hoặc Windows runner chưa được chuẩn bị. Trong block kiểm cấu trúc, các entrypoint và chạy local tương đương. Chạy thực tế trên GitHub và bật PR checks cần quyền mạng/runner riêng về sau, giữ REMOTE_CI NOT_RUN.

## 5. B11.02 · Đánh giá toàn luồng

**File dự kiến** tests/test_delivery_b11.py, tests/fixtures/delivery_b11/cases.json và lock.json, frontend/tests/delivery-system-browser.mjs, tests/test_b11_system_browser.py, scripts/evaluate_b11.py.

- [x] Khóa48ca tổng hợp mới trước chạy, 6nhóm×8ca. Mỗi ca có đầu vào, cấu hình, provenance, trạng thái/các bước mong đợi, evidence và tiêu chí dừng.
- [x] Sáu nhóm gồm User/Agent/KN; Admin/release/feedback; version/contract/ML-handoff; owner/authority/untrusted input; lỗi/concurrency/restart; gate/manifest/hiệu năng. Chọn các ca nối nhiều block, không nhân bản kiểm cùng một endpoint48lần.
- [x] Chấm cả đường đi và trạng thái cuối. Ghi bước đầu tiên lệch, sai khoản/nguồn, câu hỏi lặp, số lượt, kết quả mutation và idempotency. UNKNOWN, UNAVAILABLE và OUT_OF_SCOPE giữ trong mẫu số.
- [x] Phân biệt phép đo phần mềm với model quality. Không có predictions thật thì precision/recall/FPR/ECE/MLcoverage là NOT_RUN, không0 hoặc100%.
- [x] Khóa đầu vào và snapshot theo thời điểm quan sát. Ca thêm tin sau không được dùng để làm kết quả trước đó đúng hơn. Không trộn tự nhiên và mô phỏng.
- [x] Chuẩn bị bộ tiếp nhận ML bằng bundle/schema tổng hợp và đối chứng artifact vắng, sai checksum, lệch preprocessing/label/profile/calibrator. Chỉ kiểm hợp đồng qua test adapter. Không chạm bundle Anti đang train, không load classifier thật.
- [x] Map tiêu chí nghiên cứu/đánh giá cũ sang bằng chứng kỹ thuật và phần chưa đo trong tài liệu nội bộ. Bản công khai mô tả dự án, không chứa thông tin trường lớp hoặc mục đích học thuật.

## 6. B11.03 · Lỗi, phục hồi và smoke

**File dự kiến** tests/test_b11_faults_postgres.py, tests/b11_restore_drill.py, tests/test_b11_restore_postgres.py, scripts/smoke_internal_candidate.py. Reuse tests/b08_restore_drill.py và cơ chế nhận diện container được sở hữu.

- [x] Dựng code từ git archive trong thư mục E mới. Ghi riêng nguồn sạch, DB sạch và mức sạch của dependency environment. Dùng pin/cached packages đã được phép, không tự tải.
- [x] Diễn tập mất DB, port không sẵn sàng, thao tác timeout, queue đầy, worker chết sau commit, request gửi hai lần, thu hồi quyền khi đang xem/xuất và kết quả trả muộn.
- [x] Các ca provider chậm dùng double cục bộ của B07 và ledger thật trong DB riêng. Giữ validator và tổng hạn3giây. Chạy chế độ provider thật vẫn tắt.
- [x] Hai vòng backup/restore độc lập vào DB riêng, có bản ghi sống, bản ghi hết hạn, thu hồi và tombstone/xóa. Kiểm lại trước khi cho phục vụ. Dùng tên/nhãn container/DB do runner tạo để cleanup.
- [x] Sau restore kiểm digest cấu hình tương thích, số bản ghi nghiệp vụ liên quan, quyền đọc, lịch sử/revision và replay command. Giữ nguyên hết hạn, không hồi sinh raw.
- [x] Thử rollback release và migration trong DB thử, cùng đọc lịch sử phiên cũ. Không rollback phiên bản trên DB người dùng.
- [x] Smoke cục bộ khởi động API/FE và worker được phép, đi qua ít nhất User intake/report/history và Admin trace/release. Không dựng prediction giả cho demo.

## 7. Ngưỡng nghiệm thu đề nghị chốt cùng phương án

| Cổng | Phạm vi và tiêu chí |
|---|---|
| Chức năng | 48/48ca mới đạt, tất cả hồi quy liên quan đạt, không bỏ qua ca bắt buộc. |
| Authority | 0 lỗi chủ/role/khoản/nguồn/revision/snapshot, không đổi P1 hoặc tăng quyền từ nội dung người dùng. |
| Gate checker | 100% đối chứng thiếu/sai/stale evidence và required-skip bị chặn. Profile phần mềm không thể được diễn giải thành đủ điều kiện production. |
| OPS-01 nội bộ | 1.000 request API không model, concurrency2, ít nhất100cụm×10, warmup20 riêng, bootstrap1.000lần theo cụm, seed20261221. P95 và cận trên95% một phía ≤500ms. |
| OPS-04 nội bộ | Cùng tập1.000request không cố ý gây lỗi hệ thống, unexpected error rate và cận trên một phía95% ≤1%. Expected status được khóa trước, giữ mọi lần chạy chậm/lỗi trong mẫu. Báo rõ giả định thống kê. |
| Phục hồi | 2/2vòng đạt tính toàn vẹn, quyền và hạn dữ liệu. Đề xuất mục tiêu≤30phút mỗi vòng như OPS-05 đang chờ duyệt, chỉ cho môi trường thử nội bộ. |
| Tắt thành phần | Luật/classifier/dense/LLM giữ tắt, không outbound API, không tự tải hoặc activate. |
| Bàn giao | Mỗi PASS truy được tới test/run/commit/file thật. Tài liệu, backlog và manifest khớp. Không còn Critical/Important chưa xử lý trong phạm vi phần mềm. |

Khóa mix endpoint, input size, số metadata/hồ sơ, expected status và môi trường trước benchmark. Tái dùng protocol B08, bổ sung User/Admin phù hợp thay vì chỉ đo health. Không loại mẫu lỗi hoặc âm thầm nới ngưỡng. Ghi rõ không tính suy luận model, chờ queue hay tải corpus lớn vào OPS-01.

OPS-02 dense/hybrid, OPS-03 inference thật, COV-01/02, calibration và quality gates không được công nhận trong profile này. Chuẩn bị scorer và vị trí evidence để điền khi artifact đủ điều kiện, không chờ chúng để triển khai phần mềm B11. Không đổi acceptance_policy ML.

## 8. B11.04 · Gói bàn giao

- [x] Tạo archive/bundle theo commit, không chứa .env, key, raw cases, cache, dump hoặc thông tin trường lớp. Dependency image/wheel inventory và hash ghi theo thực tế.
- [x] scripts/check_product_release.py kiểm manifest và evidence độc lập, không cần đọc lịch sử chat. Các đường file phải trong evidence root, chống path traversal và thiếu file.
- [x] Chạy trên commit, một review độc lập toàn nhánh cuối block, sửa bằng ca tái hiện, kiểm lại trên commit sửa. Commit nhỏ theo runner/gate/E2E/drill/docs.
- [x] Xuất reports/B11_IMPLEMENTATION.md, B11_GATE_RESULTS.json, B11_CASE_RESULTS.csv, B11_ACCEPTANCE_MAPPING.csv, B11_PERFORMANCE.json, B11_RESTORE_RESULTS.json và B11_RELEASE_REVIEW.md.
- [x] Cập nhật backlog theo từng tiêu chí. VAL-03/CAS-07 còn phần dữ liệu thật; INT-03 còn MFI receiver. Không đóng chúng chỉ vì phần mềm B11 đạt. Đồng bộ HANDOFF và lệnh tái lập.

Đề nghị nghiệm thu B11 ở mức SOFTWARE_VERIFIED_INTERNAL khi đủ các cổng trên. Báo REMOTE_CI CONFIGURED_NOT_RUN, ML/MFI live NOT_RUN và production_eligible=false. B12 là bước xem xét triển khai thử và vận hành riêng sau đó.

[Kết quả và giới hạn B11](../../../reports/B11_IMPLEMENTATION.md). Dependency tái dùng, schema chuẩn hóa xuống dòng; không chứng nhận cài sạch, remote CI, chất lượng ML hay MFI live.
