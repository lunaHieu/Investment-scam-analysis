# ENG01_03_Core_Features_and_Protocol_v3.0

> Bản chuyển Markdown ngày 13/12/2026 từ `ENG01_03_Core_Features_and_Protocol_v3.0.docx`. Đây là tài liệu nguồn; các mô tả, trạng thái và số liệu trong nguồn không chứng minh tính năng đã triển khai. Áp dụng [bộ bổ sung](<../../baseline/00_DOC_TRUOC.md>) cho các xung đột D01–D09. Xem [mục lục](<../../README.md>) để tra cứu tài liệu vận hành hiện tại.

SHA-256 nguồn: `8c0dce83ad2a7fc68f6c5cca933f3116a91c7add1960a2216838a722b2738077`.

ENG01_03_PROTOCOL (v3.0) — ĐẶC TẢ TÍNH NĂNG LÕI, POSTGRESQL & OPENAPI 3.1.0

Deterministic Rules (FIN_R01–R05, URL_R01–R04) · Agent V2 (CTX_R01–R07 & P2 Shadow) · KN-First Loop · EngineResponse chuẩn MFI-01

## 1. Bộ Quy tắc Miền Xác định (P1 Core)


| Mã luật | Tên dấu hiệu | Logic trích xuất | Mức độ |
| --- | --- | --- | --- |
| FIN_R01 | Cam kết lợi nhuận cố định phi thực tế | Lãi suất cố định theo ngày/tuần/tháng vượt ngưỡng hợp lý ('1%/ngày', '18%/tuần', 'x2 tài khoản'). | HIGH |
| FIN_R02 | Cam kết bảo toàn vốn / Bao lỗ 100% | Khẳng định phủ nhận rủi ro ('bao lỗ', 'hoàn vốn 100%', 'không bao giờ cháy tài khoản'). | HIGH |
| FIN_R03 | Kéo vốn 1-1 / Ủy thác nhóm kín | Kêu gọi giao dịch theo lệnh chuyên gia ('kéo vốn 1-1', 'đọc lệnh VIP', 'chia đôi lợi nhuận'). | MEDIUM |
| FIN_R04 | Chuyển tiền vào tài khoản cá nhân | Chỉ dẫn nạp vốn vào STK mang tên cá nhân hoặc ví không định danh pháp nhân. | HIGH |
| FIN_R05 | Thu phí mở khóa / Thuế trước khi rút | Yêu cầu nộp phí nâng cấp VIP, phí xác minh hoặc thuế để mở đóng băng rút vốn. | HIGH |
| URL_R01 | Giả mạo thương hiệu (Typosquatting) | Khoảng cách Levenshtein &amp; homoglyph so với danh sách CTCK/quỹ (VinaCapital, SSI, VNDirect, VPS...). | HIGH |
| URL_R02 | Đuôi tên miền (TLD) rủi ro cao | TLD hay bị lạm dụng (.xyz, .top, .vip, .club, .icu, .click) kèm từ khóa tài chính. | MEDIUM |
| URL_R03 | Cấu trúc Subdomain bất thường | Subdomain đa tầng chứa từ khóa tạo niềm tin giả ('vip-invest', 'vn-secure', 'app-trading'). | HIGH |
| URL_R04 | Liên kết rút gọn che đích đến | Dịch vụ rút gọn URL (bit.ly, tinyurl, t.co...) trong tin nhắn mời chào. | MEDIUM |

## 2. Agent V2 (CTX_R01–R07) & Tách biệt P1 / P2 Shadow

P1 là điểm rủi ro kỹ thuật bất biến. Khi 0.35 ≤ P1 < 0.85 hoặc trạng thái ABSTAINED, State Machine (0 LLM calls) chọn tối đa 3 câu hỏi từ bảng question_bank theo các quy tắc CTX_R01–CTX_R07 để tính P2 Shadow = min(1.00, max(P1, P1 + Σ Δw_i)):


| Mã luật | Quy tắc ngữ cảnh (Investment Scam) | Tác động P2 Shadow |
| --- | --- | --- |
| CTX_R01 | Mời chào qua nhóm kín / tài khoản lạ (Telegram, Zalo, Facebook) | +0.10, gắn cờ UNOFFICIAL_CHANNEL |
| CTX_R02 | Hứa hẹn bảo đảm / bao lỗ / lợi nhuận cố định ngoài hợp đồng | +0.15, gắn cờ GUARANTEED_RETURN_CLAIM |
| CTX_R03 | Yêu cầu tải ứng dụng ngoài kho chính thức (APK/IPA/link web) | +0.18, gắn cờ UNVERIFIED_APP_INSTALL |
| CTX_R04 | Thúc giục nạp tiền gấp (FOMO / sắp hết suất VIP) | +0.12, gắn cờ COERCIVE_URGENCY |
| CTX_R05 | Đã kiểm tra giấy phép UBCKNN / IAPD chưa? | +0.05 nếu chưa; -0.05 (giữ sàn ≥ P1) nếu đã xác minh chính thức |
| CTX_R06 | Yêu cầu chuyển tiền vào tài khoản cá nhân / bên thứ ba | +0.18, gắn cờ PERSONAL_BENEFICIARY |
| CTX_R07 | Đòi nộp thêm phí/thuế mới cho rút tiền đã nạp | +0.20, gắn cờ ADVANCE_FEE_TRAP |

## 3. Luồng Cập nhật Tri thức (KN-First + LLM 1-Shot + Knowledge Promotion)

1) Online Lookup: Tìm kiếm trên knowledge_base và question_bank (PostgreSQL tsvector/pgvector). Nếu similarity ≥ τ_hit → dùng trực tiếp kết quả KN (generation_mode='KN_CACHE_HIT', 0 LLM calls).

2) LLM 1-Shot (khi KN MISS & include_explanation=true): Gọi Fast LLM tối đa 1 lần (timeout 3.0s, fallback Deterministic Template) qua Whitelist Validator; đồng thời tách chữ ký mẫu đã khử PII ghi vào bảng kb_candidates (status='PENDING_REVIEW').

3) Offline Knowledge Update: Quản trị viên/người rà soát duyệt từ kb_candidates → publish vào knowledge_base & question_bank (gắn kb_version). Lần sau gặp biến thể tương tự sẽ HIT trực tiếp KN mà không gọi LLM.

## 4. Lược đồ PostgreSQL 15+ (11 Bảng Chuẩn hóa)


| STT | Tên bảng PostgreSQL | Khóa &amp; Mục đích chính |
| --- | --- | --- |
| 1 | analysis_requests | PK request_id; raw_text_hash, normalized_urls JSONB, caller_mode, include_explanation, created_at. |
| 2 | extracted_features | PK feature_id, FK request_id; features_json JSONB, extractor_version. |
| 3 | model_predictions | PK prediction_id, FK request_id; p_stat, p_enc, s_rule, p_raw, p_calibrated, model_version. |
| 4 | p1_assessments | PK p1_id, FK request_id UNIQUE; decision_status, calibrated_risk_score, dimension_scores JSONB, evidence_spans JSONB, feature_contributions JSONB. |
| 5 | verification_sessions | PK session_id, FK request_id, p1_id; session_status (ACTIVE/COMPLETED/EARLY_STOPPED), turn_count (&lt;=3). |
| 6 | verification_turns | PK turn_id, FK session_id; turn_index, target_ctx_rule, question_code, answer_code, fact_observation JSONB. |
| 7 | p2_shadow_assessments | PK p2_id, FK session_id UNIQUE; p1_score_ref, p2_shadow_score, matched_ctx_rules JSONB, advice_vi. |
| 8 | knowledge_base | PK kb_id; source_id, title, content, tsv TSVECTOR, embedding VECTOR, kb_version, hit_count, is_active. |
| 9 | question_bank | PK q_id; ctx_rule_code, trigger_pattern, question_vi, options JSONB, kb_version, is_active. |
| 10 | kb_candidates | PK cand_id; source_request_id, sanitized_pattern, proposed_payload JSONB, status (PENDING_REVIEW/APPROVED/REJECTED), reviewed_by. |
| 11 | audit_and_integration_logs | PK log_id, FK request_id; endpoint, caller_id, generation_mode, latency_ms JSONB, security_event, created_at. |

## 5. Hợp đồng OpenAPI 3.1.0 & Chuẩn EngineResponse (Plug-and-Play MFI-01)


| Method &amp; Endpoint | Vai trò | Ghi chú ENG01 / MFI |
| --- | --- | --- |
| GET /api/v1/scam/health | Kiểm tra sức khỏe &amp; kết nối PostgreSQL | Trả engine_id='ENG-01', version='3.0.0', db='postgresql', kb_version |
| POST /api/v1/scam/analyze | Phân tích đơn lẻ (Text/URL) → EngineResponse | include_explanation=true (ENG01) &#124; false (MFI-01 ORC-01) |
| POST /api/v1/scam/analyze/batch | Phân tích hàng loạt CSV (Ablation/Audit) | include_explanation=false mặc định; file tạm có TTL tự dọn |
| POST /api/v1/scam/verify/start | Mở phiên Agent V2 (ENG01 độc lập) | Trả câu hỏi đầu tiên từ question_bank (0 LLM) |
| POST /api/v1/scam/verify/answer | Gửi trả lời &amp; tính P2 Shadow | Không ghi đè p1_assessment |
| GET /api/v1/scam/assessments/{request_id} | Truy xuất hồ sơ P1, P2 Shadow &amp; Trace | Phục vụ Workbench &amp; kiểm toán |

// RESPONSE SCHEMA CHUẨN HÓA (EngineResponse — Dùng chung cho ENG01 & MFI-01)
{
  "request_id": "req_20261212_001",
  "engine_id": "ENG-01",
  "engine_version": "eng01-v3.0-hybrid",
  "status": "COMPLETED", // COMPLETED | DEGRADED | ABSTAINED | ERROR
  "p1_assessment": {
    "decision_status": "HIGH_RISK", // SAFE | WARNING | HIGH_RISK | ABSTAINED
    "score_type": "calibrated_probability",
    "calibrated_risk_score": 0.94,
    "heuristic_band_demo": [0.90, 0.97], // Chỉ dùng hiển thị tham khảo; CI thống kê tính từ bootstrap tập test
    "dimension_scores": {
      "financial_claims": 0.96, "url_infrastructure": 0.92,
      "precedent_similarity": 0.91, "manipulation_language": 0.88
    }
  },
  "xai_tier1": {
    "feature_contributions": {"financial_claims": 0.45, "url_infrastructure": 0.35, "semantic_text": 0.20},
    "evidence_spans": [
      {"span_id": "EV_01", "type": "FINANCIAL_CLAIM", "rule_id": "FIN_R01", "matched_text": "18%/tuần, bao lỗ 100%", "start_idx": 18, "end_idx": 40, "severity": "HIGH"}
    ],
    "retrieved_precedents": [
      {"case_id": "KB_INV_003", "source_id": "UBCKNN_2023_01", "similarity_score": 0.89}
    ]
  },
  "agent_ctx": {
    "needs_verification": false, // true nếu 0.35 <= P1 < 0.85 hoặc ABSTAINED
    "candidate_questions": [],  // Danh sách mã CTX_R* gợi ý (0 LLM)
    "p2_shadow": null           // Object P2 Shadow sau khi trả lời Agent V2
  },
  "abstention_guidance": null,
  "xai_tier2": {
    "generation_mode": "KN_CACHE_HIT", // KN_CACHE_HIT | LLM_GROUNDED | DETERMINISTIC_FALLBACK | SKIPPED
    "suspected_pattern": "...",
    "extracted_evidences": ["..."],
    "regulatory_comparison": "... [UBCKNN_2023_01]",
    "verification_checklist": ["..."],
    "disclaimer": "Kết quả hỗ trợ sàng lọc rủi ro tham khảo, không cấu thành kết luận pháp lý."
  },
  "latency_ms": {"scoring_and_kn_ms": 115, "llm_ms": 0, "total_ms": 115}
}
