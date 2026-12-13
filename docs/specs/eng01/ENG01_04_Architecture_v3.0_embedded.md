# Phụ lục dữ liệu nhúng — ENG01_04_Architecture_v3.0

> Dữ liệu JSON, mã JavaScript và SVG trích nguyên từ tài liệu nguồn để tra cứu đầy đủ. Không được thực thi khi đọc/nhập tài liệu. Đây là mã prototype/hiển thị nguồn, không phải mã ứng dụng ENG01 đã triển khai.

[Nội dung Markdown](<ENG01_04_Architecture_v3.0.md>)

## Sơ đồ SVG 1


```xml
<svg width="1080" height="475" viewbox="0 0 1080 475" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">&#13;
          <defs>&#13;
            <marker id="arrow" viewbox="0 0 10 10" refx="8" refy="5" markerwidth="6" markerheight="6" orient="auto-start-reverse">&#13;
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>&#13;
            </marker>&#13;
            <marker id="arrowTeal" viewbox="0 0 10 10" refx="8" refy="5" markerwidth="6" markerheight="6" orient="auto-start-reverse">&#13;
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f766e"/>&#13;
            </marker>&#13;
          </defs>&#13;
&#13;
          <rect x="20" y="25" width="230" height="68" rx="8" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.5"/>&#13;
          <text x="135" y="50" text-anchor="middle" font-size="13" font-weight="700" fill="#1e3a8a">KLTN Investigation UI</text>&#13;
          <text x="135" y="70" text-anchor="middle" font-size="11" fill="#334155">include_explanation = true</text>&#13;
&#13;
          <rect x="20" y="115" width="230" height="68" rx="8" fill="#f1f5f9" stroke="#475569" stroke-width="1.5"/>&#13;
          <text x="135" y="140" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">NCKH MFI-01 (ORC-01)</text>&#13;
          <text x="135" y="160" text-anchor="middle" font-size="11" fill="#334155">include_explanation = false</text>&#13;
&#13;
          <rect x="300" y="55" width="200" height="100" rx="10" fill="#0f172a" stroke="#1d4ed8" stroke-width="2"/>&#13;
          <text x="400" y="88" text-anchor="middle" font-size="13" font-weight="700" fill="#ffffff">FastAPI Gateway</text>&#13;
          <text x="400" y="108" text-anchor="middle" font-size="11" fill="#93c5fd">OpenAPI 3.1.0</text>&#13;
          <text x="400" y="128" text-anchor="middle" font-size="10.5" fill="#cbd5e1">POST /api/v1/scam/analyze</text>&#13;
&#13;
          <line x1="250" y1="59" x2="296" y2="90" stroke="#334155" stroke-width="1.6" marker-end="url(#arrow)"/>&#13;
          <line x1="250" y1="149" x2="296" y2="120" stroke="#334155" stroke-width="1.6" marker-end="url(#arrow)"/>&#13;
&#13;
          <rect x="550" y="20" width="505" height="200" rx="10" fill="#ffffff" stroke="#1d4ed8" stroke-width="1.8"/>&#13;
          <text x="570" y="45" font-size="13" font-weight="700" fill="#1d4ed8">KHỐI 1: HYBRID RISK SCORING &amp; 2-GATE ABSTAINED (Luôn chạy &lt; 300ms)</text>&#13;
&#13;
          <rect x="570" y="60" width="145" height="60" rx="6" fill="#eff6ff" stroke="#93c5fd"/>&#13;
          <text x="642" y="84" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0f172a">Statistical ML (v1.5)</text>&#13;
          <text x="642" y="102" text-anchor="middle" font-size="10" fill="#475569">TF-IDF + LogReg</text>&#13;
&#13;
          <rect x="730" y="60" width="145" height="60" rx="6" fill="#eff6ff" stroke="#93c5fd"/>&#13;
          <text x="802" y="84" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0f172a">Deep Encoder (v2.0)</text>&#13;
          <text x="802" y="102" text-anchor="middle" font-size="10" fill="#475569">PhoBERT / BGE-M3</text>&#13;
&#13;
          <rect x="890" y="60" width="145" height="60" rx="6" fill="#eff6ff" stroke="#93c5fd"/>&#13;
          <text x="962" y="84" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0f172a">Domain Rules</text>&#13;
          <text x="962" y="102" text-anchor="middle" font-size="10" fill="#475569">FIN_R01-05 &amp; URL_R01-04</text>&#13;
&#13;
          <rect x="570" y="138" width="465" height="64" rx="6" fill="#f8fafc" stroke="#cbd5e1"/>&#13;
          <text x="802" y="160" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0f172a">Dynamic Meta-Fusion + Calibration + 2-Gate ABSTAINED + XAI Tầng 1 Spans</text>&#13;
          <text x="802" y="179" text-anchor="middle" font-size="10" fill="#475569">Xuất: calibrated_risk_score, decision_status, evidence_spans (start_idx, end_idx), abstention_guidance</text>&#13;
&#13;
          <line x1="500" y1="105" x2="546" y2="105" stroke="#334155" stroke-width="1.8" marker-end="url(#arrow)"/>&#13;
&#13;
          <rect x="550" y="248" width="505" height="198" rx="10" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.8"/>&#13;
          <text x="570" y="273" font-size="13" font-weight="700" fill="#0f766e">KHỐI 2: LOCAL RAG &amp; CONTROLLED XAI TẦNG 2 EXPLAINER</text>&#13;
&#13;
          <rect x="570" y="290" width="215" height="68" rx="6" fill="#ffffff" stroke="#5eead4"/>&#13;
          <text x="677" y="315" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0f172a">Local Knowledge RAG</text>&#13;
          <text x="677" y="333" text-anchor="middle" font-size="10" fill="#475569">PostgreSQL (tsvector + pgvector) (Top-3)</text>&#13;
          <text x="677" y="348" text-anchor="middle" font-size="9.5" fill="#0f766e">Luôn chạy (XAI Tầng 1 tiền lệ)</text>&#13;
&#13;
          <rect x="815" y="290" width="220" height="68" rx="6" fill="#ffffff" stroke="#5eead4"/>&#13;
          <text x="925" y="315" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0f172a">Controlled Fast LLM</text>&#13;
          <text x="925" y="333" text-anchor="middle" font-size="10" fill="#475569">JSON Schema + Whitelist Check</text>&#13;
          <text x="925" y="348" text-anchor="middle" font-size="9.5" fill="#b45309">Chỉ chạy khi include_explanation=true</text>&#13;
&#13;
          <rect x="570" y="372" width="465" height="54" rx="6" fill="#ffffff" stroke="#99f6e4"/>&#13;
          <text x="802" y="395" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0f172a">Deterministic Template Fallback (Timeout &gt; 3.0s) &amp; Legal Disclaimer</text>&#13;
          <text x="802" y="413" text-anchor="middle" font-size="10" fill="#475569">Đảm bảo độ sẵn sàng 100% và 0% vi phạm ranh giới phán quyết pháp lý</text>&#13;
&#13;
          <line x1="802" y1="220" x2="802" y2="244" stroke="#0f766e" stroke-width="1.8" marker-end="url(#arrowTeal)"/>&#13;
&#13;
          <rect x="20" y="248" width="480" height="198" rx="10" fill="#ffffff" stroke="#64748b" stroke-width="1.6"/>&#13;
          <text x="40" y="274" font-size="13" font-weight="700" fill="#0f172a">PostgreSQL PERSISTENCE &amp; AUDIT STORE (11 bảng)</text>&#13;
          <text x="40" y="298" font-size="10.5" fill="#334155">• analysis_requests, extracted_features, model_predictions (Đầu vào &amp; điểm thành phần)</text>&#13;
          <text x="40" y="318" font-size="10.5" fill="#334155">• p1_assessments (Điểm P1 bất biến, evidence_spans JSONB, feature_contributions)</text>&#13;
          <text x="40" y="338" font-size="10.5" fill="#334155">• verification_sessions, verification_turns, p2_shadow_assessments (Agent V2 &amp; P2)</text>&#13;
          <text x="40" y="358" font-size="10.5" fill="#334155">• knowledge_base (tsvector + pgvector), question_bank (CTX_R01–R07 &amp; câu hỏi mới)</text>&#13;
          <text x="40" y="378" font-size="10.5" fill="#334155">• kb_candidates (PENDING_REVIEW chờ duyệt publish lên KN)</text>&#13;
          <text x="40" y="398" font-size="10.5" fill="#334155">• audit_and_integration_logs (Độ trễ, generation_mode, trace OpenAPI)</text>&#13;
&#13;
          <line x1="550" y1="342" x2="504" y2="342" stroke="#334155" stroke-width="1.6" marker-end="url(#arrow)"/>&#13;
        </svg>
```
