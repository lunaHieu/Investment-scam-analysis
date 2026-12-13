# Feature 002 — Case input foundation và ảnh hưởng đến phần đã làm

Ngày bắt đầu: 13/12/2026. Branch `eng01-input-normalization`; base ca2f268. Theo [ADD-04](../docs/baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md). [Spec](../specs/002-case-input-contracts/spec.md), [plan](../specs/002-case-input-contracts/plan.md), [tasks](../specs/002-case-input-contracts/tasks.md).

## Kết luận reuse/change-impact

| Phần đã có | Quyết định | Lý do và phần cần bổ sung sau |
| --- | --- | --- |
| Source/NFC/whitespace/offset mapping | Giữ nguyên, tái sử dụng từng Source | Source có ID riêng, normalizer không gộp mất provenance; case wrapper chỉ kiểm tra graph/giới hạn |
| AnalyzeRequest/EngineResponse/OpenAPI | Giữ nguyên wire/API | CaseInput là schema standalone; endpoint case sẽ là feature riêng, endpoint analyze cũ không nhận fields case |
| Policy hai cổng/P1 | Giữ nguyên | Case/rules/relation chưa tự là điểm calibrated; model profile và orchestration còn phải thực hiện |
| PostgreSQL/TTL/roles/revision repository | Giữ nguyên hiện trạng | Chưa có case persistence; thiết kế migration/lineage theo CAS-05 khi thực hiện, không sửa migration cũ |
| Module boundaries/guard | Giữ nguyên | DTO nằm contracts, không I/O/DB/scoring/training, không nới allowlist |
| Rule catalog | Giữ definition-only/disabled | Cần rule card và detector thật trước enable; case DTO không chứng minh độ chính xác luật |
| Backlog/kế hoạch | Bổ sung CAS-01–08 | Tách các đầu ra B0/B2/B3/B4; B1 dùng các task core có sẵn, không nhân bản công việc |

Không thấy yêu cầu ADD-04 nào buộc viết lại normalizer hoặc policy ngay trong increment này. Kết luận áp dụng ở boundary hiện có; không khẳng định DB/API đã tương thích case end-to-end chỉ từ cấu trúc DTO.

## Thay đổi có thể sử dụng

`CaseInput` bao sources, messages, events, web_snapshots. Graph từ chối ID trùng/nguồn lạ/sai loại; tổng raw TEXT ≤10.000 code point, giới hạn số nguồn/node/URL rõ. Time giữ UNKNOWN/DATE/INSTANT, không nhận epoch hoặc datetime naive thành instant. Money Decimal cùng unit code, không quy đổi hoặc diễn giải xác suất. Evidence mô phỏng buộc event liên quan giữ SIMULATED; input không được tự thêm reference verification/score.

Các mốc 64 sources, 50 messages, 50 events, 10 snapshots, 16 URL sources là giới hạn MVP của feature input, không phải số lượng khuyến nghị cho dataset hoặc kết quả benchmark. Source vẫn dùng giới hạn hiện có, normalizer vẫn chạy theo từng nguồn. Revision do input khai báo chưa là concurrency/authorization enforcement; persistence/service sau này phải kiểm tra riêng.

## Bằng chứng TDD và verify

| Kiểm tra | Kết quả quan sát |
| --- | --- |
| Baseline non-integration trước sửa | 149 passed, 20 deselected |
| RED ban đầu tests/test_case_contracts.py | ImportError thiếu CaseEvent và DTO case |
| GREEN vòng đầu | 71 passed; architecture guard PASS |
| RED timestamp string và CaseInput export | 3 failed đúng nguyên nhân: epoch string bị parse như instant, datetime string midnight bị rút về date, exporter chưa có CaseInput |
| GREEN sau fix/export | 74 passed; architecture guard PASS |
| Review độc lập | Không Critical; 1 Important về serializer offset giây; 2 Minor về mô tả money/unit code |
| Regression offset giây | 4 RED; fix guard offset theo phút; phát hiện thêm 2 fractional-zero offset bị parser làm mất và thêm RED tương ứng |
| GREEN target cuối | 80 passed, bao gồm string và datetime-object offsets |
| Non-integration cuối | 229 passed, 20 deselected |
| Architecture guard cuối | PASS |
| Schema/source và wire compatibility | CaseInput JSON khớp nguồn; 5 schema/OpenAPI wire cũ khớp HEAD |
| CSV/docs | 55 tasks gồm CAS-01–08, dependency/links/DoD và bản xem đồng bộ; 58 ca ADD-03 giữ nguyên |

Các con số ở trên là kiểm thử DTO, không đo detector/model hoặc thay 16 ca CAS-AT/58 ca ADD-03 thành PASS. 20 integration tests bị deselect, không báo PASS. Không chạy DB/FE build vì không đổi DB/FE.

## Quyết định và kết quả review

- Chặn offset timezone có phần giây/lẻ trước khi parser/serializer làm mất thời điểm; timezone thường Z/+HH:MM giữ nguyên. Code không tự biến UNKNOWN/DATE thành instant. Important finding đã có RED→GREEN cho cả string và datetime-object inputs.
- Hai Minor là mô tả chưa đủ rõ, không cần đổi hành vi money/unit: giữ Decimal(24,8) với tối đa 16 chữ số nguyên và 8 thập phân; unit bắt đầu bằng chữ, 3–10 ký tự chữ hoa/số. Spec được làm rõ; mã token bắt đầu bằng số hoặc số tiền vượt phạm vi này chưa hỗ trợ, không tự chuyển đổi/ép giá trị.
- Reviewer để ngoài phạm vi: feature normalizer trước đó, sự thật của lời khai, relation/extraction outputs, runtime/API/DB/TTL enforcement, model/calibration readiness, MFI projection và toàn bộ ADD-04 acceptance. Các phần này tiếp tục pending; validate DTO không xác minh lời khai hoặc đóng các ca end-to-end.

Constitution sau triển khai: I PASS (increment input + tracking, không rewrite nền); II PASS (guard và facade đúng); III PASS (không dependency mới); IV PASS (TDD, full non-integration, guard/schema/docs; không lấy skip làm PASS). CAS-01/02 chỉ đóng design/input boundary; CAS-03–08 còn NOT_STARTED.

## Giới hạn và tiếp theo

Chưa có relation extractor/normalizer case, case API/DB/FE timeline, sửa đổi TTL, Agent mới hoặc model. Các capability đó có task CAS-03–08 và các task core/Agent đã có; không gọi B0–B4 hoàn tất. Bên ML đang tìm nguồn theo thông tin chủ đề tài, chưa nhận artifact và không train trong feature này.

## Change Ledger

`src/eng01/contracts/case.py` → CaseTime/CaseSource/CaseMessage/CaseEvent/CaseWebSnapshot/CaseInput → input boundary mới; contracts facade + exporter + `contracts/CaseInput.schema.json` → public DTO/schema riêng → không đổi HTTP wire; `tests/test_case_contracts.py` → behavioral/regression tests → graph/provenance/time/limits/compatibility; `specs/002-case-input-contracts/` → spec/plan/tasks → chốt trước code; `docs/planning/BACKLOG.csv` và bản xem + mục lục/NEXT_STEPS/kế hoạch → CAS-01–08 → trình tự làm việc; báo cáo này → reuse/verification → bàn giao increment.
