# MLOps: dữ liệu, model và phục vụ dự đoán Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox ('- [ ]') syntax for tracking.

**Goal:** Hoàn thiện phạm vi MLOps: dữ liệu, model và phục vụ dự đoán theo các block được chủ dự án duyệt.

**Architecture:** Tái sử dụng modular monolith và public facades. Contracts/ports giữ ranh giới; CORE quyết định, Agent/KN/LLM bổ sung theo quyền, infrastructure thực hiện I/O.

**Tech Stack:** Python, PostgreSQL/pgvector và React/TypeScript hiện có; model/provider/dependency mới phải có gói DP04/DP05 được duyệt trước sử dụng.

**Spec:** [025 product delivery](../../../specs/025-product-delivery/spec.md); [kế hoạch tổng](../../planning/AI_AGENT_DELIVERY_PLAN.md); [interface catalog](../../planning/AI_AGENT_INTERFACE_CATALOG.md).

## Global Constraints
- Kế hoạch tổng thể đã duyệt; chỉ B00 được giao thực thi ở đợt này. Nội dung gói quyết định B00 còn chờ chủ dự án duyệt. Giữ production rules và real ML tắt; không tự bật sau khi test pass.
- Không ghi đè phần Anti; preflight HEAD/dirty paths và migration revision. Chỉ sửa file thuộc block; commit nhỏ theo đầu ra.
- CORE giữ quyết định; SELF_DECLARED, SIMULATED và INDEPENDENT_VERIFIED không thay thế nhau; reference KN không xác minh vụ việc.
- Giữ tối đa 3 câu hỏi toàn phiên, tối đa 1 LLM attempt/lượt gốc và timeout 3 giây; nhánh KN hit/abstain/include_explanation=false/MFI có 0 sends.
- SOFTWARE_ACCEPTED, QUALITY_QUALIFIED, ACTIVATED là ba điều kiện riêng. Policy chất lượng chưa ký hoặc thiếu quyền dữ liệu/môi trường thì báo BLOCKED.
- Không cài/tải hoặc gọi provider trước khi được duyệt chính xác model/package/phiên bản/quyền/chi phí; không tự mở rộng ngân sách bằng retry hay reflection.
- B00 ghi execution profile: $pythonExe là interpreter đã khóa, PYTHONPATH=src, test DB riêng và secret references; không hardcode credential.

## Review Focus
1. Đổi owner/khoản/revision sau khi đã có kết quả: output cũ không được tái dùng; kiểm ở B02/B06/B08/B09.
2. Nguồn bị thu hồi hoặc thiếu quyền: không tái dùng trong index/generation mới; kiểm ở B01/B04/B07/B08/B12.
3. ML/provider/DB lỗi hoặc disabled: trạng thái trung thực và fallback đúng, không fake score; kiểm ở B03/B07/B08/B11.
4. Nhiều câu/khoản và khoảng thời gian khác nhau: evidence không chuyển sai khoản/kỳ; kiểm ở B02/B05/B06.
5. Retry, restart và request đồng thời: không gửi/gán quota/publish hai lần; kiểm ở B06/B07/B08/B10/B12.

Các lớp input trên được sở hữu bởi test đã nêu trong block tương ứng của bộ năm subplan; không yêu cầu mỗi subplan tự xây lại chức năng của khối khác. Mọi task thừa hưởng cổng nghiệm thu của block, không được chỉ sửa để pass một fixture.

<a id="b01"></a>
## B01 — MLOps dữ liệu, nhãn, chia tập và bộ đánh giá

**Owner:** MLOps (phối hợp Anti). **Phụ thuộc:** B00. **Mục tiêu:** Bàn giao data release có quyền dùng, nhãn/provenance và split tái lập; evaluation tách khỏi dữ liệu dùng sửa hệ thống.

**Files đề xuất:**
- Modify: src/eng01/mlops/acquisition.py
- Modify: src/eng01/mlops/dataset.py
- Modify: src/eng01/mlops/evaluation.py
- Modify: scripts/prepare_ml_kaggle_v1.py
- Create: tests/test_delivery_b01.py

**Interfaces:**
- audit_training_release(manifest: dict) -> DataAuditReport; DataAuditReport nằm trong eng01.mlops.dataset và chỉ dùng ngoại tuyến

### Task B01.1: Đối soát dữ liệu Anti, cách ly nguồn/quyền/nhãn/ngôn ngữ chưa rõ; clean/dedup/group trước split.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b01_unlicensed_or_unknown_source_quarantined — **Assert:** Nguồn thiếu license hoặc quyền đúng mục đích nằm quarantine, không vào train/calibration/test.
  - test_b01_no_duplicate_or_group_crosses_splits — **Assert:** Giao ID/nội dung gần trùng/nhóm chiến dịch giữa các split bằng 0; augmentation theo cùng nhóm.
  - test_b01_preprocessor_fits_train_only — **Assert:** Vocabulary/scaler/sampling chỉ fit train; thay test không làm đổi tham số fit.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b01.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b01.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B01.2: Khóa train/validation/calibration/test, evidence/answerability sets, hard negatives và challenge tiếng Việt; ghi quy trình gán nhãn/phân xử.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b01_test_lock_changes_on_content_edit — **Assert:** Sửa nội dung/nhãn/split làm đổi lock hash; evaluator từ chối manifest cũ.
  - test_b01_unknown_and_synthetic_labels_not_promoted_to_gold — **Assert:** UNKNOWN, nhãn AI và synthetic giữ provenance riêng; không tăng gold_count khi chưa adjudicate.
  - test_b01_label_disagreements_require_adjudication_and_slice_report — **Assert:** Nhãn bất đồng giữ pending, có reviewer/reason/evidence và báo tỷ lệ bất đồng theo slice; không để một AI judge tự đặt gold.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b01.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b01.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Chạy lại cùng release cho cùng số raw/clean/quarantine, group/split hashes; giao nhóm giữa partitions bằng0.
- Nhãn gốc/nguồn nhãn/quyền/mục đích/ngôn ngữ/synthetic được giữ; unknown không tự gán thành scam hoặc benign.
- Data/test/relevance locks tồn tại trước chạy; tập đã mở dùng sửa lỗi được đổi vai thành regression, không gọi lại holdout độc lập.
- Corpus tự nhiên, mô phỏng và evidence được báo riêng; kế hoạch rà nhãn được duyệt, không coi nhãn AI hoặc feedback là gold.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

<a id="b03"></a>
## B03 — MLOps model, calibration/fusion, serving và XAI

**Owner:** MLOps + BE (phối hợp Anti). **Phụ thuộc:** B01. **Mục tiêu:** Nghiệm thu candidate có thật, nối serving có capability và attribution đúng model; challenger được đánh giá riêng.

**Files đề xuất:**
- Modify: src/eng01/mlops/training.py
- Modify: src/eng01/mlops/evaluation.py
- Modify: src/eng01/mlops/export.py
- Modify: src/eng01/infrastructure/ml_inference.py
- Modify: tests/test_ml_core_integration.py
- Create: src/eng01/infrastructure/ml_fusion.py
- Create: src/eng01/infrastructure/model_attribution.py
- Create: src/eng01/application/model_factory.py
- Create: tests/test_delivery_b03.py

**Interfaces:**
- make_model_ports(release: ProductReleaseManifest, snapshot_texts: Mapping[tuple[str,str],str]) -> tuple[MlPort | None, FusionPort | None]
- explain_model(bundle: LoadedMlBundle, source: Source) -> tuple[ModelAttribution, ...]

### Task B03.1: Tái hiện candidate Anti bằng bundle/hash/parity và môi trường đã duyệt; so M1/calibration, ghi quyết định M2/fusion theo ADR 001/004.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b03_bundle_parity_and_version_mismatch_fail_closed — **Assert:** Prediction parity trên cùng bundle trong môi trường khóa; incompatible version hoặc artifact hash lỗi bị từ chối.
  - test_b03_calibration_never_fits_test_or_in_sample_fusion — **Assert:** Calibrator không fit test; fusion học từ OOF/held-out đúng kế hoạch, không prediction train in-sample.
  - test_b03_unsupported_language_profile_unavailable_not_score_zero — **Assert:** Profile/ngôn ngữ ngoài phạm vi trả UNAVAILABLE, không probability=0 và không quality claim.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b03.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b03.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

### Task B03.2: Nối model/fusion qua snapshot khoản, thêm attribution theo scale/phương pháp thật và kiểm bằng phép bỏ đoạn có evidence.

- [ ] RED: thêm các ca sau trước khi sửa, với expected result theo tên ca và các bất biến/spec; khóa fixture mới, lưu nhãn/evidence/hash trước khi chạy:
  - test_b03_prediction_uses_exact_target_snapshot — **Assert:** Đổi snapshot/target chỉ ảnh hưởng nhánh đúng; kết quả cũ bị loại.
  - test_b03_attribution_reconciles_declared_model_scale — **Assert:** Tổng attribution khớp output scale/method được khai báo trong sai số policy; kèm limitation, không gọi là quan hệ nhân quả.
  - test_b03_missing_branch_has_no_renormalized_fake_prediction — **Assert:** Thiếu nhánh ML/fusion giữ trạng thái đúng; không tái chuẩn hóa trọng số để bịa prediction.
- [ ] Chạy & $pythonExe -B -m pytest tests/test_delivery_b03.py -q. Trước implementation, xác nhận FAIL vì thiếu hành vi yêu cầu, không phải lỗi setup hoặc import ngoài phạm vi.
- [ ] GREEN: triển khai tối thiểu trong các file/Interfaces ở trên; tái dùng ports và schemas, không đổi quyền/quota hay tự hạ tiêu chí.
- [ ] Chạy lại & $pythonExe -B -m pytest tests/test_delivery_b03.py -q: tất cả ca của task PASS; nếu cần DB/encoder/browser thật thì manifest ghi đúng môi trường, không đổi thành simulator để nhận PASS.
- [ ] Chạy regression liên quan và architecture_check; kiểm kết quả đối chứng, các giới hạn và quyền của block. Commit riêng phần task đã kiểm, không stage file người khác.

**Nghiệm thu block:**
- Model/calibrator/preprocess/data/split/dependency versions và hashes kiểm được; lệch sklearn không bị bỏ qua để cho PASS.
- Báo metrics theo tiếng Việt/profile và confidence intervals/cỡ mẫu; policy chưa duyệt hoặc data không đạt thì EXPERIMENT_ONLY, không QUALITY_QUALIFIED.
- M2/F1 chỉ phát hành nếu đối chứng cùng tập chứng minh lợi ích; mọi fit và lựa chọn ngưỡng tránh final test leakage.
- Attribution có method/scale/limitation/locators; rule highlights, RRF hoặc fusion weights không được giả làm model attribution. Runtime mặc định vẫn không bật model.

- Bàn giao đầy đủ commit/manifest/tập khóa/lệnh/kết quả/từng ca lệch/rollback; chạy lại kiểm trên commit. Chỉ ghi SOFTWARE_ACCEPTED hoặc QUALITY_QUALIFIED đúng phạm vi; activation cần record riêng.

## Xác minh và bàn giao
Python: & $pythonExe -B -m eng01.architecture_check phải PASS; pytest không tích hợp theo execution profile phải không có regression. Test tích hợp chạy trên DB riêng khi block dùng persistence; kiểm migration/rollback bằng phiên bản được cấp sau preflight. FE chạy unit/build và browser suite hiện có cộng suite mới, không thay browser thật bằng snapshot tĩnh. B11 xác minh toàn bộ môi trường sạch. Nếu môi trường/phê duyệt thiếu thì ghi NOT_RUN/BLOCKED cùng ảnh hưởng; không báo nghiệm thu phần đó.

Cập nhật backlog và HANDOFF theo bằng chứng. Thực hiện trọn block đã duyệt, tự sửa lỗi, commit nhỏ, báo cáo một lần; không dừng để hỏi duyệt từng test hay từng task.
