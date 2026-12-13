# Case Input Contracts Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Thêm contract đầu vào case có giới hạn và nguồn tham chiếu rõ, giữ nguyên luồng API đơn.

**Architecture:** DTO thuần trong contracts, dùng Source hiện có qua wrapper; không I/O/domain scoring. Export qua public facade và standalone JSON Schema, chưa nối HTTP.

**Tech Stack:** Python 3.12/Pydantic hiện có; datetime/Decimal thư viện chuẩn; pytest và architecture guard sẵn có, không thêm dependency.

**Spec:** [spec.md](spec.md), [ADD-04](../../docs/baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md).

## Global Constraints

Giữ API text 10.000/URL 2.048 code point; tổng raw TEXT case 10.000. Giữ P1/P2/TTL/LLM semantics, namespace/module hiện có. Chi tiết cardinality, enum, time và money theo spec; client không gán reference verification hoặc score. Không commit/push/cài dependency/train trong task này.

## Review Focus

1. Trùng source/node và dangling references phải bị chặn trước normalize/inference.
2. Mixed simulated input không được biến thành official/user-only verified event.
3. Time thiếu/ngày/instant phải giữ đúng precision, không parse epoch hoặc datetime naive thành chính xác.
4. Nhiều text sources không được lách budget; reuse một source không bị tính nhiều lần.
5. Contract case chỉ là data boundary; không làm đổi analyze wire hoặc tự sinh score/model readiness.

## Task 1 — Chốt contract và mở backlog B0–B4

**Files:** spec/plan/tasks trong `specs/002-case-input-contracts/`; `docs/planning/BACKLOG.csv` và bản xem; `reports/CASE_INPUT_CONTRACTS.md`.
**Interfaces:** Consumes Source và ADD-04; produces schema/interface spec cho Task 2, roadmap CAS-01–CAS-08. Relation boundary là output feature sau, không client input.

- [ ] Đối chiếu Source/normalizer/domain/DB với ADD-04 và ghi reuse/change-impact; không tự refactor phần còn phù hợp.
- [ ] Thêm 8 task CAS vào CSV với dependency/DoD B0–B4; giữ mọi trạng thái cũ. Chỉ đánh DONE phần thiết kế/DTO sau kiểm chứng tương ứng.

## Task 2 — DTO case và validation

**Files:** Create `src/eng01/contracts/case.py`, `tests/test_case_contracts.py`; modify contracts facade và exporter; create `contracts/CaseInput.schema.json` qua exporter.
**Interfaces:** Consumes Source/Contract; produces CaseTime/CaseSource/CaseMessage/CaseEvent/CaseWebSnapshot/CaseInput theo spec. Consumer sau dùng `CaseInput.sources[*].source` để normalize từng nguồn; input graph chưa là runtime service.

- [ ] Viết test behavior theo spec và Review Focus; chạy `.venv/Scripts/python.exe -m pytest -q tests/test_case_contracts.py`, Expected RED thiếu DTO.
- [ ] Implement DTO và validator trong `contracts/case.py`, chỉ export facade cần thiết. Expected target tests GREEN.
- [ ] Viết test schema export khi CaseInput chưa nằm exporter, quan sát RED; mở rộng exporter để schema standalone khớp nguồn, wire cũ vẫn giữ nguyên.
- [ ] Chạy non-integration suite và architecture guard; Expected exit0. Schema source/generated và local links/CSV phải khớp; rà diff bao gồm file mới.

## Constitution Check

I PASS — bổ sung input boundary và kế hoạch, không rewrite runtime. II PASS — contracts thuần, reuse Source, không nới architecture guard. III PASS — dependency hiện có. IV PASS ở design gate — TDD/guard/schema/docs kiểm chứng trước DONE; kết quả thật ghi report sau run.

## Handoff

Người dùng đã yêu cầu bắt đầu triển khai dần theo ADD-04. Thực hiện trong worktree hiện có, không xin lại quyền cho phần đã giao; bàn giao first increment input contracts, các service/rules/DB/UI case giữ pending. Baseline trước sửa: 149 passed, 20 deselected. Python dùng venv checkout gốc với PYTHONPATH trỏ worktree/src.

## Kết quả thực thi

Xem [report](../../reports/CASE_INPUT_CONTRACTS.md): 80 target tests và 229 non-integration tests đạt, 20 integration deselected; architecture/schema/CSV/docs đạt. Review Important về timezone offset đã sửa qua regression RED→GREEN; hai Minor về grammar/Decimal được làm rõ trong spec, không mở rộng hành vi code. CAS-01/02 đóng phần design/input; các task runtime còn pending. Constitution I–IV PASS ở phạm vi feature, không nghiệm thu toàn ADD-04.
