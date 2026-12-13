# MFI_03_Core_Features_v0.9

> Bản chuyển Markdown ngày 13/12/2026 từ `MFI_03_Core_Features_v0.9.docx`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `ea0240626a15d74b7bf32795d65eaec6d9413a407afb20272009ded3d8905758`.

MFI_03_CORE_FEATURES (v0.9) — ĐẶC TẢ CHỨC NĂNG, AGENT TẬP TRUNG & KN-FIRST

Bảo toàn CF01–CF13, AT01–AT30, CASE-01–CASE-18 · Nâng cấp ORC-01/ORC-02, PostgreSQL & Knowledge Promotion

## 1. Kiến trúc Nối Agent KLTN lên NCKH (0–1 LLM Call/Phiên)

Bước 1 (P1 Parallel): ORC-01 gọi song song /api/v1/scam/analyze, /api/v1/phishing/analyze, /api/v1/deepfake/analyze với include_explanation=false (tắt hoàn toàn LLM ở 3 ENG). Các ENG trả EngineResponse gồm P1 bất biến, XAI Tầng 1 và candidate_questions[].

Bước 2 (Unified Agent V2 — 0 LLM): Nếu có kênh ở vùng bất định/ABSTAINED, ORC-01 gom candidate_questions[], khử trùng lặp qua question_bank trên PostgreSQL, chọn tối đa 2–3 câu hỏi chung và đẩy câu trả lời về tính P2 Shadow cho từng kênh (không ghi đè P1).

Bước 3 (ORC-02 KN-First & LLM 1-Shot): Tra cứu knowledge_base trên PostgreSQL trước (HIT = 0 LLM). Chỉ khi MISS (case mới) mới gọi LLM tối đa 1 lần duy nhất ở ORC-02 để tổng hợp giải thích liên kênh (Whitelist + Deterministic Fallback), đồng thời ghi ứng viên đã khử PII vào kb_candidates (PENDING_REVIEW) để duyệt publish lên knowledge_base & question_bank (AT29).

## 2. Chuẩn hóa PostgreSQL & Quy tắc An toàn (Cập nhật AT24, AT26, AT27, AT29)


| Mã AT/CF | Nội dung cập nhật đồng bộ v0.9 |
| --- | --- |
| AT24 (Lưu trữ) | PostgreSQL 15+ lưu metadata, P1/P2 Shadow, KN và audit_logs; tệp media thô (video/ảnh/HTML) có TTL tự dọn và Cache-Control: no-store. |
| AT26 (CF11 / Agent V2) | Agent V2 dùng State Machine (0 LLM) + question_bank; khử trùng câu hỏi liên kênh; P2 Shadow không ghi đè P1 gốc. |
| AT27 (CF12 / KN-First) | Ưu tiên hit knowledge_base (0 LLM). Khi MISS, tối đa 1 lần gọi LLM/analysis_id (Whitelist + Fallback), không retry ngầm, cấm LLM chấm điểm/ra quyết định. |
| AT29 (CF13 / KN Update) | Ứng viên tri thức mới từ LLM hoặc feedback nằm ở kb_candidates (QUARANTINED/PENDING_REVIEW); chỉ vào knowledge_base/question_bank sau duyệt (human-approved release). |
| ENG-02 / ENG-03 Limits | ENG-02 LIVE_FETCH ở P2; ENG-03 giới hạn &lt;= 30 MiB và &lt;= 30 giây. |
