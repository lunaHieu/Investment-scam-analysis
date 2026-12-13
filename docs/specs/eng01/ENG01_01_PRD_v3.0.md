# ENG01_01_PRD_v3.0

> Bản chuyển Markdown ngày 13/12/2026 từ `ENG01_01_PRD_v3.0.docx`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `4aa306bdd08e3261e0aa62d52355c5f3a87df309796d4b9e97f650571fdb42c3`.

ENG01_01_PRD (v3.0) — INVESTMENT SCAM INTELLIGENCE ENGINE

Tài liệu Đặc tả Yêu cầu Sản phẩm · Chuẩn hóa KLTN & Plug-and-Play NCKH MFI-01 (PostgreSQL · Agent V2 · KN-First)


| Thuộc tính | Giá trị chuẩn hóa (v3.0) |
| --- | --- |
| Mã Engine / Tài liệu | ENG-01 / ENG01_01_PRD (Phiên bản 3.0 — Đồng bộ ENG-02, ENG-03 &amp; MFI-01) |
| Đề tài KLTN | Nghiên cứu và xây dựng hệ thống trí tuệ nhân tạo hỗ trợ cảnh báo sớm và giải thích rủi ro lừa đảo đầu tư trực tuyến |
| Sinh viên thực hiện | Phụ trách ENG01 — Mã SV: [MSSV đã ẩn] — Lớp [Lớp đã ẩn] — Khoa CNTT (HUNRE) |
| Giảng viên hướng dẫn | ThS. Giảng viên hướng dẫn (Quy chuẩn trình bày theo Quyết định 5398) |
| Lưu trữ &amp; Giao thức | PostgreSQL 15+ (JSONB, tsvector/pgvector) · OpenAPI 3.1.0 REST Contract |
| Tương thích hệ sinh thái | Độc lập cho KLTN (include_explanation=true) &amp; Plug-and-Play vào MFI-01 (include_explanation=false) |

## 1. Bối cảnh Bài toán & Định vị Sản phẩm

Lừa đảo đầu tư trực tuyến thường giả danh công ty quản lý quỹ/sàn chứng khoán uy tín, mời vào nhóm kín cam kết lợi nhuận cố định bất thường, 'bao lỗ 100%', yêu cầu chuyển tiền vào tài khoản cá nhân hoặc nộp phí mở khóa trước khi rút vốn. ENG-01 được thiết kế theo nguyên tắc tách bạch phán quyết định lượng (P1 bất biến) khỏi LLM: toàn bộ điểm số do lõi Hybrid Scoring + Calibration quyết định; tầng Agent V2 (CTX_R01–R07) tính P2 Shadow không ghi đè P1; tầng Kho tri thức (KN-First) + Fast LLM tối ưu chỉ gọi 0–1 lần LLM/phiên.

## 2. Đối tượng Sử dụng & Hai Chế độ Vận hành


| Tác nhân | Bối cảnh sử dụng | Giá trị nhận được |
| --- | --- | --- |
| Nhà đầu tư cá nhân (KLTN) | Kiểm tra tin nhắn, bài quảng cáo hoặc URL sàn/quỹ trước khi chuyển tiền. | Nhận điểm P1 hiệu chỉnh (&lt; 300ms), bằng chứng tô sáng, câu hỏi xác minh Agent V2 và phiếu thẩm định 4 mục dễ hiểu. |
| Hội đồng Đánh giá KLTN | Kiểm thử độ chính xác, calibration (Brier Score), ABSTAINED 2 cổng và XAI 2 tầng. | Theo dõi đối chứng thực nghiệm M1–M4, biểu đồ 4 trục tín hiệu, luồng cập nhật tri thức KN và Audit Log PostgreSQL. |
| Orchestrator NCKH (MFI-01) | Gọi POST /api/v1/scam/analyze với include_explanation=false. | Nhận EngineResponse chuẩn hóa (&lt; 300ms) gồm P1, XAI Tầng 1 và candidate_questions để MFI-01 tổng hợp liên kênh. |

## 3. Yêu cầu Chức năng Chi tiết (FR-01 – FR-07)


| Mã YC | Tên chức năng | Đặc tả chi tiết &amp; Tiêu chí nghiệm thu |
| --- | --- | --- |
| FR-01 | Tiếp nhận đa dạng đầu vào | Nhận văn bản mời chào, URL độc lập hoặc văn bản + URL; hỗ trợ Batch CSV và đầu vào đã qua rà soát từ Adapter OCR (P1 của MFI-01). Tự động tách/chuẩn hóa URL. |
| FR-02 | Chấm điểm Hybrid &amp; Hiệu chỉnh P1 | Hợp nhất Statistical Baseline (TF-IDF + LogReg), Deep Semantic Encoder (PhoBERT/BGE-M3) và Deterministic Rules (FIN_R01–R05, URL_R01–R04); xuất P1 bất biến (calibrated_probability 0.00–1.00) và nhãn SAFE / WARNING / HIGH_RISK / ABSTAINED. |
| FR-03 | XAI Tầng 1: Bằng chứng &amp; KN | Trả về evidence_spans (start_idx, end_idx, rule_id, severity) và Top-3 tiền lệ từ bảng knowledge_base (UBCKNN, NHNN, SEC/FTC) trên PostgreSQL. |
| FR-04 | Cổng bất định 2 tầng (ABSTAINED) | Kích hoạt ABSTAINED + abstention_guidance tại 2 cổng: (1) Input Sufficiency (&lt; 15 từ / &lt; 75 ký tự VÀ không URL VÀ không kích hoạt FIN_R*); (2) Score Uncertainty (P1 trong [0.42, 0.58] VÀ không có luật HIGH). |
| FR-05 | Agent V2 (CTX_R01–R07) &amp; P2 Shadow | State Machine (0 LLM calls) chọn tối đa 3 câu hỏi từ question_bank khi P1 ở vùng bất định/cần bổ sung bối cảnh; thu FactObservation (user_reported/UNVERIFIED) tính P2 Shadow mà tuyệt đối không ghi đè P1. |
| FR-06 | Luồng KN-First &amp; LLM 1-Shot | Tra cứu knowledge_base/question_bank trước: HIT thì dùng mẫu đã duyệt (0 LLM). Nếu MISS (case mới) và include_explanation=true, gọi Fast LLM tối đa 1 lần (Whitelist + Fallback), đồng thời ghi ứng viên đã khử PII vào kb_candidates (PENDING_REVIEW) để duyệt publish lên KN. |
| FR-07 | Chuyển đổi KLTN / NCKH | Cờ include_explanation (boolean): false khi MFI-01 gọi để tắt LLM cục bộ, tránh gọi chồng chéo và giữ P95 &lt; 300ms. |

## 4. Yêu cầu Phi chức năng & Ràng buộc An toàn (NFR)

NFR-01 (Hiệu năng 2 nhịp): Nhịp 1 (Scoring + KN Lookup + XAI Tầng 1, include_explanation=false) đạt P95 < 300ms; Nhịp 2 (có Fast LLM khi KN MISS) đạt P95 < 1.8s (timeout LLM 3.0s chuyển Deterministic Fallback).

NFR-02 (Zero-Hallucination & Whitelist): Mọi [SOURCE_ID] trong Phiếu thẩm định phải nằm trong Top-3 từ knowledge_base; không tự bịa nguồn hoặc khẳng định kết tội pháp lý.

NFR-03 (PostgreSQL & Tối thiểu hóa dữ liệu): Lưu metadata, P1/P2 Shadow, phiên xác minh và audit log trong PostgreSQL; không lưu mật khẩu/OTP thô; dữ liệu tệp tạm batch có TTL tự dọn.
