# Phụ lục dữ liệu nhúng — ENG01_Prototype_Workbench_v3.0

> Dữ liệu JSON, mã JavaScript và SVG trích nguyên từ tài liệu nguồn để tra cứu đầy đủ. Không được thực thi khi đọc/nhập tài liệu. Đây là mã prototype/hiển thị nguồn, không phải mã ứng dụng ENG01 đã triển khai.

[Nội dung Markdown](<ENG01_Prototype_Workbench_v3.0.md>)

## script-1 (text/javascript)


```javascript

    const PRESETS = {
      bo: {
        text: "Tham gia nhóm VIP cam kết lợi nhuận 18%/tuần, bao lỗ 100%, chuyên gia kéo vốn 1-1, đăng ký ngay tại https://vinacapital-vip-invest.xyz",
        url: "https://vinacapital-vip-invest.xyz"
      },
      fund: {
        text: "Cơ hội ủy thác đầu tư vàng phái sinh quốc tế cùng quỹ SSI-Global, nạp tối thiểu 5 triệu qua tài khoản cá nhân trưởng phòng để nhận lãi 2%/ngày tại https://ssi-global-fx.top",
        url: "https://ssi-global-fx.top"
      },
      abstain: {
        text: "Dạo này thị trường biến động quá, ai muốn tìm hiểu kênh đầu tư kiếm thêm thu nhập buổi tối thì nhắn tin riêng cho mình nhé.",
        url: ""
      },
      safe: {
        text: "Công ty Quản lý Quỹ VCBF công bố báo cáo giá trị tài sản ròng (NAV) định kỳ tuần này của Quỹ đầu tư Cổ phiếu Hàng đầu VCBF-BCF tại website chính thức https://www.vcbf.com",
        url: "https://www.vcbf.com"
      }
    };

    function escapeHtml(str) {
      return str
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
    }

    function renderHighlightedText(rawText, spans) {
      if (!rawText) return "<em>Không có nội dung văn bản.</em>";
      const validSpans = (spans || [])
        .filter(s => typeof s.start_idx === "number" && typeof s.end_idx === "number" && s.start_idx >= 0 && s.end_idx > s.start_idx && s.end_idx <= rawText.length)
        .sort((a, b) => a.start_idx - b.start_idx);

      if (validSpans.length === 0) return escapeHtml(rawText);

      let html = "";
      let cursor = 0;
      for (const sp of validSpans) {
        if (sp.start_idx < cursor) continue; // skip overlapping
        html += escapeHtml(rawText.slice(cursor, sp.start_idx));
        const cls = sp.severity === "HIGH" ? "ev-high" : "ev-med";
        html += `<mark class="${cls}" title="${escapeHtml(sp.rule_id + ': ' + sp.reason)}">${escapeHtml(rawText.slice(sp.start_idx, sp.end_idx))}</mark>`;
        cursor = sp.end_idx;
      }
      html += escapeHtml(rawText.slice(cursor));
      return html;
    }

    function switchMainTab(tabId, btn) {
      document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
      document.querySelectorAll('nav.top-tabs button').forEach(b => b.classList.remove('active'));
      document.getElementById('tab-' + tabId).classList.add('active');
      btn.classList.add('active');
    }

    function filterBatchTable() {
      const val = document.getElementById('batchFilter').value;
      document.querySelectorAll('#batchTable tbody tr').forEach(tr => {
        tr.style.display = (val === 'ALL' || tr.dataset.status === val) ? '' : 'none';
      });
    }

    function updateModeDesc() {
      const checked = document.getElementById('flagExplanation').checked;
      document.getElementById('modeDesc').textContent = checked
        ? "Đang bật (true): Chế độ KLTN độc lập — Chạy đủ Khối 1 + Local RAG + XAI Tầng 2 (Fast LLM)."
        : "Đang tắt (false): Chế độ NCKH MFI-01 — Chỉ chạy Khối 1 + Local RAG (< 300ms), nhường XAI Tầng 2 cho Shared Agent.";
      document.getElementById('callerBadge').textContent = checked ? "caller: kltn_workbench" : "caller: mfi01_orc01";
    }

    function loadPreset(key) {
      const p = PRESETS[key];
      document.getElementById('inputText').value = p.text;
      document.getElementById('inputUrl').value = p.url;
      runAnalysis();
    }

    function collectSpans(text, url) {
      const spans = [];
      let spanCount = 1;

      const addMatch = (regex, type, rule_id, severity, reason) => {
        regex.lastIndex = 0;
        let m;
        while ((m = regex.exec(text)) !== null) {
          spans.push({
            span_id: `EV_${String(spanCount++).padStart(2, "0")}`,
            type,
            rule_id,
            matched_text: m[0],
            start_idx: m.index,
            end_idx: m.index + m[0].length,
            severity,
            reason
          });
        }
      };

      // Financial Claim Rules FIN_R01 - FIN_R05
      addMatch(/cam kết lợi nhuận[^,.;\n]*/gi, "FINANCIAL_CLAIM", "FIN_R01", "HIGH", "Cam kết lãi suất cố định phi thực tế");
      addMatch(/lãi\s*[0-9]+([.,][0-9]+)?%\s*\/\s*(ngày|tuần|tháng)/gi, "FINANCIAL_CLAIM", "FIN_R01", "HIGH", "Cam kết mức sinh lời cố định bất thường");
      addMatch(/(bao lỗ(\s*100%)?|hoàn vốn\s*100%|cam kết không rủi ro)/gi, "FINANCIAL_CLAIM", "FIN_R02", "HIGH", "Cam kết bảo toàn vốn / phủ nhận rủi ro đầu tư");
      addMatch(/(kéo vốn\s*1-1|đọc lệnh\s*vip|ủy thác đầu tư[^,.;\n]*)/gi, "FINANCIAL_CLAIM", "FIN_R03", "MEDIUM", "Kêu gọi ủy thác giao dịch hoặc kéo vốn nhóm kín");
      addMatch(/tài khoản cá nhân[^,.;\n]*/gi, "FINANCIAL_CLAIM", "FIN_R04", "HIGH", "Yêu cầu chuyển tiền đầu tư vào tài khoản cá nhân");
      addMatch(/(phí mở khóa|phí nâng cấp vip|nộp thêm thuế[^,.;\n]*)/gi, "FINANCIAL_CLAIM", "FIN_R05", "HIGH", "Dấu hiệu thu phí mở khóa / thuế trước khi cho rút vốn");

      // URL Infrastructure Rules URL_R01 - URL_R04
      const combinedUrls = new Set();
      if (url) combinedUrls.add(url);
      const inlineUrls = text.match(/https?:\/\/[^\s,]+/gi) || [];
      inlineUrls.forEach(u => combinedUrls.add(u));

      combinedUrls.forEach(u => {
        const lowerU = u.toLowerCase();
        const isOfficial = /^https?:\/\/(www\.)?(vcbf\.com|ssi\.com\.vn|vndirect\.com\.vn|vps\.com\.vn|ssc\.gov\.vn)(\/|$)/i.test(lowerU);
        if (isOfficial) return;

        let ruleId = null;
        let severity = "MEDIUM";
        let reason = "";

        if (/(vinacapital|ssi|vcbf|vndirect|vps|techcombank)/i.test(lowerU)) {
          ruleId = "URL_R01";
          severity = "HIGH";
          reason = "Nghi vấn giả mạo tên miền tổ chức tài chính / quỹ đầu tư uy tín";
        } else if (/(vip-invest|vn-secure|app-trading|global-fx)/i.test(lowerU)) {
          ruleId = "URL_R03";
          severity = "HIGH";
          reason = "Cấu trúc subdomain/tên miền chứa từ khóa tạo niềm tin giả";
        } else if (/(\.xyz|\.top|\.vip|\.club|\.icu|\.click)(\/|$)/i.test(lowerU)) {
          ruleId = "URL_R02";
          severity = "MEDIUM";
          reason = "Sử dụng đuôi tên miền (TLD) rủi ro cao thường dùng cho sàn ảo ngắn hạn";
        } else if (/(bit\.ly|tinyurl\.com|t\.co|rutgon)/i.test(lowerU)) {
          ruleId = "URL_R04";
          severity = "MEDIUM";
          reason = "Sử dụng liên kết rút gọn che giấu địa chỉ trang đích thực tế";
        }

        if (ruleId) {
          const idx = text.indexOf(u);
          spans.push({
            span_id: `EV_${String(spanCount++).padStart(2, "0")}`,
            type: "SUSPICIOUS_URL",
            rule_id: ruleId,
            matched_text: u,
            start_idx: idx >= 0 ? idx : null,
            end_idx: idx >= 0 ? idx + u.length : null,
            severity,
            reason
          });
        }
      });

      return spans;
    }

    function analyzeInput(rawText, rawUrl) {
      const normalized = rawText.trim().replace(/\s+/g, " ");
      const words = normalized ? normalized.split(" ") : [];
      const spans = collectSpans(rawText, rawUrl);

      const finSpans = spans.filter(s => s.type === "FINANCIAL_CLAIM");
      const urlSpans = spans.filter(s => s.type === "SUSPICIOUS_URL");
      const hasHighRule = spans.some(s => s.severity === "HIGH");
      const isOfficialUrl = rawUrl && /^https?:\/\/(www\.)?(vcbf\.com|ssi\.com\.vn|vndirect\.com\.vn|vps\.com\.vn|ssc\.gov\.vn)(\/|$)/i.test(rawUrl.trim());

      // CỔNG 1: Input Sufficiency Gate (< 15 từ VÀ không có URL VÀ không kích hoạt luật tài chính)
      if (words.length < 15 && !rawUrl && finSpans.length === 0) {
        return buildAbstainedResult(
          rawText,
          spans,
          0.50,
          "INSUFFICIENT_CONTEXT",
          "Đầu vào quá ngắn (< 15 từ), không kèm đường dẫn giao dịch và thiếu cam kết tài chính định lượng nên chưa đủ căn cứ kết luận.",
          ["URL / Tên miền sàn hoặc ứng dụng", "Tên pháp nhân hoặc mã số thuế tổ chức", "Cam kết lợi nhuận hoặc phương thức nạp vốn"]
        );
      }

      let finScore = finSpans.length > 0 ? Math.min(96, 68 + finSpans.length * 14) : 12;
      let urlScore = isOfficialUrl ? 3 : (urlSpans.length > 0 ? (urlSpans.some(u => u.severity === "HIGH") ? 92 : 76) : (rawUrl ? 28 : 0));
      let semScore = 18;
      if (/(nhóm vip|chuyên gia|kiếm thêm thu nhập|cơ hội đầu tư|nạp tối thiểu|lợi nhuận)/i.test(normalized)) {
        semScore = 62;
      }
      if (isOfficialUrl && finSpans.length === 0) {
        finScore = 5;
        semScore = 8;
      }

      // Trọng số động: ưu tiên URL nếu người dùng nhập URL rủi ro kèm văn bản ngắn
      let weights = { financial_claims: 0.45, url_infrastructure: 0.35, semantic_text: 0.20 };
      if (!rawUrl && urlSpans.length === 0) {
        weights = { financial_claims: 0.65, url_infrastructure: 0.00, semantic_text: 0.35 };
      } else if (words.length < 15 && urlSpans.length > 0) {
        weights = { financial_claims: 0.10, url_infrastructure: 0.75, semantic_text: 0.15 };
      }

      let rawScore = (
        finScore * weights.financial_claims +
        urlScore * weights.url_infrastructure +
        semScore * weights.semantic_text
      ) / 100;

      if (hasHighRule && rawScore < 0.82) rawScore = 0.86;
      const calibratedScore = Number(Math.min(0.98, Math.max(0.04, rawScore)).toFixed(2));

      // CỔNG 2: Score Uncertainty Gate ([0.42, 0.58] VÀ không kích hoạt luật HIGH)
      if (calibratedScore >= 0.42 && calibratedScore <= 0.58 && !hasHighRule) {
        return buildAbstainedResult(
          rawText,
          spans,
          calibratedScore,
          "MODEL_UNCERTAINTY",
          "Xác suất hiệu chỉnh nằm trong vùng bất định [0.42, 0.58] và chưa phát hiện bằng chứng vi phạm mức cao; hệ thống từ chối gán nhãn cảm tính.",
          ["Giấy phép hoạt động của tổ chức", "Đường dẫn sàn giao dịch chính thức", "Điều khoản cam kết lợi nhuận / rút vốn"]
        );
      }

      const decisionStatus = calibratedScore >= 0.80 ? "HIGH_RISK" : calibratedScore >= 0.59 ? "WARNING" : "SAFE";
      const precedent = calibratedScore >= 0.59 ? {
        case_id: /ssi|vàng|forex/i.test(normalized) ? "KB_INV_007" : "KB_INV_003",
        source_id: /ssi|vàng|forex/i.test(normalized) ? "NHNN_2024_02" : "UBCKNN_2023_01",
        title: /ssi|vàng|forex/i.test(normalized)
          ? "Cảnh báo mạo danh công ty chứng khoán huy động ủy thác sàn vàng/Forex trái phép"
          : "Giả mạo công ty quản lý quỹ mời chào đầu tư cam kết lợi nhuận cố định",
        similarity_score: 0.89,
        reference_url: "https://ssc.gov.vn/"
      } : null;

      return {
        text: rawText,
        status: decisionStatus,
        score: calibratedScore,
        ci: [Number(Math.max(0.01, calibratedScore - 0.04).toFixed(2)), Number(Math.min(1.0, calibratedScore + 0.03).toFixed(2))],
        dims: {
          financial_claims: Number((finScore / 100).toFixed(2)),
          url_infrastructure: Number((urlScore / 100).toFixed(2)),
          precedent_similarity: precedent ? precedent.similarity_score : 0.08,
          manipulation_language: Number((semScore / 100).toFixed(2))
        },
        weights,
        spans,
        precedent,
        abstention_guidance: null,
        report: decisionStatus === "SAFE" ? {
          suspected_pattern: "Thông tin công bố minh bạch, không chứa cam kết lợi nhuận phi thực tế hay tên miền giả mạo.",
          extracted_evidences: [
            "Không phát hiện cụm từ cam kết lãi suất cố định hoặc yêu cầu chuyển tiền vào tài khoản cá nhân.",
            isOfficialUrl ? "Tên miền khớp với danh sách cổng thông tin chính thức được cơ quan quản lý cấp phép." : "Không phát hiện hạ tầng tên miền lừa đảo trong nội dung cung cấp."
          ],
          regulatory_comparison: "Phù hợp quy định công bố thông tin minh bạch trên thị trường tài chính — chứng khoán.",
          verification_checklist: [
            "Luôn kiểm tra chứng chỉ bảo mật HTTPS và thực hiện giao dịch trực tiếp trên ứng dụng/cổng chính thức của tổ chức."
          ]
        } : {
          suspected_pattern: "Tổ hợp dấu hiệu mời chào đầu tư cam kết sinh lời bất thường kết hợp hạ tầng tên miền không chính thức.",
          extracted_evidences: spans.length > 0
            ? spans.map(s => `[${s.rule_id}] Trích xuất "${s.matched_text}" — ${s.reason}.`)
            : ["Ngôn ngữ lôi kéo tham gia nhóm đầu tư cam kết thu nhập cao bất thường."],
          regulatory_comparison: `Theo khuyến cáo chính thức [${precedent ? precedent.source_id : "UBCKNN_2023_01"}], các tổ chức tài chính được cấp phép không mời chào ủy thác qua nhóm kín cam kết lợi nhuận cố định.`,
          verification_checklist: [
            "Tra cứu danh sách công ty chứng khoán và quản lý quỹ được cấp phép tại cổng thông tin UBCKNN (ssc.gov.vn).",
            "Tuyệt đối không chuyển tiền vào tài khoản mang tên cá nhân hoặc nộp phí mở khóa để rút vốn."
          ]
        }
      };
    }

    function buildAbstainedResult(rawText, spans, score, reasonCode, explanation, missingSignals) {
      return {
        text: rawText,
        status: "ABSTAINED",
        score,
        ci: [0.42, 0.58],
        dims: {
          financial_claims: 0.22,
          url_infrastructure: 0.00,
          precedent_similarity: 0.45,
          manipulation_language: 0.54
        },
        weights: { financial_claims: 0.50, url_infrastructure: 0.00, semantic_text: 0.50 },
        spans,
        precedent: null,
        abstention_guidance: {
          reason_code: reasonCode,
          explanation,
          missing_signals: missingSignals,
          verification_questions: [
            "Đơn vị mời chào có tên pháp nhân đầy đủ, mã số doanh nghiệp và giấy phép của UBCKNN/NHNN hay không?",
            "Đường dẫn trang web hoặc ứng dụng giao dịch chính thức mà đối phương yêu cầu đăng ký là gì?",
            "Có cam kết mức lợi nhuận cố định hoặc yêu cầu chuyển tiền vào tài khoản cá nhân hay không?"
          ],
          next_step_instruction: "Yêu cầu người mời cung cấp các thông tin định danh trên, sau đó dán lại vào ENG-01 để hệ thống thẩm định tiếp."
        },
        report: null
      };
    }

    function runAnalysis() {
      const text = document.getElementById('inputText').value;
      const url = document.getElementById('inputUrl').value.trim();
      const includeExp = document.getElementById('flagExplanation').checked;

      const res = analyzeInput(text, url);

      const badge = document.getElementById('statusBadge');
      badge.textContent = res.status;
      badge.className = 'badge ' + (
        res.status === 'HIGH_RISK' ? 'badge-high' :
        res.status === 'WARNING' ? 'badge-warn' :
        res.status === 'SAFE' ? 'badge-safe' : 'badge-abstain'
      );

      document.getElementById('scoreVal').textContent = (res.score * 100).toFixed(1) + '%';
      document.getElementById('lat1Val').textContent = '142 ms';
      const runLlm = includeExp && res.status !== 'ABSTAINED';
      document.getElementById('lat2Val').textContent = runLlm ? '980 ms' : '0 ms (Skipped)';

      const dimLabels = {
        financial_claims: "Cam kết tài chính",
        url_infrastructure: "Cấu trúc URL / Domain",
        precedent_similarity: "Tương đồng tiền lệ RAG",
        manipulation_language: "Ngôn ngữ eng02 túng"
      };
      document.getElementById('dimensionBars').innerHTML = Object.entries(res.dims).map(([k, v]) => {
        const pct = Math.round(v * 100);
        const color = pct >= 70 ? '#dc2626' : pct >= 42 ? '#d97706' : '#16a34a';
        return `
          <div class="bar-group">
            <div class="bar-head"><span>${dimLabels[k]}</span><span>${pct}%</span></div>
            <div class="bar-track"><div class="bar-fill" style="width:${pct}%;background:${color}"></div></div>
          </div>
        `;
      }).join('');

      document.getElementById('highlightPreview').innerHTML = renderHighlightedText(text, res.spans);

      const precDiv = document.getElementById('precedentPreview');
      if (res.precedent) {
        precDiv.innerHTML = `<div class="precedent-chip"><strong>Tiền lệ Local RAG (${escapeHtml(res.precedent.source_id)} · Tương đồng ${Math.round(res.precedent.similarity_score * 100)}%):</strong> ${escapeHtml(res.precedent.title)}</div>`;
      } else {
        precDiv.innerHTML = "";
      }

      const stage2Title = document.getElementById('stage2Title');
      const genBadge = document.getElementById('genModeBadge');
      const expBody = document.getElementById('explanationBody');

      if (res.status === 'ABSTAINED') {
        stage2Title.textContent = "Nhịp 2: ABSTAINED Guidance View (Chưa đủ căn cứ kết luận)";
        genBadge.textContent = res.abstention_guidance.reason_code;
        genBadge.className = 'badge badge-abstain';
        expBody.innerHTML = `
          <div class="abstain-panel">
            <h4>Hệ thống kích hoạt Selective Prediction (Từ chối gán nhãn cảm tính)</h4>
            <p style="margin:0 0 8px;">${escapeHtml(res.abstention_guidance.explanation)}</p>
            <strong>Tín hiệu định danh đang thiếu:</strong>
            <div class="abstain-tags">
              ${res.abstention_guidance.missing_signals.map(m => `<span class="abstain-tag">${escapeHtml(m)}</span>`).join('')}
            </div>
            <strong>Danh sách câu hỏi cần tự xác minh trước khi giao dịch:</strong>
            <ul style="margin:6px 0 8px;padding-left:18px;">
              ${res.abstention_guidance.verification_questions.map(q => `<li>${escapeHtml(q)}</li>`).join('')}
            </ul>
            <div style="font-size:0.83rem;color:#334155;"><strong>Bước tiếp theo:</strong> ${escapeHtml(res.abstention_guidance.next_step_instruction)}</div>
          </div>
        `;
      } else if (!includeExp) {
        stage2Title.textContent = "Nhịp 2: XAI Tầng 2 — Phiếu Thẩm định Rủi ro AI";
        genBadge.textContent = 'SKIPPED (MFI-01 MODE)';
        genBadge.className = 'badge badge-abstain';
        expBody.innerHTML = `<p style="font-size:0.88rem;color:var(--muted);margin:6px 0;">
          <strong>Chế độ NCKH (<code>include_explanation = false</code>):</strong> ENG-01 đã bỏ qua bước gọi Fast LLM cục bộ và xuất trực tiếp JSON OpenAPI 3.1.0 đầy đủ (kèm <code>dimension_scores</code>, <code>evidence_spans</code> và <code>retrieved_precedents</code>) sang tầng điều phối <code>ORC-01</code> để Shared Agent của MFI-01 tổng hợp đa miền.
        </p>`;
      } else {
        stage2Title.textContent = "Nhịp 2: XAI Tầng 2 — Phiếu Thẩm định Rủi ro AI";
        genBadge.textContent = 'LLM_GROUNDED';
        genBadge.className = 'badge badge-blue';
        expBody.innerHTML = `
          <div class="report-grid">
            <div class="report-item">
              <h4>1. Nhận diện mô hình nghi vấn</h4>
              <p style="margin:0;">${escapeHtml(res.report.suspected_pattern)}</p>
            </div>
            <div class="report-item">
              <h4>2. Bằng chứng trích xuất trực tiếp</h4>
              <ul>${res.report.extracted_evidences.map(e => `<li>${escapeHtml(e)}</li>`).join('')}</ul>
            </div>
            <div class="report-item">
              <h4>3. Đối chiếu khuyến cáo &amp; Pháp lý</h4>
              <p style="margin:0;">${escapeHtml(res.report.regulatory_comparison)}</p>
            </div>
            <div class="report-item">
              <h4>4. Danh mục tự xác minh</h4>
              <ul>${res.report.verification_checklist.map(c => `<li>${escapeHtml(c)}</li>`).join('')}</ul>
            </div>
          </div>
        `;
      }

      const payload = {
        request_id: "req_20261211_demo",
        engine_version: "eng01-v3.0-hybrid",
        caller_mode: includeExp ? "kltn_workbench" : "mfi01_orc01",
        include_explanation: includeExp,
        latency_ms: {
          scoring_and_rag_ms: 142,
          llm_explanation_ms: runLlm ? 980 : 0,
          total_ms: runLlm ? 1122 : 142
        },
        scoring_result: {
          decision_status: res.status,
          calibrated_risk_score: res.score,
          heuristic_band_demo: res.ci, // Minh hoa demo; khong phai CI thong ke
          dimension_scores: res.dims
        },
        signal_attribution: {
          feature_contributions: res.weights,
          evidence_spans: res.spans
        },
        retrieved_precedents: res.precedent ? [res.precedent] : [],
        abstention_guidance: res.abstention_guidance,
        explanation_report: runLlm ? {
          generation_mode: "LLM_GROUNDED",
          ...res.report,
          disclaimer: "Kết quả phân tích nhằm hỗ trợ sàng lọc rủi ro tham khảo, không cấu thành kết luận pháp lý hoặc tư vấn đầu tư."
        } : null
      };
      document.getElementById('jsonOutput').textContent = JSON.stringify(payload, null, 2);
    }

    loadPreset('bo');
```
