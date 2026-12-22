# B12 — Chạy thử nội bộ

INTERNAL_REHEARSAL_VERIFIED trên source `74e2bf4128d18b36b303d1561b4a5b8b5a4bc229`, nhánh `feature/b12-internal-rehearsal`, ngày 2026-12-23.

B12.01–03 đã kiểm từ git archive. Luật, classifier, dense index và LLM giữ tắt. Không gọi API ngoài, cài dependency, tải image/model, sửa phần Anti hoặc push/merge. Migration 0019 đã kiểm trên DB riêng, giữ DB hiện hành nguyên trạng. `production_eligible=false`.

| Task | Đầu ra |
|---|---|
| B12.01 | PAUSE/RESUME bền vững, lease tối đa 30 phút, epoch/CAS/idempotency, quyền hiện hành, incident metadata, guard intake/CORE/worker và giao diện A17. |
| B12.02 | Nhật ký xóa/thu hồi principal/token con trong cùng giao dịch, restore kiểm registry hiện hành ngoài dump, quyền KN và release pins, DB đích giữ PAUSED. |
| B12.03 | Khóa 60 ca, diễn tập FE/API/worker/DB thật, feedback cách ly, phục hồi và gate raw evidence theo SHA. |

| Kiểm trên commit | Kết quả |
|---|---|
| Không DB | 4840 PASS, 5 optional SKIP |
| PostgreSQL | 411 PASS, 19 optional SKIP, PostgreSQL 17.12, pgvector 1.0.0, migration 0019 |
| Tập khóa |60/60 PASS, không đổi expected sau chạy |
| Frontend |45 Node test, typecheck và build đạt |
| Browser B12 |Chrome thật với API/DB riêng đạt, browser hồi quy có trong cổng PostgreSQL |
| Diễn tập |1200.12 giây, 121 probe, ba giai đoạn, kết thúc PAUSED |
| Restore |2/2 lượt chính đạt dưới 30 phút, thêm 2 lượt trong pha phục hồi |
| API không model |1.000 request, P95 59.862 ms, cận trên 95% 62.783 ms |
| Lỗi bất ngờ |0/1.000, cận trên một phía 95% 0.2991% với giả định Bernoulli độc lập |

[Chi tiết từng ca](B12_CASE_RESULTS.csv), [cổng](B12_GATE_RESULTS.json), [diễn tập](B12_REHEARSAL.json), [phục hồi](B12_RESTORE_RESULTS.json), [runbook](../docs/operations/AI_AGENT_RUNBOOK.md).

Review độc lập phát hiện 5 lỗi quan trọng về epoch intake, token con bị thu hồi, release pins khi restore, bằng chứng thực thi và phạm vi phiên diễn tập. Cả 5 đã được sửa, thêm đối chứng và đánh giá lại. Cổng bằng chứng cũng đã chặn lượt hồi quy PostgreSQL bị skip do runner chưa tạo DB. Runner đã sửa để chọn DB theo loại stage và kiểm skip ngay khi kết thúc. Hồi quy đầy đủ còn phát hiện các pool kết nối từ app ngắn hạn giữ connection nhàn rỗi tới khi cạn slot. Factory đã chuyển sang NullPool, đóng kết nối sau giao dịch, có ca 25 engine và đo lại latency. Các lượt phát triển cũ giữ riêng, không thay bằng chứng commit cuối. Không còn ca bắt buộc lệch trong tập 60 ca.

Đây là diễn tập automation với dữ liệu tổng hợp, không có người tham gia đánh giá UX. Chất lượng AI, drift, grounding, chi phí provider thật, MFI live và production còn cổng riêng. Dependency tái dùng đúng pin, hai cảnh báo sklearn đã có vẫn được ghi trong log. Năm optional skip không DB và 19 optional skip PostgreSQL là các danh tính được khóa trong policy, không thay cho kiểm bắt buộc.

Dữ liệu case dùng cascade/retention hiện có. Kho KN dùng chung được giữ. Vector riêng của case không có trong profile này nên kiểm xóa vector case là NOT_APPLICABLE. Audit cần thiết còn theo policy. Không chứng nhận xóa vật lý mọi byte trong backup bất biến hoặc phục hồi khi mất cả registry hiện hành. READY không tự RESUME.

| Change ledger | Symbol | Lý do |
|---|---|---|
| migrations/versions/0019_internal_pilot.* | pilot_state/pilot_events và guards | Điều phối DB và lưu thu hồi nguyên tử |
| src/eng01/application/pilot_operations.py | PilotOperationsService/summarize_window | Điều khiển và giữ đúng trạng thái chưa đo |
| application/assessment.py, core_session_service.py | execute_hashed | Mang epoch từ admission tới commit |
| infrastructure/ | pilot_operations_store, verification_pilot, batch_assessment_store, runtime_binding | Quyền và giao dịch DB |
| frontend/src/PilotControl.tsx | PilotControl | Hiển thị và xác nhận theo quyền |
| scripts/reconcile_pilot_restore.py | snapshot/reconcile_pilot_restore | Kiểm registry, quyền và phiên bản |
| scripts/check_b12.py, b12_evidence.py, b12_inventory.py | archive/gate/inventory | Ràng buộc raw logs/JUnit, SHA và danh tính test |

Bước tiếp theo là tổng hợp các cổng chất lượng AI còn mở và trình phương án tích hợp candidate theo cấu hình thử riêng. B12 không tự bật thành phần nào.
