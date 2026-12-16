# MFI_01_PRD_v0.9

> Bản chuyển Markdown ngày 13/12/2026 từ `MFI_01_PRD_v0.9.docx`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `c3be60d9c6b4a83dc63412fe29dc3abd0c31cd3568ecf622382069c7a7c843e1`.

MFI_01_PRD (v0.9) — NỀN TẢNG RÀ SOÁT & GIẢI THÍCH RỦI RO LỪA ĐẢO ĐA PHƯƠNG THỨC

Đồng bộ 3 Engine (ENG-01 v3.0 · ENG-02 v3.5 · ENG-03 v3.5) · PostgreSQL 15+ · Agent V2 (0-LLM Decision) · KN-First


| Thuộc tính | Thông tin chuẩn hóa (v0.9) |
| --- | --- |
| Mã dự án / Phiên bản | MFI-01 / v0.9 (Nâng cấp từ v0.8 để khớp 100% với ENG-01 v3.0, ENG-02 v3.5, ENG-03 v3.5) |
| Ba Engine nền tảng | ENG-01 (Đầu tư — ENG01) · ENG-02 (Phishing URL/HTML — ENG02) · ENG-03 (Deepfake AV — ENG03) |
| Nguyên tắc bất biến | Zero-LLM trong chấm điểm P1, tính P2 Shadow, tài chính và ra quyết định; không cộng điểm khác thang đo. |
| Tối ưu LLM &amp; Tri thức | KN-First + LLM 1-Shot + Knowledge Promotion: 0–1 lần LLM/phiên toàn hệ thống; cập nhật case mới vào PostgreSQL. |
| Lưu trữ thống nhất | PostgreSQL 15+ (JSONB, tsvector/pgvector) cho metadata, P1/P2, KN, Audit; media thô có TTL tự dọn. |

## 1. Tầm nhìn T-shaped & Ba lớp phạm vi

Giữ nguyên cấu trúc T-shaped từ v0.8: (1) Tầm nhìn sản phẩm; (2) Phạm vi phiên bản MFI (tích hợp 3 Engine, OCR P1, Agent V2 tập trung, KN-First); (3) Phạm vi 3 ENG01 độc lập (bảo toàn 100% kế hoạch dự án và timeline ENG01 trước MFI).

## 2. Điểm nâng cấp cốt lõi từ v0.8 → v0.9


| Hạng mục | Bản v0.8 cũ | Bản v0.9 (Chuẩn hóa đồng bộ) |
| --- | --- | --- |
| Hợp đồng 3 Engine | Endpoint riêng /scam, /phishing, /deepfake chưa khớp tên/schema của bộ ENG. | Thống nhất /api/v1/scam/analyze, /api/v1/phishing/analyze, /api/v1/deepfake/analyze trả cùng EngineResponse. |
| Agent V2 &amp; P2 Shadow | Chỉ mới có CF11 (P2, chưa có trong Architecture). | Đưa Agent V2 (CTX_R01–R07, 0-LLM State Machine) thành cơ chế chuẩn ở cả 3 ENG và gom khử trùng ở ORC-01. |
| Tối ưu LLM &amp; Cập nhật KN | CF12 mặc định tắt; chưa có luồng cập nhật tri thức. | KN-First (HIT = 0 LLM) → MISS gọi LLM 1 lần ở ORC-02 (tắt LLM ở ENG bằng include_explanation=false) → lưu kb_candidates duyệt lên KN. |
| Lưu trữ &amp; Giới hạn | Ephemeral RAM TTL 10 phút; video &lt;= 20 MiB. | PostgreSQL 15+ thống nhất cho metadata/P1/P2/KN; video &lt;= 30 MiB / &lt;= 30s; LIVE_FETCH ENG-02 ở P2. |
