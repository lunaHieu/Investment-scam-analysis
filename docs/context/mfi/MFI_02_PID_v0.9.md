# MFI_02_PID_v0.9

> Bản chuyển Markdown ngày 13/12/2026 từ `MFI_02_PID_v0.9.docx`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `660d1738e6a5e3b935fc60ed7e38566e36c7f1028b03c8f3cbcbd8f4ac252c92`.

MFI_02_PID (v0.9) — TỔ CHỨC THỰC HIỆN, LỘ TRÌNH KLTN TRƯỚC → NCKH SAU

Phân công 3 Lead Engine (ENG01, ENG02, ENG03) · Timeline nối tiếp KLTN (02/2027) → Tích hợp NCKH MFI-01 (03/2027+)


| Thành viên | Vai trò KLTN (Timeline trước) | Vai trò NCKH MFI-01 (Timeline sau) |
| --- | --- | --- |
| Phụ trách ENG01 | Lead ENG-01 (Investment Scam, v3.0): hoàn thành &amp; bảo vệ KLTN trước. | Điều phối chung, chuẩn hóa luồng KN-First/kb_candidates, OCR P1 &amp; giao thức H1. |
| Phụ trách ENG02 | Lead ENG-02 (Phishing URL/HTML, v3.5): hoàn thành &amp; bảo vệ KLTN trước. | Chủ trì hợp đồng OpenAPI EngineResponse, Orchestrator ORC-01 &amp; tích hợp PostgreSQL. |
| Phụ trách ENG03 | Lead ENG-03 (Deepfake AV &lt;=30MiB/30s, v3.5): hoàn thành &amp; bảo vệ KLTN trước. | Chủ trì Workbench chung, chuẩn hóa XAI 2 tầng ORC-02 &amp; liên kết bằng chứng. |

Lộ trình 2 Pha: KLTN Độc lập → Tích hợp NCKH


| Pha / Gate | Mục tiêu | Điều kiện nghiệm thu |
| --- | --- | --- |
| Pha 1 (KLTN G0–G3) | Mỗi thành viên hoàn thiện độc lập ENG-01/02/03 (chạy include_explanation=true) và bảo vệ KLTN. | Artifact model thật, chống leakage, báo cáo thực nghiệm trung thực theo đề cương. |
| Pha 2 (NCKH G4–G5) | Đóng băng 3 Engine, nối vào ORC-01/ORC-02 với include_explanation=false, bật Agent V2 tập trung, KN-First &amp; OCR P1. | Pass AT01–AT30 trên backend thật + PostgreSQL, hoàn tất đánh giá H1 (AB/BA + ELA). |
