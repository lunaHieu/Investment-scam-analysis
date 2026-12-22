# B11 · Tích hợp và ứng viên phần mềm nội bộ

**SOFTWARE_VERIFIED_INTERNAL** · source `163bffdea49194be1b6fd2d9faadef18c2a62424` · branch `feature/b11-system-integration-ci` · baseline `df8d797`.

B11.01–04 hoàn thành theo phạm vi phần mềm nội bộ đã duyệt. Luật, classifier, dense index và LLM giữ tắt. Không API ngoài, tải dependency/image/model, sửa phần Anti, migration mới hoặc push/merge. `production_eligible=false`. [Kế hoạch](../docs/superpowers/plans/2026-12-22-b11-system-integration-ci.md).

## Đầu ra theo task

| Task | Đã thực hiện và kiểm |
|---|---|
| B11.01 | Runner git archive; pin Python/Node/dependency/image; gate SHA/hash, đúng danh tính test và skip; schema Python; workflow Windows manual. |
| B11.02 | Khóa48ca trong6nhóm trước triển khai,48/48đạt; dữ kiện theo khoản/nguồn/thời điểm/quyền; ML handoff chỉ bằng metadata và bytes tổng hợp, không load model. |
| B11.03 | Lỗi DB, queue quota, retry/CAS, worker restart, stale answer, timeout double;2restore độc lập; replay/history/TTL/thu hồi/xóa; smoke API/worker/User/Admin localhost. |
| B11.04 | Runtime source ZIP có checksum trong manifest; scorer kiểm provenance trước khi xuất bảng; mapping58ID gốc; report, backlog và handoff. |

## Kiểm trên commit

| Nhóm | Kết quả |
|---|---|
| Backend không DB | 4805 PASS, 5 optional SKIP;2 cảnh báo sklearn đã có |
| PostgreSQL | 388 PASS, 19 optional SKIP; PG17.12/pgvector1.0.0, migration0018 |
| Frontend |45 Node test PASS, typecheck và build PASS |
| Browser |11 PASS gồm7 luồng DB thật và4 bộ hồi quy wire tổng hợp |
| Tập B11 |48/48 PASS;0ca bắt buộc còn lệch |
| API không model |1.000/1.000 request; P95 41.408ms, cận trên95% 43.283ms; giới hạn500ms |
| Lỗi bất ngờ |0/1.000; cận trên một phía95% 0.2991%, giới hạn1% |
| Restore |2/2 PASS, 2.267s và 2.235s, giới hạn1.800s/vòng |
| Static |Kiến trúc,44 JSON contract/schema và đồng bộ tài liệu PASS |

Các dòng có giao nhau và được chạy lại ở gate riêng; không cộng thành cỡ mẫu độc lập. Skip có danh tính cụ thể trong policy, gồm artifact/corpus vắng, live/model/index tắt và quyền symlink Windows; không tính là PASS.48ca và2restore bắt buộc không skip. [Danh sách thật](B11_GATE_RESULTS.json).

Số đo API dùng HTTP TestClient trong tiến trình và PostgreSQL thật; không gồm network/FE/model/provider/queue wait. Protocol khóa100cụm×10, concurrency2, warmup20riêng và bootstrap1.000lần. Cận lỗi0-event giả định Bernoulli độc lập; không suy bảo đảm thực địa từ thử nội bộ.

## Bằng chứng và tái lập

[48ca](B11_CASE_RESULTS.csv) · [58mapping](B11_ACCEPTANCE_MAPPING.csv) · [Hiệu năng](B11_PERFORMANCE.json) · [Restore](B11_RESTORE_RESULTS.json) · [Review](B11_RELEASE_REVIEW.md).

Log/JUnit/manifest/receipt,1.000số đo và archive nằm tại `reports/local/b11-163bffd-acceptance/`, được Git ignore. ZIP runtime source SHA256 `5cadaf9877bae92df34d6177a7906cb87431f347f16ed6709b78ec2daaabede0` không có dependency, model, test texts, dataset, credential hoặc dump; không phải gói deploy ngay.

Nguồn và DB mới, dependency tái dùng khớp pin. Python3.13.2/Node22.20.0 đã kiểm; lock gốc ghi3.12 nên không chứng nhận cài3.12mới hoặc cài dependency sạch từ cache. Remote workflow `CONFIGURED_NOT_RUN`, một job Windows chạy các bước tuần tự, chưa chứng nhận runner GitHub.

```powershell
$env:PYTHONPATH='src'
& $env:B11_PYTHON scripts/check_b11.py --output reports/local/b11-new-run
```

`B11_PYTHON` trỏ Python3.13.2 đã chuẩn bị đúng pin. Cần Node22.20.0, node_modules, Chrome và Docker Desktop/image đã pin; không tự tải. Chọn output mới, commit source trước. Runner chỉ tạo/xóa DB/container thuộc lượt chạy và giữ exitcode/log lỗi.

Kiểm lại bằng `scripts/check_product_release.py` trong chính archive nguồn, truyền `--manifest`, `--evidence-dir`, `--source-commit`. Bộ chấm `scripts/evaluate_b11.py` cùng archive chỉ xuất bảng sau khi hash/SHA/coverage đạt. `scripts/b11_inventory.py` chỉ làm mới danh sách test khi đã review; runner không tự sửa inventory.

## Mapping tên test dự kiến sang kiểm thật

| Work packet | Kiểm thật |
|---|---|
| goal_tool_context_poisoning_and_secret_canaries |B11-AUTH-05/06 và hồi quy B06/B07 |
| locked_eval_and_trace_steps_reproduce_on_commit |test_locked_pg_trajectory/test_locked_contract_case,48ID và archive |
| critical_test_skip_blocks_release_claim |test_counterexamples_block_release[required_skip] và inventory |
| clean_environment_smoke_with_pinned_components |preflight/archive, test_candidate_api_worker_history_and_admin; dependency tái dùng được công bố |
| provider_timeout_db_fault_and_backpressure_have_safe_states |B11-FAULT-04/05/07 |
| candidate_cannot_promote_without_quality_and_activation_record |test_complete_software_evidence_is_not_production và synthetic_quality |
| approved_load_latency_cost_budgets |test_locked_non_model_api_latency; chi phí API thật NOT_RUN |

## Cổng còn mở

58ca baseline giữ nguyên expected/status gốc. Chỉ map legacy/superseded/counterpart, không suy PASS toàn bộ ADD-03. VAL-01 còn phần chưa chạy đúng hợp đồng gốc.

| Mục | Bằng chứng và phần thiếu |
|---|---|
| RQ1 phân loại chiến dịch |ML nhánh riêng, artifact chưa vào candidate; NOT_RUN |
| RQ2 encoder/hybrid |Chưa chạy ablation model trong B11 |
| RQ3 calibration/từ chối |Kiểm phần mềm thiếu thành phần; ECE/coverage thực NOT_RUN |
| RQ4 giải thích/câu hỏi |Kiểm invariant/luồng tổng hợp; đánh giá người dùng/A0–A3 chưa chạy |
| RQ5 KN và ngân sách |Lifecycle/revoke/replay/ledger với double đạt; retrieval quality/actual provider sends chưa đo trong B11 |
| RQ6 đổi nguồn/thời gian |48ca tổng hợp không chứng minh độ tổng quát thực địa |

ML/dense/LLM quality, quyền kích hoạt, receiver MFI thật và pilot B12 giữ cổng riêng. Screen reader tiếp tục cải thiện sau theo duyệt. Không có ca bắt buộc còn lệch ở phạm vi phần mềm được kiểm.

## Change Ledger

| File | Symbol/phần | Lý do |
|---|---|---|
| src/eng01/contracts/release_evidence.py |ReleaseEvidence |Envelope nội bộ, không cấp activation |
| src/eng01/export_contracts.py |main |Schema độc lập env, runtime flags không đổi |
| scripts/check_b11.py |execute/package |Archive/pipeline/checksum |
| scripts/check_product_release.py |check_release/performance_valid |Pin identity/hash và chấm lại số đo |
| scripts/evaluate_b11.py |evaluate |Xuất từ receipt đã kiểm provenance |
| scripts/b11_inventory.py, b11_statistics.py, b11_handoff.py |inventory/statistics/validate_handoff |Danh tính test, thống kê và ML contract trơ |
| tests/test_*b11*.py, tests/b11_restore_drill.py |Integration/drill |48ca, hồi quy và phục hồi thật |
| frontend/tests/delivery-system-browser.mjs |User/Admin |Tách credential, reload, không lưu token |
| .github/workflows/product-checks.yml |Manual job |CI cấu hình, chưa chạy remote |
