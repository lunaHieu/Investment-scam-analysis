# ENG01_02_PID_v3.0

> Bản chuyển Markdown ngày 13/12/2026 từ `ENG01_02_PID_v3.0.docx`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `4b438476d9e84c8f0c2304666b3471a69d2058a41882202c34975ec69f31373e`.

ENG01_02_PID (v3.0) — KẾ HOẠCH TRIỂN KHAI & THỰC NGHIỆM ENG-01

Lộ trình phân tầng rủi ro (eng01-v1.5-core → eng01-v3.0-hybrid) · Đồng bộ ENG01 trước & MFI MFI-01 sau


| Hạng mục | Thông tin chuẩn hóa |
| --- | --- |
| Mã tài liệu | ENG01_02_PID (v3.0) |
| Khung thời gian ENG01 | 10/12/2026 – 10/02/2027 (9 tuần triển khai tập trung; khớp lộ trình trình bày ENG01 02–03/2027) |
| Mốc kiểm tra bắt buộc | 08–09/01/2027: Báo cáo tiến độ Thực tập ENG01 với  Người rà soát — Khóa bản eng01-v1.5-core |
| Dữ liệu &amp; CSDL | 16,202 bản ghi (cần kèm manifest, quy trình gán nhãn &amp; log chạy trước bảo vệ) (GroupKFold chống rò rỉ) + Kho tri thức UBCKNN/NHNN/SEC/FTC trên PostgreSQL 15+ |
| Mốc chuyển giao MFI | Sau nghiệm thu ENG01 (02/2027), đóng băng codebase eng01-v3.0-hybrid và kết nối vào MFI-01 (03/2027) |

## 1. Lộ trình 4 Sprint (Phân tầng an toàn tiến độ)


| Giai đoạn | Thời gian | Nội dung kỹ thuật trọng tâm | Đầu ra (Deliverables) |
| --- | --- | --- | --- |
| Sprint 1: Dữ liệu &amp; PostgreSQL | 10/12 – 20/12/2026 | Làm sạch 16,202 bản ghi (cần kèm manifest, quy trình gán nhãn &amp; log chạy trước bảo vệ), phân cụm GroupKFold theo chiến dịch/SĐT/tên miền; khởi tạo PostgreSQL 11 bảng + nạp kho tri thức gốc. | Leakage-free splits + DDL PostgreSQL + báo cáo phân phối dữ liệu. |
| Sprint 2: Lõi v1.5-core &amp; API | 21/12 – 31/12/2026 | Xây dựng FIN_R01–R05, URL_R01–R04, TF-IDF+LogReg + Calibration, 2-Gate ABSTAINED, FastAPI OpenAPI 3.1.0 (/api/v1/scam/*). | Bản eng01-v1.5-core ổn định &lt; 150ms, số liệu Baseline (Macro-F1, PR-AUC, Brier). |
| Mốc kiểm tra Tiến độ ENG01 | 01/01 – 09/01/2027 | Unit/Integration tests cho 2 cổng ABSTAINED, schema EngineResponse và demo trước người rà soát (08–09/01/2027). | Bản phát hành eng01-v1.5-core + Báo cáo tiến độ Thực tập ENG01. |
| Sprint 3: Hybrid, Agent V2 &amp; KN-First | 10/01 – 22/01/2027 | Tích hợp PhoBERT/BGE-M3 vào Meta-Fusion; triển khai Agent V2 (CTX_R01–R07, P2 Shadow); triển khai luồng KN-First + Fast LLM 1-Shot + kb_candidates review. | Hệ thống End-to-End eng01-v3.0-hybrid chạy 2 chế độ ENG01/MFI. |
| Sprint 4: Thực nghiệm &amp; Báo cáo | 23/01 – 10/02/2027 | Chạy Ablation M1–M4, Brier/ECE, Risk–Coverage, kiểm toán 100 mẫu XAI &amp; tỷ lệ KN Cache Hit; hoàn thiện quyển ENG01 theo QĐ 5398. | Mã nguồn đóng băng eng01-v3.0-hybrid + số liệu Chương 5 + ENG01. |

## 2. Ma trận Thực nghiệm Khoa học (Chương 5 ENG01)


| Nhóm thực nghiệm | Biến số đối chứng | Chỉ số đo lường | Mục tiêu chứng minh |
| --- | --- | --- | --- |
| TN-1: Chống rò rỉ dữ liệu | Random Split vs. GroupKFold Split | Chênh lệch Macro-F1, PR-AUC | Chứng minh mô hình không học vẹt chiến dịch/tên miền lặp. |
| TN-2: Ablation Study | M1 (TF-IDF+LogReg) vs. M2 (Deep Encoder) vs. M3 (Rules) vs. M4 (Hybrid) | Precision, Recall, Macro-F1, PR-AUC, Latency | Đánh giá đóng góp thực tế của từng nhánh (báo cáo trung thực kể cả ca không tăng). |
| TN-3: Calibration &amp; ABSTAINED | Trước vs. Sau Platt/Isotonic; vùng [0.42, 0.58] | Brier Score, ECE, Risk–Coverage | Chứng minh xác suất tin cậy và giảm báo nhầm trên ca mơ hồ. |
| TN-4: XAI 2 tầng &amp; KN-First | 100 mẫu (KN Hit vs. LLM 1-Shot; include_explanation true vs. false) | Citation Grounding %, Legal Violation %, KN Hit Rate, P95 Latency | Chứng minh 100% bám nguồn whitelist, tối ưu LLM 0–1 lần và đạt P95 &lt; 300ms khi MFI gọi. |
