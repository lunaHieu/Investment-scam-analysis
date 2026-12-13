# ENG01_Prototype_Workbench_v3.0

> Bản chuyển Markdown ngày 13/12/2026 từ `ENG01_Prototype_Workbench_v3.0.html`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `4e936bc603148bee80ca53e859c1d47abf27115d06f93d89a0e2273a2f21118e`.

[Phụ lục đầy đủ dữ liệu/mã nhúng và sơ đồ](<ENG01_Prototype_Workbench_v3.0_embedded.md>)



ENG-01 · Investigation Workbench Prototype (v3.0)



Hệ thống AI Cảnh báo Sớm & Giải thích Rủi ro Lừa đảo Đầu tư Trực tuyến (KLTN HUNRE · Đồng bộ OpenAPI 3.1.0)



1. Single Investigation Workbench
2. Batch Audit (CSV)
3. Model & Calibration Inspector




### Đầu vào Thẩm định Rủi ro OpenAPI v3.1


Kịch bản kiểm thử nhanh (Sample Presets):

Sàn BO cam kết lãi 18%/tuần
Giả danh quỹ VinaCapital
Tin nhắn mơ hồ (Test ABSTAINED)
Thông báo quỹ hợp pháp (SAFE)



Nội dung tin nhắn / Bài đăng mời chào đầu tư:
Tham gia nhóm VIP cam kết lợi nhuận 18%/tuần, bao lỗ 100%, chuyên gia kéo vốn 1-1, đăng ký ngay tại https://vinacapital-vip-invest.xyz

Đường dẫn sàn / Nhóm giao dịch (URL):



**Cờ `include_explanation` (Chế độ vận hành)**
Đang bật (true): Chế độ KLTN độc lập — Chạy đủ Khối 1 + Local RAG + XAI Tầng 2 (Fast LLM).



Phân tích & Giải thích Rủi ro




### JSON Phản hồi Chuẩn OpenAPI 3.1.0 caller: kltn_workbench



```text

```




### Nhịp 1: Chấm điểm Hybrid & XAI Tầng 1 (Bằng chứng)
HIGH_RISK



Xác suất hiệu chỉnh



94.0%



Độ trễ Nhịp 1 (Lõi + RAG)



142 ms



Độ trễ Nhịp 2 (XAI Tầng 2)



980 ms






Truy vết & Tô sáng Bằng chứng Trực tiếp (XAI Tầng 1 — Span Attribution):




### Nhịp 2: XAI Tầng 2 — Phiếu Thẩm định Rủi ro AI
LLM_GROUNDED





Lưu ý: Kết quả phân tích nhằm hỗ trợ sàng lọc rủi ro tham khảo, không cấu thành kết luận pháp lý hoặc tư vấn đầu tư.




### Quét Rà soát Hàng loạt (Batch CSV Audit — `include_explanation=false`) Thông lượng cao < 300ms/mẫu



Lọc theo trạng thái quyết định:

Tất cả trạng thái (4 mẫu đại diện)
Chỉ HIGH_RISK
Chỉ WARNING
Chỉ ABSTAINED
Chỉ SAFE



Tổng mẫu đã quét

838 mẫu



Phát hiện HIGH_RISK / WARNING

412 mẫu (49.2%)



Từ chối bất định (ABSTAINED)

74 mẫu (8.8%)



| Mã mẫu | Nội dung / Đường dẫn trích lược | Tín hiệu chính kích hoạt | Xác suất hiệu chỉnh | Trạng thái |
| --- | --- | --- | --- | --- |
| BATCH-001 | Kéo vốn sàn nhị phân cam kết lãi 15%/ngày, hoàn vốn 100% — bo-trade-vip.top | FIN_R01 (Lãi suất phi thực tế), URL_R02 (TLD rủi ro) | 0.96 | HIGH_RISK |
| BATCH-002 | Tuyển cộng tác viên làm nhiệm vụ xem video nhận hoa hồng nạp tiền trước | FIN_R04 (Nạp tiền nhận hoa hồng), SEM_02 | 0.74 | WARNING |
| BATCH-003 | Ai rảnh buổi tối inbox mình chỉ cách kiếm thêm thu nhập nhé | Cổng 1 ABSTAINED: Thiếu URL và cam kết tài chính | 0.50 | ABSTAINED |
| BATCH-004 | Báo cáo NAV tuần của Quỹ mở VCBF-BCF công bố định kỳ trên vcbf.com | Tên miền chính thức khớp danh sách UBCKNN | 0.04 | SAFE |




### Đối chứng Thực nghiệm Mô hình & Hiệu chỉnh Xác suất (GroupKFold Leakage-Free)
BENCHMARK TARGET / MOCKUP DATA



**Ghi chú minh bạch dữ liệu:** Cấu hình **M1 (Statistical Baseline)** hiển thị số liệu thực nghiệm đã kiểm toán trên 838 mẫu nội bộ (`Macro-F1 = 0.706`). Các cấu hình **M2, M3, M4** và đường cong Selective Prediction bên dưới là **chỉ tiêu thiết kế mục tiêu (Benchmark Targets)**, sẽ được cập nhật tự động từ bảng `audit_logs` sau khi hoàn tất huấn luyện Sprint 2–4.



| Cấu hình Mô hình | Đặc trưng sử dụng | Macro-F1 | PR-AUC | Brier Score (↓ tốt hơn) | Trạng thái dữ liệu |
| --- | --- | --- | --- | --- | --- |
| M1: Statistical Baseline (eng01-v1.5) | TF-IDF (1-2 n-gram) + Logistic Regression | 0.706 | 0.764 | 0.184 | ĐÃ ĐO KIỂM TOÁN (838 MẪU) |
| M2: Deep Semantic Encoder | PhoBERT / BGE-M3 Fine-tuned Representation | 0.782 | 0.841 | 0.142 | MỤC TIÊU SPRINT 3 |
| M3: Deterministic Domain Rules | URL Infrastructure + Financial Claim Extractors | 0.658 | 0.719 | 0.210 | MỤC TIÊU SPRINT 2 |
| M4: Hybrid Fusion + Calibrator (v2.0) | Hợp nhất M1 + M2 + M3 + Isotonic Calibration | 0.834 | 0.892 | 0.098 | MỤC TIÊU SPRINT 3–4 |



Cơ chế 2-Gate Selective Prediction (ABSTAINED): Khi từ chối ~8.8% mẫu thiếu ngữ cảnh hoặc rơi vào vùng bất định [0.42, 0.58], độ chính xác mục tiêu trên tập mẫu được đưa ra kết luận đạt 89.7%.
