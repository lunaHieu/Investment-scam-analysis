# Phụ lục dữ liệu nhúng — ENG01_05_UI_Workflow_v3.0

> Dữ liệu JSON, mã JavaScript và SVG trích nguyên từ tài liệu nguồn để tra cứu đầy đủ. Không được thực thi khi đọc/nhập tài liệu. Đây là mã prototype/hiển thị nguồn, không phải mã ứng dụng ENG01 đã triển khai.

[Nội dung Markdown](<ENG01_05_UI_Workflow_v3.0.md>)

## Sơ đồ SVG 1


```xml
<svg width="1060" height="310" viewbox="0 0 1060 310" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">&#13;
          <defs>&#13;
            <marker id="arr" viewbox="0 0 10 10" refx="8" refy="5" markerwidth="6" markerheight="6" orient="auto-start-reverse">&#13;
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4ed8"/>&#13;
            </marker>&#13;
          </defs>&#13;
&#13;
          <rect x="15" y="95" width="205" height="105" rx="8" fill="#ffffff" stroke="#1d4ed8" stroke-width="1.8"/>&#13;
          <text x="117" y="122" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0f172a">1. Nhập liệu / Chọn Mẫu</text>&#13;
          <text x="117" y="143" text-anchor="middle" font-size="10.5" fill="#475569">• Dán văn bản / URL</text>&#13;
          <text x="117" y="160" text-anchor="middle" font-size="10.5" fill="#475569">• Chọn 4 Sample Presets</text>&#13;
          <text x="117" y="177" text-anchor="middle" font-size="10.5" fill="#1d4ed8">• Bật/tắt cờ giải trình</text>&#13;
&#13;
          <line x1="220" y1="147" x2="265" y2="147" stroke="#1d4ed8" stroke-width="1.8" marker-end="url(#arr)"/>&#13;
&#13;
          <rect x="270" y="75" width="245" height="145" rx="8" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.8"/>&#13;
          <text x="392" y="102" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1e3a8a">2. Nhịp 1: XAI Tầng 1 &amp; Điểm</text>&#13;
          <text x="392" y="120" text-anchor="middle" font-size="11" font-weight="700" fill="#15803d">Độ trễ &lt; 300ms</text>&#13;
          <text x="392" y="142" text-anchor="middle" font-size="10.5" fill="#334155">• Xác suất hiệu chỉnh (%)</text>&#13;
          <text x="392" y="160" text-anchor="middle" font-size="10.5" fill="#334155">• Biểu đồ 4 trục tín hiệu</text>&#13;
          <text x="392" y="178" text-anchor="middle" font-size="10.5" fill="#334155">• Tô sáng từ khóa &amp; URL</text>&#13;
          <text x="392" y="196" text-anchor="middle" font-size="10.5" fill="#334155">• Danh sách Top-3 tiền lệ</text>&#13;
&#13;
          <line x1="515" y1="120" x2="575" y2="75" stroke="#1d4ed8" stroke-width="1.8" marker-end="url(#arr)"/>&#13;
          <line x1="515" y1="147" x2="575" y2="147" stroke="#1d4ed8" stroke-width="1.8" marker-end="url(#arr)"/>&#13;
          <line x1="515" y1="175" x2="575" y2="225" stroke="#1d4ed8" stroke-width="1.8" marker-end="url(#arr)"/>&#13;
&#13;
          <rect x="580" y="25" width="460" height="72" rx="8" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.6"/>&#13;
          <text x="600" y="49" font-size="12" font-weight="700" fill="#0f766e">Nhánh A: include_explanation = true (XAI Tầng 2 — Nhịp 2 ~1.0s)</text>&#13;
          <text x="600" y="70" font-size="10.5" fill="#334155">Hiển thị Phiếu Thẩm định Rủi ro 4 thẻ: Mô hình nghi vấn → Bằng chứng → Đối chiếu UBCKNN → Checklist.</text>&#13;
&#13;
          <rect x="580" y="112" width="460" height="72" rx="8" fill="#f1f5f9" stroke="#475569" stroke-width="1.6"/>&#13;
          <text x="600" y="136" font-size="12" font-weight="700" fill="#334155">Nhánh B: Trạng thái ABSTAINED (2-Gate Selective Prediction)</text>&#13;
          <text x="600" y="157" font-size="10.5" fill="#334155">Thay khung LLM bằng Thẻ Hướng dẫn Xác minh trung tính (lý do từ chối, tín hiệu thiếu &amp; câu hỏi cần hỏi).</text>&#13;
&#13;
          <rect x="580" y="199" width="460" height="72" rx="8" fill="#fffbeb" stroke="#d97706" stroke-width="1.6"/>&#13;
          <text x="600" y="223" font-size="12" font-weight="700" fill="#b45309">Nhánh C: include_explanation = false (Chế độ NCKH MFI-01 / Batch CSV)</text>&#13;
          <text x="600" y="244" font-size="10.5" fill="#334155">Bỏ qua thẻ LLM, xuất JSON OpenAPI 3.1.0 đầy đủ sang tầng điều phối ORC-01 hoặc xuất CSV.</text>&#13;
        </svg>
```
