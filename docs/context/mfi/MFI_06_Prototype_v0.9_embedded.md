# Phụ lục dữ liệu nhúng — MFI_06_Prototype_v0.9

> Dữ liệu JSON, mã JavaScript và SVG trích nguyên từ tài liệu nguồn để tra cứu đầy đủ. Không được thực thi khi đọc/nhập tài liệu. Đây là mã prototype/hiển thị nguồn, không phải mã ứng dụng ENG01 đã triển khai.

[Nội dung Markdown](<MFI_06_Prototype_v0.9.md>)

## script-1 (text/javascript)


```javascript

      "use strict";
      /* MFI UI/UX prototype. All analysis, extraction, chat and capture are local simulations.
   Real browser capabilities: user-selected file preview, in-memory edits, opt-in local
   storage, JSON import/export and media playback. No network requests are made. */
      const ICONS = {
        shield:
          '<path d="M12 3 4.5 6v5.5c0 4.2 3.1 7.5 7.5 9.5 4.4-2 7.5-5.3 7.5-9.5V6L12 3Z"/><path d="m8.7 11.8 2.2 2.2 4.4-4.5"/>',
        plus: '<path d="M12 5v14M5 12h14"/>',
        chat: '<path d="M20 11.5a8 8 0 0 1-8 8H4l1.7-4A8 8 0 1 1 20 11.5Z"/><path d="M8 10h8M8 14h5"/>',
        archive:
          '<rect x="4" y="4" width="16" height="4" rx="1"/><path d="M6 8v12h12V8M10 12h4"/>',
        book: '<path d="M12 5v15M3 5c3-1 6-1 9 1 3-2 6-2 9-1v14c-3-1-6-1-9 1-3-2-6-2-9-1V5Z"/>',
        lock: '<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3M12 14v3"/>',
        flask:
          '<path d="M9 3h6M10 3v6L4 19c-.6 1 .2 2 1.5 2h13c1.3 0 2.1-1 1.5-2L14 9V3M8 14h8"/>',
        link: '<path d="m10 14 4-4M9 16l-2 2a4 4 0 0 1-6-6l4-4a4 4 0 0 1 6 0M15 8l2-2a4 4 0 0 1 6 6l-4 4a4 4 0 0 1-6 0" transform="translate(0 0) scale(.92)"/>',
        text: '<path d="M4 5h16M12 5v15M8 20h8"/>',
        image:
          '<rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8" cy="8" r="1.5"/><path d="m3 17 6-6 4 4 3-3 5 5"/>',
        audio: '<path d="M4 10v4M8 6v12M12 3v18M16 7v10M20 10v4"/>',
        video:
          '<rect x="3" y="5" width="13" height="14" rx="2"/><path d="m16 10 5-3v10l-5-3"/>',
        file: '<path d="M14 3H5v18h14V8l-5-5Z"/><path d="M14 3v5h5M8 12h8M8 16h6"/>',
        code: '<path d="m8 6-6 6 6 6m8-12 6 6-6 6M14 3l-4 18"/>',
        send: '<path d="m4 4 17 8-17 8 3-8-3-8ZM7 12h14"/>',
        arrow: '<path d="M5 12h14m-5-5 5 5-5 5"/>',
        back: '<path d="M19 12H5m5-5-5 5 5 5"/>',
        sparkle:
          '<path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5L12 3Z"/><path d="m20 2 .5 1.5L22 4l-1.5.5L20 6l-.5-1.5L18 4l1.5-.5L20 2Z"/>',
        check: '<path d="m5 12 4 4L19 6"/>',
        x: '<path d="m6 6 12 12M18 6 6 18"/>',
        more: '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
        menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
        search: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
        upload: '<path d="M12 16V3m-5 5 5-5 5 5M4 15v6h16v-6"/>',
        download: '<path d="M12 3v13m-5-5 5 5 5-5M4 17v4h16v-4"/>',
        trash: '<path d="M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7M14 10v7"/>',
        edit: '<path d="m15 4 5 5M4 20l5-1L21 7l-4-4L5 15l-1 5Z"/>',
        clock: '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
        alert: '<path d="m12 3 10 18H2L12 3ZM12 9v5M12 17v.5"/>',
        info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7v.5"/>',
        refresh:
          '<path d="M20 6v5h-5M4 18v-5h5"/><path d="M5.5 8a7 7 0 0 1 12-3L20 8M4 16l2.5 3a7 7 0 0 0 12-3"/>',
        stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
        eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
        compare: '<path d="M12 3v18M3 5h7v14H3zM14 5h7v14h-7"/>',
        copy: '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V3H3v13h5"/>',
        chevron: '<path d="m6 9 6 6 6-6"/>',
        external: '<path d="M14 3h7v7M21 3 10 14M10 3H3v18h18v-7"/>',
        list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.1M3 12h.1M3 18h.1"/>',
        flag: '<path d="M5 22V3c5-4 9 4 14 0v11c-5 4-9-4-14 0"/>',
        mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 6 9 7 9-7"/>',
      };
      const icon = (name, cls = "") =>
        `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ICONS.file}</svg>`;
      const esc = (v) =>
        String(v ?? "").replace(
          /[&<>"']/g,
          (c) =>
            ({
              "&": "&amp;",
              "<": "&lt;",
              ">": "&gt;",
              '"': "&quot;",
              "'": "&#39;",
            })[c],
        );
      const $ = (id) => document.getElementById(id);
      const uid = (p) => p + "-" + Date.now().toString(36) + "-" + ++sequence;
      let sequence = 0;
      const STORAGE_KEY = "mfi.uiux.prototype.cases.v1";
      const SCENARIOS = {
        normal: [
          "Phân tích nhiều nguồn",
          "Có kết quả sớm, cảnh báo và câu hỏi kiểm chứng.",
        ],
        phishing: [
          "Đường link đáng ngờ",
          "Kết quả URL; chưa kiểm tra nội dung trang.",
        ],
        low: [
          "Ít dấu hiệu trong dữ liệu mẫu",
          "Không gọi là an toàn tuyệt đối.",
        ],
        insufficient: [
          "Chưa đủ căn cứ",
          "Đã xử lý nhưng không có điểm thay thế.",
        ],
        degraded: [
          "Phân tích có giới hạn",
          "Video chỉ đánh giá hình; thiếu âm thanh.",
        ],
        partialerror: [
          "Một phần phân tích thất bại",
          "Giữ kết quả dùng được, cho thử lại.",
        ],
        unavailable: [
          "Nguồn chưa được hỗ trợ",
          "Không có mô hình phù hợp trong tình huống mẫu; không tạo điểm thay thế.",
        ],
        allerror: [
          "Lỗi toàn bộ tác vụ",
          "Không tạo nhãn rủi ro từ lỗi kỹ thuật.",
        ],
        extraction: [
          "Không trích xuất được",
          "Sửa/nhập thủ công hoặc chỉ dùng media gốc.",
        ],
        long: [
          "Phân tích kéo dài",
          "Giữ phần đang chờ; thử tiếp tục hoặc dừng.",
        ],
        offline: [
          "Mất kết nối khi theo dõi",
          "Đọc bản cuối; nối lại cùng lần phân tích.",
        ],
        unknown: [
          "Chưa rõ đã nhận yêu cầu",
          "Đối soát; không tự tạo tác vụ trùng.",
        ],
        cancelerror: [
          "Chưa dừng được xử lý",
          "Giữ trạng thái thật; có ngừng theo dõi.",
        ],
        assistantError: ["Trợ lý tạm lỗi", "Kết quả phân tích vẫn xem được."],
        storageError: [
          "Không lưu được trên thiết bị",
          "Giữ phiên; cho xuất riêng, không báo lưu giả.",
        ],
        expired: [
          "Lần phân tích hết hạn",
          "Không cập nhật tiếp; phần đã nhận còn đọc được.",
        ],
        conflict: [
          "Các nguồn chưa thống nhất",
          "Lời khai và dấu hiệu được giữ riêng.",
        ],
      };
      const KIND = {
        text: ["text", "Văn bản"],
        url: ["link", "Đường link"],
        image: ["image", "Hình ảnh"],
        audio: ["audio", "Âm thanh"],
        video: ["video", "Video"],
        html: ["code", "HTML tĩnh"],
      };
      const SOURCES = {
        norton: {
          title: "Norton · Hướng dẫn nhận biết scam",
          url: "https://support.norton.com/sp/en/us/home/current/solutions/v20230717145233467",
        },
        ftc: {
          title: "FTC · Hướng dẫn khi đã gặp scam",
          url: "https://consumer.ftc.gov/articles/what-do-if-you-were-scammed",
        },
      };
      const SAMPLE_TEXT =
        "Nhóm tư vấn cam kết lợi nhuận cố định, bảo toàn vốn 100%. Bạn cần chuyển tiền vào tài khoản cá nhân để giữ suất và được yêu cầu cài ứng dụng ngoài kho chính thức. Hãy hoàn tất trong hôm nay.";
      const SAMPLE_URL = "https://taikhoan-example.invalid/xac-minh";
      const SAMPLE_HTML =
        '<!doctype html>\n<html>\n<head><title>Xác minh tài khoản — mẫu</title></head>\n<body>\n  <h1>Yêu cầu xác minh ngay</h1>\n  <form action="https://example.invalid/collect">\n    <input name="password" type="password">\n    <button>Xác nhận</button>\n  </form>\n</body>\n</html>';
      let sessions = [],
        currentId = "",
        view = "check",
        panel = null,
        menuOpen = false,
        mobileNav = false;
      let savedRecords = [],
        storageProblem = "",
        activeSaved = null,
        historyQuery = "",
        historyFilter = "all",
        guideQuery = "",
        guideTopic = "",
        compareLeft = "",
        compareRight = "";
      let previewRecord = null;
      let modalSubmit = null,
        modalFocus = null,
        toastTimer,
        replyTimers = new Map(),
        runTimers = new Map(),
        panelSignature = "",
        hasNewUpdate = false,
        research = {
          stage: "setup",
          condition: "B",
          choice: "",
          probe: "",
          records: [],
        };
      function baseCreateSession() {
        if ($("composer-input")) $("composer-input").value = "";
        const s = {
          id: uid("session"),
          title: "Phiên kiểm tra mới",
          evidence: [],
          messages: [],
          runs: [],
          composer: "",
          draftVersion: 0,
          questions: {},
          actions: {},
          scenario: "normal",
          activeRun: "",
          assistantBusy: false,
          following: true,
          savedId: null,
          chatOpen: false,
          inputMode: "draft",
        };
        sessions.push(s);
        currentId = s.id;
        return s;
      }
      function current() {
        return sessions.find((s) => s.id === currentId) || createSession();
      }
      function runById(id, s = current()) {
        return s.runs.find((r) => r.id === id);
      }
      function selectedRun(s = current()) {
        return runById(s.activeRun, s) || s.runs.at(-1);
      }
      function itemById(id, runId, s = current()) {
        return (runId ? runById(runId, s)?.items : s.evidence)?.find(
          (e) => e.id === id,
        );
      }
      function isActive(r) {
        return (
          r &&
          [
            "submitting",
            "reconciling",
            "running",
            "partial",
            "cancel_requested",
          ].includes(r.status)
        );
      }
      function bytes(n) {
        return n >= 1048576
          ? (n / 1048576).toFixed(1) + " MB"
          : Math.ceil(n / 1024) + " KB";
      }
      function say(text) {
        $("live").textContent = "";
        requestAnimationFrame(() => ($("live").textContent = text));
      }
      function toast(text) {
        $("toast").textContent = text;
        $("toast").hidden = false;
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => ($("toast").hidden = true), 5000);
      }
      function badge(text, kind = "") {
        return `<span class="badge ${kind}">${esc(text)}</span>`;
      }
      function btn(label, action, attrs = "", cls = "") {
        return `<button type="button" class="btn ${cls}" data-action="${action}" ${attrs}>${label}</button>`;
      }
      function iconBtn(name, label, action, attrs = "") {
        return `<button type="button" class="icon-btn" aria-label="${esc(label)}" title="${esc(label)}" data-action="${action}" ${attrs}>${icon(name)}</button>`;
      }

      function persistComposer() {
        const el = $("composer-input");
        if (el && view === "check") current().composer = el.value;
      }
      function baseSetView(next) {
        if (
          view === "research" &&
          next !== "research" &&
          ["decision", "probe"].includes(research.stage)
        ) {
          research.records.push({
            prototype: true,
            condition: research.condition,
            interrupted: true,
            completed_stage: research.stage,
            choice: research.stage === "probe" ? research.choice : null,
            graded: false,
          });
          research.stage = "interrupted";
        }
        persistComposer();
        view = next;
        panel = null;
        menuOpen = false;
        panelSignature = "";
        mobileNav = false;
        render();
        $("stage").scrollTop = 0;
      }
      function addMessage(role, text, extra = {}, s = current()) {
        s.messages.push({ id: uid("msg"), role, text, ...extra });
      }
      function baseSnapshotItem(e) {
        return {
          ...e,
          origins: [...(e.origins || [])],
          extraction: e.extraction ? { ...e.extraction } : null,
        };
      }
      let panelReturnFocus = null;

      function baseClosePanel() {
        panel = null;
        panelSignature = "";
        $("inspector").hidden = true;
        document.body.classList.remove("panel-focused");
        $("composer-wrap").inert = false;
        $("stage").inert = false;
        panelReturnFocus?.focus?.({ preventScroll: true });
      }
      function readSaved() {
        try {
          const raw = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
          savedRecords = Array.isArray(raw) ? raw.map(safeRecord) : [];
        } catch (e) {
          storageProblem =
            "Không thể đọc kho lưu trên thiết bị này. Bạn vẫn dùng được phiên tạm và xuất tệp riêng.";
          savedRecords = [];
        }
      }
      function validRecord(r) {
        return (
          r &&
          r.format === "MFI_DEMO_CASE" &&
          r.version === 1 &&
          typeof r.id === "string" &&
          typeof r.title === "string" &&
          Array.isArray(r.runs) &&
          Array.isArray(r.evidence) &&
          Array.isArray(r.messages)
        );
      }
      function writeSaved(next) {
        if (current().scenario === "storageError" && !current().storageFailed) {
          current().storageFailed = true;
          throw new Error(
            "Lỗi lưu giả lập lần đầu. Hãy thử lại hoặc xuất riêng.",
          );
        }
        localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
        savedRecords = next;
      }
      function download(name, data, type = "application/json") {
        const url = URL.createObjectURL(new Blob([data], { type }));
        const a = document.createElement("a");
        a.href = url;
        a.download = name;
        document.body.append(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 2000);
      }
      function dialog(title, body, options = {}) {
        modalFocus = document.activeElement;
        modalSubmit = options.onSubmit || null;
        $("modal").innerHTML =
          `<form id="modal-form" novalidate><div class="modal-head"><h2 id="modal-title">${esc(title)}</h2>${iconBtn("x", "Đóng", "close-modal")}</div><div class="modal-content">${body}<div id="form-error" class="form-error" role="alert"></div></div><div class="modal-footer">${btn(options.cancelText || "Quay lại", "close-modal")}${options.submitText ? `<button type="submit" class="btn ${options.danger ? "danger" : "primary"}" id="modal-submit">${esc(options.submitText)}</button>` : ""}</div></form>`;
        if (!$("modal").open) $("modal").showModal();
        setTimeout(() => {
          $("modal")
            .querySelector(
              "input:not([type=checkbox]):not([type=radio]),textarea,select,button[type=submit]",
            )
            ?.focus();
        }, 40);
      }
      function closeDialog() {
        if ($("modal").open) $("modal").close();
        modalSubmit = null;
        modalFocus?.focus?.();
      }
      function formError(text) {
        $("form-error").textContent = text;
      }
      function confirmAction(title, text, label, onConfirm) {
        dialog(title, `<p>${esc(text)}</p>`, {
          submitText: label,
          danger: /Xóa/.test(label),
          onSubmit: () => {
            closeDialog();
            onConfirm();
          },
        });
      }
      function titleSession(s, name) {
        if (s.title === "Phiên kiểm tra mới") {
          s.title = String(name || "Tình huống cần kiểm tra").slice(0, 52);
        }
      }
      // The prototype uses explicit fixtures for model results. Topic hints never become facts.
      const AGENT_QUESTIONS = [
        {
          id: "Q01",
          fact: "credentials",
          text: "Họ có yêu cầu bạn cung cấp OTP, mật khẩu hoặc mã xác thực không?",
          purpose:
            "Làm rõ yêu cầu thông tin xác thực; bạn không cần nhập mã hoặc mật khẩu.",
          topics: ["login"],
        },
        {
          id: "Q02",
          fact: "remote",
          text: "Họ có yêu cầu quyền xem hoặc điều khiển thiết bị của bạn từ xa không?",
          purpose:
            "Thông tin này giúp chọn bước kiểm chứng quyền truy cập thiết bị.",
          topics: ["support"],
        },
        {
          id: "Q03",
          fact: "sideload",
          text: "Họ có yêu cầu cài ứng dụng từ ngoài kho ứng dụng chính thức không?",
          purpose:
            "Làm rõ nguồn cài đặt, không yêu cầu bạn tải hay mở ứng dụng.",
          topics: ["install"],
        },
        {
          id: "Q04",
          fact: "payment",
          text: "Trong tình huống này, họ có yêu cầu bạn chuyển hoặc nạp tiền không?",
          purpose: "Làm rõ một điều kiện của lời mời đầu tư hoặc nhận tiền.",
          topics: ["investment", "task", "money"],
        },
        {
          id: "Q05",
          fact: "guarantee",
          text: "Họ có cam kết chắc chắn lợi nhuận, bảo toàn vốn hoặc bao lỗ không?",
          purpose: "Phân biệt lời giới thiệu chung với một cam kết cụ thể.",
          topics: ["investment"],
        },
        {
          id: "Q06",
          fact: "unlock",
          text: "Họ có yêu cầu nạp thêm tiền hoặc trả phí để nhận hoa hồng hay rút tiền không?",
          purpose: "Làm rõ việc nạp tiền có phải điều kiện để được nhận tiền.",
          topics: ["task"],
        },
        {
          id: "Q07",
          fact: "pressure",
          text: "Họ có thúc ép hoặc đe dọa để bạn làm ngay không?",
          purpose:
            "Làm rõ dấu hiệu thúc ép trong hoàn cảnh đang được kiểm chứng.",
          topics: ["pressure"],
        },
        {
          id: "Q08",
          fact: "secrecy",
          text: "Họ có yêu cầu bạn giữ bí mật, không trao đổi với người khác không?",
          purpose: "Phân biệt trao đổi riêng với yêu cầu giữ bí mật.",
          topics: ["secrecy"],
        },
        {
          id: "Q09",
          fact: "identity",
          text: "Bạn đã đối chiếu danh tính hoặc nguồn gửi qua một kênh độc lập mà bạn biết trước chưa?",
          purpose: "Làm rõ nguồn gửi vì đã có yêu cầu tiền hoặc cài ứng dụng.",
          inverse: true,
        },
        {
          id: "Q10",
          fact: "acted",
          text: "Bạn đã cung cấp thông tin, cấp quyền hoặc làm theo yêu cầu này chưa?",
          purpose: "Chọn hướng dẫn phù hợp trước hoặc sau khi bạn đã làm theo.",
          topics: ["help"],
        },
      ];
      const AGENT_RULES = [
        {
          id: "MR01",
          facts: ["credentials"],
          level: "high",
          reason: "Có yêu cầu cung cấp thông tin xác thực.",
          action: "account",
        },
        {
          id: "MR02",
          facts: ["remote"],
          level: "high",
          reason: "Có yêu cầu quyền truy cập hoặc điều khiển thiết bị.",
          action: "device",
        },
        {
          id: "MR03",
          facts: ["sideload", "identity"],
          level: "high",
          reason: "Yêu cầu cài ứng dụng ngoài kho từ nguồn chưa xác minh.",
          action: "app",
        },
        {
          id: "MR04",
          facts: ["guarantee", "payment"],
          level: "high",
          reason: "Cam kết chắc chắn đi cùng yêu cầu chuyển hoặc nạp tiền.",
          action: "investment",
        },
        {
          id: "MR05",
          facts: ["unlock", "payment"],
          level: "high",
          reason: "Nạp tiền/phí là điều kiện để được nhận hoặc rút tiền.",
          action: "payment",
        },
        {
          id: "MR06",
          facts: ["pressure", "secrecy", "identity"],
          level: "medium",
          reason: "Thúc ép và giữ bí mật từ nguồn chưa được xác minh.",
          action: "sender",
        },
        {
          id: "MR07",
          facts: ["payment", "identity"],
          level: "medium",
          reason: "Yêu cầu tiền từ nguồn chưa được xác minh độc lập.",
          action: "sender",
        },
      ];
      const AGENT_EXAMPLES = {
        immediate: {
          title: "Cảnh báo ngay · không hỏi",
          desc: "Yêu cầu OTP đã có rõ trong nguồn mẫu.",
          text: "Người tự xưng là hỗ trợ tài khoản nhắn: “Hãy gửi mã OTP để tôi xác minh tài khoản cho bạn.”",
          facts: { credentials: true },
          topics: ["login"],
          models: { text: "medium" },
        },
        one: {
          title: "Cần một thông tin",
          desc: "Đã biết cài ngoài kho; chưa biết nguồn gửi đã được xác minh chưa.",
          text: "Tôi được hướng dẫn cài một ứng dụng bằng tệp bên ngoài kho chính thức. Tôi chưa cung cấp thông tin về việc đối chiếu nguồn gửi.",
          facts: { sideload: true },
          topics: ["install"],
          models: { text: "medium" },
        },
        two: {
          title: "Có thể cần hai thông tin",
          desc: "Lời mời đầu tư còn thiếu cam kết và yêu cầu tiền.",
          text: "Một nhóm tư vấn mời tôi tìm hiểu cơ hội đầu tư. Nội dung mẫu này chưa cho biết họ có cam kết chắc chắn hay có yêu cầu chuyển tiền không.",
          facts: {},
          topics: ["investment"],
          models: { text: null },
        },
        remote: {
          title: "Hỗ trợ thiết bị",
          desc: "Chỉ hỏi về quyền truy cập, không hỏi tài chính.",
          text: "Một người liên hệ đề nghị hỗ trợ thiết bị của tôi. Tôi chưa rõ họ muốn được cấp quyền gì.",
          facts: {},
          topics: ["support"],
          models: { text: null },
        },
        low: {
          title: "Ít dấu hiệu · không hỏi",
          desc: "Ca mẫu không có dữ kiện cần kiểm chứng thêm.",
          text: "Thông báo lịch sinh hoạt câu lạc bộ. Không có lời mời đầu tư hoặc yêu cầu thao tác tài khoản trong ca mẫu này.",
          facts: {},
          topics: [],
          models: { text: "low" },
        },
        audio: {
          title: "Audio thiếu căn cứ",
          desc: "Không đưa câu hỏi chuyển tiền vào một ca chỉ có âm thanh.",
          media: "audio",
          facts: {},
          topics: [],
          models: { audio: null },
        },
        conflict: {
          title: "Nguồn thông tin mâu thuẫn",
          desc: "Chỉ làm rõ dữ kiện về nguồn gửi đang chưa thống nhất.",
          text: "Có hướng dẫn cài ứng dụng ngoài kho. Hai lời kể mẫu không thống nhất về việc nguồn gửi đã được đối chiếu độc lập hay chưa.",
          facts: { sideload: true, identity: null },
          conflicts: ["identity"],
          topics: ["install"],
          models: { text: "medium" },
        },
        help: {
          title: "Hỏi để chọn hướng dẫn",
          desc: "Đã có cảnh báo; câu trả lời chỉ chọn bước trước/sau sự cố.",
          text: "Ca mẫu đã có yêu cầu OTP. Người dùng muốn chọn hướng dẫn nhưng chưa nói đã làm theo hay chưa.",
          facts: { credentials: true },
          topics: ["login", "help"],
          models: { text: "medium" },
        },
      };
      const RISK_ORDER = { none: 0, low: 1, medium: 2, high: 3 };
      const riskMax = (...xs) =>
        xs
          .filter(Boolean)
          .reduce((a, b) => (RISK_ORDER[b] > RISK_ORDER[a] ? b : a), "none");
      const riskText = (l) =>
        ({
          none: "Chưa đủ căn cứ",
          low: "Ít dấu hiệu",
          medium: "Cần kiểm chứng",
          high: "Cảnh báo cao",
        })[l || "none"];
      function ruleResults(facts) {
        return AGENT_RULES.map((rule) => {
          const vals = rule.facts.map((f) => facts[f]?.value ?? null);
          return {
            ...rule,
            status: vals.includes(false)
              ? "NOT_MATCHED"
              : vals.every((v) => v === true)
                ? "MATCHED"
                : "UNKNOWN",
          };
        });
      }
      function rulesPriority(facts) {
        return riskMax(
          ...ruleResults(facts)
            .filter((r) => r.status === "MATCHED")
            .map((r) => r.level),
        );
      }
      function modelPriority(r) {
        return riskMax(
          ...r.jobs
            .filter((j) => ["done", "degraded"].includes(j.status))
            .map((j) => j.level),
        );
      }
      function topicHints(text) {
        const t = text.toLowerCase(),
          topics = [];
        for (const [key, re] of Object.entries({
          investment: /đầu tư|lợi nhuận|bao lỗ|bảo toàn vốn/,
          task: /hoa hồng|nhiệm vụ|rút tiền|phí nhận việc/,
          money: /chuyển tiền|nạp tiền|thanh toán/,
          install: /cài (ứng dụng|app)|tệp cài/,
          support: /hỗ trợ thiết bị|điều khiển|chia sẻ màn hình/,
          login: /đăng nhập|xác thực|otp|mật khẩu/,
          pressure: /thúc ép|đe dọa/,
          secrecy: /giữ bí mật/,
        })) {
          if (re.test(t)) topics.push(key);
        }
        return topics;
      }
      function baseSeedAgent(r) {
        const fixtureItem = r.items.find(
          (e) =>
            e.agentFixture &&
            AGENT_EXAMPLES[e.agentFixture] &&
            (e.content === AGENT_EXAMPLES[e.agentFixture].text ||
              AGENT_EXAMPLES[e.agentFixture].media === e.kind),
        );
        let profile = fixtureItem
          ? AGENT_EXAMPLES[fixtureItem.agentFixture]
          : null;
        const exactSample = r.items.find(
          (e) =>
            e.demo &&
            (e.content === SAMPLE_TEXT ||
              (e.extraction?.applied &&
                (e.extraction.selectedText ?? e.extraction.text) ===
                  SAMPLE_TEXT)),
        );
        if (!profile && exactSample)
          profile = {
            facts: { guarantee: true, payment: true, sideload: true },
            topics: ["investment", "install", "money"],
            models: {
              text: "medium",
              url: "medium",
              audio: "medium",
              video: "medium",
              html: "medium",
            },
          };
        const facts = {};
        for (const [key, value] of Object.entries(profile?.facts || {}))
          facts[key] = {
            value,
            provenance: "DEMO_SOURCE",
            sourceId: (fixtureItem || exactSample).id,
            conflicted: profile?.conflicts?.includes(key) || false,
          };
        const text = r.items
          .map((e) =>
            ["text", "html"].includes(e.kind)
              ? e.content
              : e.extraction?.applied
                ? (e.extraction.selectedText ?? e.extraction.text)
                : "",
          )
          .join("\n");
        const topics = profile ? [...profile.topics] : topicHints(text);
        r.agent = {
          facts,
          topics,
          asked: [],
          answers: [],
          state: "pending",
          current: null,
          selection: null,
          baseline: null,
          priority: rulesPriority(facts),
          gate: null,
          termination: null,
          changes: [],
          fixtureModels: profile?.models || {},
          fixture: !!profile,
          revision: 0,
          incidentAction: null,
        };
        r.initialRulePriority = rulesPriority(facts);
      }
      function eligibleQuestion(q, a, facts = a.facts, asked = a.asked) {
        if (
          asked.includes(q.id) ||
          facts[q.fact]?.value === true ||
          facts[q.fact]?.value === false
        )
          return false;
        if (q.id === "Q09")
          return (
            facts.sideload?.value === true || facts.payment?.value === true
          );
        if (q.id === "Q07")
          return a.topics.includes("pressure") || facts.secrecy?.value === true;
        if (q.id === "Q08")
          return a.topics.includes("secrecy") || facts.pressure?.value === true;
        return q.topics?.some((t) => a.topics.includes(t)) || false;
      }
      function decisionSignature(a, facts) {
        const matched = ruleResults(facts).filter(
            (x) => x.status === "MATCHED",
          ),
          p = riskMax(a.baseline, rulesPriority(facts));
        const high = matched.find((x) => x.level === "high");
        const action =
          high?.action ||
          (matched.length
            ? "sender"
            : p === "none"
              ? "add-source"
              : "verify-source");
        return (
          p +
          "|" +
          action +
          (a.topics.includes("help")
            ? "|" +
              (facts.acted?.value === true
                ? "after"
                : facts.acted?.value === false
                  ? "before"
                  : "unknown")
            : "")
        );
      }
      // Bounded look-ahead: a first answer may unlock a useful second question within the two-question budget.
      function reachableDecisions(a, facts, asked, remaining) {
        const set = new Set([decisionSignature(a, facts)]);
        if (!remaining) return set;
        if (
          riskMax(a.baseline, rulesPriority(facts)) === "high" &&
          !a.topics.includes("help")
        )
          return set;
        for (const q of AGENT_QUESTIONS.filter((q) =>
          eligibleQuestion(q, a, facts, asked),
        )) {
          for (const value of [true, false]) {
            const next = { ...facts, [q.fact]: { value } };
            for (const sig of reachableDecisions(
              a,
              next,
              [...asked, q.id],
              remaining - 1,
            ))
              set.add(sig);
          }
        }
        return set;
      }
      function chooseQuestion(a) {
        if (a.asked.length >= 2) return null;
        if (
          riskMax(a.baseline, rulesPriority(a.facts)) === "high" &&
          !a.topics.includes("help")
        )
          return null;
        const candidates = AGENT_QUESTIONS.filter((q) =>
          eligibleQuestion(q, a),
        );
        const useful = candidates.filter((q) => {
          const yes = reachableDecisions(
              a,
              { ...a.facts, [q.fact]: { value: true } },
              [...a.asked, q.id],
              1 - a.asked.length,
            ),
            no = reachableDecisions(
              a,
              { ...a.facts, [q.fact]: { value: false } },
              [...a.asked, q.id],
              1 - a.asked.length,
            );
          return (
            [...yes].some((x) => !no.has(x)) || [...no].some((x) => !yes.has(x))
          );
        });
        const score = (q) =>
          (q.id === "Q10" && a.topics.includes("help") ? 100 : 0) +
          (q.id === "Q09" ? 80 : 0) +
          (q.id === "Q05" && a.topics.includes("investment") ? 70 : 0) +
          (q.id === "Q06" && a.topics.includes("task") ? 70 : 0) +
          AGENT_RULES.filter(
            (r) => r.facts.includes(q.fact) && r.level === "high",
          ).length *
            10;
        return (
          useful.sort(
            (a, b) => score(b) - score(a) || a.id.localeCompare(b.id),
          )[0] || null
        );
      }
      function finishAgent(r, termination) {
        const a = r.agent;
        a.priority = riskMax(a.baseline, rulesPriority(a.facts));
        a.state = "ended";
        a.current = null;
        a.selection = null;
        a.termination = termination;
        a.revision++;
      }
      function baseRouteAgent(r) {
        if (!r.agent) seedAgent(r);
        const a = r.agent;
        a.baseline = riskMax(r.initialRulePriority, modelPriority(r));
        a.priority = riskMax(a.baseline, rulesPriority(a.facts));
        const technical =
          r.initialRulePriority === "none" &&
          r.jobs.length &&
          r.jobs.every((j) => ["error", "unavailable"].includes(j.status));
        if (technical) {
          a.gate = "UNABLE_TO_ASSESS";
          finishAgent(r, "DEPENDENCY_FAILURE");
          return;
        }
        const q = chooseQuestion(a);
        if (q) {
          a.gate = "VERIFY";
          a.state = "ready";
          a.current = null;
          return;
        }
        a.gate =
          a.priority === "none"
            ? "UNABLE_TO_ASSESS"
            : a.priority === "high"
              ? "EXPLAIN_ONLY"
              : "SKIP";
        finishAgent(
          r,
          a.priority === "high" ? "SAFETY_INDICATOR" : "NO_USEFUL_QUESTION",
        );
      }
      function baseIssueQuestion(r) {
        const a = r?.agent;
        if (
          !a ||
          !["ready", "continue"].includes(a.state) ||
          isActive(r) ||
          r.status !== "completed"
        )
          return;
        const q = chooseQuestion(a);
        if (!q) {
          finishAgent(
            r,
            a.asked.length >= 2 ? "QUESTION_LIMIT" : "NO_USEFUL_QUESTION",
          );
          render();
          return;
        }
        a.asked.push(q.id);
        a.current = q.id;
        a.selection = null;
        a.state = "asking";
        a.revision++;
        render();
        requestAnimationFrame(() =>
          $("verification-title")?.focus({ preventScroll: true }),
        );
      }
      function baseSubmitAgentAnswer(runId) {
        const s = current(),
          r = runById(runId),
          a = r?.agent,
          q = AGENT_QUESTIONS.find((q) => q.id === a?.current);
        if (
          !a ||
          !q ||
          a.state !== "asking" ||
          !["yes", "no", "unknown", "skip"].includes(a.selection) ||
          r.status !== "completed"
        )
          return;
        const answer = a.selection,
          rev = ++a.revision;
        a.state = "evaluating";
        render();
        setTimeout(() => {
          if (
            a.revision !== rev ||
            a.state !== "evaluating" ||
            !sessions.includes(s)
          )
            return;
          const value =
            answer === "yes"
              ? !q.inverse
              : answer === "no"
                ? !!q.inverse
                : null;
          a.facts[q.fact] = {
            value,
            provenance: "SELF_DECLARED",
            questionId: q.id,
          };
          a.answers.push({ questionId: q.id, answer, value });
          a.current = null;
          a.selection = null;
          a.priority = riskMax(a.baseline, rulesPriority(a.facts));
          a.lastUpdate =
            value === null
              ? "Bạn chưa xác định thông tin này. Hệ thống giữ là chưa biết và không hỏi lại câu vừa bỏ qua."
              : q.id === "Q10"
                ? "Đã chọn hướng dẫn " +
                  (value
                    ? "sau khi bạn đã làm theo yêu cầu."
                    : "trước khi bạn làm theo yêu cầu.")
                : "Đã bổ sung lời bạn cung cấp; thông tin này chưa được xác minh độc lập.";
          if (a.priority !== a.baseline && a.priority === "high")
            a.lastUpdate +=
              " Cảnh báo chung được nâng theo luật; điểm mô hình không đổi.";
          if (a.asked.length >= 2) finishAgent(r, "QUESTION_LIMIT");
          else if (a.priority === "high" && !a.topics.includes("help"))
            finishAgent(r, "SAFETY_INDICATOR");
          else if (chooseQuestion(a)) a.state = "continue";
          else finishAgent(r, "NO_USEFUL_QUESTION");
          if (s.id === currentId) {
            render();
            say(
              a.state === "ended"
                ? "Đã kết thúc kiểm chứng. Có kết quả cập nhật."
                : "Đã cập nhật. Bạn có thể tiếp tục với một câu còn hữu ích.",
            );
          }
        }, 600);
      }
      function endAgent(runId) {
        const r = runById(runId);
        if (
          !r?.agent ||
          isActive(r) ||
          !["ready", "asking", "evaluating", "continue"].includes(r.agent.state)
        )
          return;
        finishAgent(r, "USER_ENDED");
        render();
        say("Đã kết thúc kiểm chứng; phần chưa biết được giữ nguyên.");
      }
      function agentQuestionHTML(r) {
        const a = r.agent,
          q = AGENT_QUESTIONS.find((q) => q.id === a.current),
          busy = a.state === "evaluating";
        if (busy)
          return `<div class="verification-card"><div class="section-label">Đang cập nhật dữ kiện</div><h3>Đánh giá lại điều vừa bổ sung</h3><p>Kiểm tra luật và điều kiện dừng trước khi quyết định có hỏi tiếp.</p><button class="btn primary" disabled><span class="spinner"></span> Đang cập nhật…</button></div>`;
        if (!q) return "";
        return `<div class="verification-card" data-question="${q.id}"><div class="section-label">Kiểm chứng · câu ${a.asked.length} / tối đa 2</div><h3 id="verification-title" tabindex="-1">${esc(q.text)}</h3><p>${esc(q.purpose)}</p>${a.facts[q.fact]?.conflicted ? '<div class="inline-info amber">Hai nguồn mẫu chưa thống nhất về thông tin này. Câu trả lời của bạn được giữ là lời tự khai.</div>' : ""}<fieldset class="verification-options"><legend class="sr-only">Chọn câu trả lời</legend>${[
          ["yes", "Có"],
          ["no", "Không"],
          ["unknown", "Không chắc"],
          ["skip", "Bỏ qua câu này"],
        ]
          .map(
            ([v, label]) =>
              `<label class="${a.selection === v ? "selected" : ""}"><input type="radio" name="agent-answer" value="${v}" data-agent-answer="${r.id}" ${a.selection === v ? "checked" : ""}>${label}</label>`,
          )
          .join(
            "",
          )}</fieldset><div class="verification-footer">${btn("Xác nhận câu trả lời", "agent-submit", `data-run="${r.id}" ${!a.selection ? "disabled" : ""}`, "primary")}${btn("Kết thúc kiểm chứng", "agent-end", `data-run="${r.id}"`, "ghost small")}</div><p class="fine-print">Không cần nhập dữ liệu riêng tư. Bỏ qua giữ là chưa biết; điểm từng mô hình được giữ nguyên.</p></div>`;
      }
      function agentOutcome(r) {
        const a = r.agent,
          active = isActive(r),
          good = r.jobs.filter((j) => ["done", "degraded"].includes(j.status));
        const p = active
          ? riskMax(r.initialRulePriority, modelPriority(r))
          : a?.priority || modelPriority(r);
        if (active) {
          return {
            label:
              r.status === "reconciling"
                ? "Chờ đối soát"
                : r.status === "cancel_requested"
                  ? "Chờ xác nhận dừng"
                  : good.length
                    ? "Kết quả một phần"
                    : "Đang xử lý",
            color: p === "high" ? "red" : "",
            title:
              p === "high"
                ? "Có dấu hiệu cần lưu ý ngay"
                : good.length
                  ? "Đã có một phần kết quả"
                  : "Đang kiểm tra bộ dữ liệu đã chọn",
            summary:
              p === "high"
                ? "Cảnh báo được hiển thị sớm; các phần khác có thể vẫn đang xử lý. Chưa có câu hỏi kiểm chứng ở bước này."
                : "Tiến trình được mô phỏng; phần đã nhận có thể xem ngay, không phải đợi toàn bộ.",
          };
        }
        if (r.status === "expired" || r.status === "cancelled")
          return {
            label: r.status === "expired" ? "Hết hạn" : "Đã dừng",
            color: "amber",
            title: "Phần đã nhận chỉ còn để xem lại",
            summary:
              "Không coi phần chưa phân tích là an toàn. Kiểm tra lại sẽ tạo một lượt riêng.",
          };
        if (a?.state === "asking" || a?.state === "evaluating")
          return {
            label: "Đang kiểm chứng",
            color: "amber",
            title: "Làm rõ một thông tin còn thiếu",
            summary:
              "Chỉ hỏi điều giúp chọn bước xác minh; kết quả mô hình được giữ nguyên.",
          };
        if (a?.state === "continue")
          return {
            label: "Đã cập nhật",
            color: "amber",
            title: "Còn một thông tin hữu ích để làm rõ",
            summary: a.lastUpdate,
          };
        if (a?.state === "ready")
          return {
            label: "Cần bổ sung ngữ cảnh",
            color: "amber",
            title: "Có một điều cần hỏi trước khi hoàn thiện hướng dẫn",
            summary:
              chooseQuestion(a)?.purpose ||
              "Bạn vẫn có thể xem kết quả hiện có nếu không muốn kiểm chứng thêm.",
          };
        const technical =
          r.initialRulePriority === "none" &&
          r.jobs.length &&
          r.jobs.every((j) => ["error", "unavailable"].includes(j.status));
        return {
          label: technical
            ? "Chưa phân tích được"
            : p === "none"
              ? "Chưa đủ căn cứ"
              : "Kết quả hiện có",
          color:
            p === "high"
              ? "red"
              : p === "medium"
                ? "amber"
                : p === "low"
                  ? "teal"
                  : "",
          title: technical
            ? "Cần khôi phục phần xử lý"
            : p === "high"
              ? "Cảnh báo cao — hãy kiểm chứng trước khi làm theo"
              : p === "medium"
                ? "Có điều cần đối chiếu độc lập"
                : p === "low"
                  ? "Ít dấu hiệu trong phần đã kiểm tra"
                  : "Chưa đủ thông tin để đưa ra nhận định",
          summary: technical
            ? "Đây là lỗi khả năng xử lý, không phải kết luận nội dung nguy hiểm hay an toàn."
            : a?.lastUpdate ||
              (p === "none"
                ? "Bạn có thể bổ sung nội dung hoặc nguồn phù hợp. Không có điểm thay cho phần chưa biết."
                : "Đọc lý do khi cần và chọn bước tiếp theo phù hợp. Kết quả mô hình trong bản dùng thử là dữ liệu mẫu."),
        };
      }
      function flowSteps(r) {
        const active = isActive(r),
          v = r.agent?.state,
          step = active
            ? 1
            : ["ready", "asking", "evaluating", "continue"].includes(v)
              ? 2
              : 3;
        return `<ol class="flow-steps" aria-label="Trình tự kiểm tra">${["Dữ liệu đã chọn", "Phân tích", "Kiểm chứng nếu cần", "Kết quả"].map((t, i) => `<li class="${i === step ? "current" : i < step ? "done" : ""}" ${i === step ? 'aria-current="step"' : ""}><span>${i < step ? "✓" : i + 1}</span>${t}</li>`).join("")}</ol>`;
      }
      function baseMainAction(r, s) {
        const a = r.agent,
          attrs = `data-run="${r.id}"`,
          technical =
            r.initialRulePriority === "none" &&
            r.jobs.length &&
            r.jobs.every((j) => ["error", "unavailable"].includes(j.status));
        if (activeSaved)
          return btn(
            "Tạo lần kiểm tra mới",
            "reopen-saved",
            `data-id="${esc(s.id)}"`,
            "primary",
          );
        if (r.offline) return btn("Kết nối lại", "reconnect", attrs, "primary");
        if (r.status === "reconciling")
          return btn("Đối soát yêu cầu", "reconcile", attrs, "primary");
        if (r.status === "cancel_requested")
          return '<button class="btn primary" disabled>Đang chờ xác nhận dừng…</button>';
        if (isActive(r))
          return riskMax(r.initialRulePriority, modelPriority(r)) === "high"
            ? btn("Xem việc nên làm", "actions", attrs, "primary")
            : btn("Xem tiến trình", "progress", attrs, "primary");
        if (["expired", "cancelled"].includes(r.status) || technical)
          return btn("Thử kiểm tra lại", "retry", attrs, "primary");
        if (a?.state === "ready")
          return btn("Bổ sung thông tin", "agent-begin", attrs, "primary");
        if (a?.state === "continue")
          return btn("Tiếp tục kiểm chứng", "agent-begin", attrs, "primary");
        if (riskMax(a?.priority, modelPriority(r)) === "none")
          return btn("Bổ sung nguồn phù hợp", "draft-open", "", "primary");
        return btn("Xem bước nên làm", "actions", attrs, "primary");
      }

      function nextStepFor(r){
        const a=r.agent,matched=ruleResults(a?.facts||{}).filter(x=>x.status==='MATCHED'),key=matched.find(x=>x.level==='high')?.action||matched[0]?.action||(['audio','video'].some(k=>r.items.some(e=>e.kind===k))?'identity':'sender');
        const plans={
          investment:{title:'Kiểm chứng lời mời trước khi làm theo',text:'Đối chiếu cam kết và nguồn gửi qua một kênh độc lập bạn đã biết. Không dùng chính thông tin liên hệ trong lời mời để xác nhận.',cta:'Cách kiểm chứng lời mời này',guide:'invest',steps:['Tách cam kết chắc chắn khỏi thông tin bạn đã đối chiếu độc lập.','Dùng kênh chính thức đã biết để kiểm tra nguồn gửi; giữ lại nội dung làm căn cứ.']},
          payment:{title:'Làm rõ điều kiện nạp hoặc rút tiền',text:'Đối chiếu yêu cầu nạp thêm tiền hoặc trả phí qua kênh độc lập trước khi làm theo.',cta:'Cách đối chiếu yêu cầu này',guide:'invest',steps:['Xem lại yêu cầu nào là điều kiện để được nhận hoặc rút tiền.','Đối chiếu điều kiện và đơn vị gửi qua một kênh chính thức đã biết.']},
          account:{title:'Xác minh yêu cầu thông tin tài khoản',text:'Không cung cấp OTP, mật khẩu hoặc mã xác thực theo nội dung nghi vấn. Kiểm tra yêu cầu qua kênh chính thức bạn đã biết.',cta:'Cách xác minh yêu cầu OTP',guide:'incident',steps:['Không gửi mã hoặc mật khẩu để chứng minh danh tính cho người nhắn.','Tự tìm kênh chính thức đã biết để đối chiếu yêu cầu.']},
          device:{title:'Kiểm chứng người hỗ trợ trước khi cấp quyền',text:'Đối chiếu người hỗ trợ qua một kênh độc lập trước khi chia sẻ màn hình hoặc cho phép điều khiển thiết bị.',cta:'Cách kiểm chứng người hỗ trợ',guide:'identity',steps:['Làm rõ người hỗ trợ muốn được cấp quyền gì.','Đối chiếu danh tính qua một kênh bạn đã biết trước khi cấp quyền.']},
          app:{title:'Kiểm tra nguồn ứng dụng được giới thiệu',text:'Đối chiếu nguồn ứng dụng bằng thông tin chính thức độc lập với đường dẫn vừa nhận.',cta:'Cách kiểm tra nguồn ứng dụng',guide:'link',steps:['Không dùng chính đường dẫn nghi vấn để xác minh nguồn gửi.','Tìm thông tin ứng dụng và đơn vị cung cấp qua kênh chính thức đã biết.']},
          identity:{title:'Đối chiếu danh tính qua kênh khác',text:'Một đoạn giọng nói hoặc video chưa xác nhận danh tính người gửi. Đối chiếu bằng kênh liên lạc bạn đã biết.',cta:'Cách đối chiếu danh tính',guide:'identity',steps:['Tách dấu hiệu trên media khỏi việc xác nhận người gửi.','Liên hệ qua kênh bạn đã biết độc lập với đoạn media vừa nhận.']},
          sender:{title:'Tự kiểm chứng nguồn gửi',text:'Đối chiếu người gửi qua kênh chính thức hoặc liên hệ bạn đã biết trước; kết quả này không bảo đảm an toàn.',cta:'Cách kiểm chứng nguồn gửi',guide:'link',steps:['Xem lại nội dung nào đang yêu cầu bạn thực hiện thao tác.','Đối chiếu nguồn gửi qua kênh độc lập đã biết, thay vì liên hệ trong tin nhắn nghi vấn.']}
        };
        if(a?.facts.acted?.value===true)return {title:'Chọn hướng xử lý theo điều đã xảy ra',text:'Bạn cho biết đã làm theo yêu cầu. Mở hướng dẫn theo tình huống đã cung cấp thông tin, cấp quyền hoặc thực hiện yêu cầu tài chính.',cta:'Xem hướng xử lý phù hợp',guide:'incident',action:'urgent',steps:[]};
        if((a?.priority||modelPriority(r))==='none')return {title:'Bổ sung căn cứ để kiểm tra tiếp',text:r.items.some(e=>e.kind==='url')&&!r.items.some(e=>e.kind==='html')?'Bạn mới có địa chỉ URL. Có thể bổ sung nội dung trang hoặc đoạn trao đổi kèm đường dẫn để có thêm căn cứ.':'Bổ sung đoạn trao đổi đầy đủ hoặc nguồn gửi liên quan. Prototype chưa chạy mô hình thật trên nội dung bạn nhập; kiểm tra lại cùng dữ liệu không tự tạo thêm căn cứ.',cta:'Bổ sung nội dung / nguồn',action:'draft-open',guide:'link',steps:[]};
        return {...plans[key],action:'actions'};
      }
      function resultNextStep(r,s){
        const n=nextStepFor(r);
        return `<section class="result-next-step" aria-label="Việc tiếp theo"><h4>${esc(n.title)}</h4><p>${esc(n.text)}</p><div class="row-actions">${btn('Hoàn tất phiên','finish-session','','primary')}${btn(esc(n.cta),n.action,`data-run="${r.id}"`,'small ghost')}</div></section>`;
      }

      function runCard(r, s) {
        const o = agentOutcome(r),
          a = r.agent,
          interactive =
            !activeSaved &&
            !s.completed &&
            r.id === s.activeRun &&
            !s.chatOpen &&
            s.inputMode !== "draft",
          questioning =
            interactive && ["asking", "evaluating"].includes(a?.state),
          showNext=interactive && r.status==='completed' && a?.state==='ended' && !a?.stale && !s.expired && !(r.initialRulePriority==='none' && r.jobs.length && r.jobs.every(j=>['error','unavailable'].includes(j.status))),
          p = isActive(r)
            ? riskMax(r.initialRulePriority, modelPriority(r))
            : a?.priority || modelPriority(r),
          technical =
            r.initialRulePriority === "none" &&
            r.jobs.length &&
            r.jobs.every((j) => ["error", "unavailable"].includes(j.status));
        const matched = a
          ? ruleResults(a.facts).filter((x) => x.status === "MATCHED")
          : [];
        return `<div class="run-card agent-run" data-run-card="${r.id}"><div class="run-card-head"><b>Lần kiểm tra ${r.number}</b><span>MÔ PHỎNG · không kết nối AI</span></div><div class="run-card-body"><div class="row-badges">${badge(o.label, o.color)}${p !== "none" ? badge(riskText(p), p === "high" ? "red" : p === "medium" ? "amber" : "teal") : ""}</div><h3>${esc(o.title)}</h3><p>${esc(o.summary)}</p>${showNext?resultNextStep(r,s):""}${r.offline ? '<div class="inline-info amber">Chưa lấy được cập nhật; kết nối lại sẽ dùng cùng mã lượt kiểm tra.</div>' : ""}${!questioning && matched.length ? `<div class="key-finding"><b>Lý do nổi bật</b><p>${esc(matched[0].reason)}</p><small>${matched[0].facts.some((f) => a.facts[f]?.provenance === "SELF_DECLARED") ? "Dựa trên lời bạn cung cấp · chưa xác minh độc lập" : "Dữ kiện được định nghĩa trong nguồn mẫu"}</small></div>` : ""}${!questioning && a?.baseline && a.priority !== a.baseline ? `<div class="decision-change">${esc(riskText(a.baseline))} → <b>${esc(riskText(a.priority))}</b><br><span>Cảnh báo chung được nâng theo luật. Điểm và mức của từng mô hình được giữ nguyên.</span></div>` : ""}${
          isActive(r)
            ? `<div class="compact-progress">${r.jobs.filter((j) => ["done", "degraded", "abstained", "error", "unavailable"].includes(j.status)).length}/${r.jobs.length} công việc đã kết thúc · chưa hỏi thêm khi các phần cần thiết còn chạy</div>${r.jobs
                .filter((j) => ["done", "degraded"].includes(j.status))
                .slice(0, 1)
                .map((j) => `<p class="early-finding">${esc(j.finding)}</p>`)
                .join("")}`
            : ""
        }${questioning ? agentQuestionHTML(r) : ""}${!questioning && a?.termination ? `<p class="completion-note">${esc({ USER_ENDED: "Bạn đã kết thúc kiểm chứng. Thông tin chưa biết vẫn được giữ nguyên.", QUESTION_LIMIT: "Đã dừng ở giới hạn hai câu; phần chưa rõ không được coi là an toàn.", SAFETY_INDICATOR: "Đã đủ căn cứ cho cảnh báo ưu tiên; không hỏi tiếp cho đủ số câu.", NO_USEFUL_QUESTION: "Không còn câu hỏi đủ hữu ích; hệ thống dừng ở thông tin hiện có.", SAVED_SNAPSHOT: "Bản đã lưu chỉ đọc; không mở lại câu hỏi của lượt cũ.", DEPENDENCY_FAILURE: "Cần xử lý lỗi hoặc bổ sung nguồn; không hỏi thay cho việc phân tích thất bại." }[a.termination] || "Phần đã nhận được giữ đúng phạm vi.")}</p>` : ""}${r.reveal ? resultDetails(r) : ""}<p class="fine-print">Model, tiến trình và các ca mẫu được mô phỏng. Tệp thật chỉ được xem trước; chưa có OCR, transcript hoặc mô hình AI thật.</p></div>${!questioning ? `<div class="run-card-footer">${interactive && !showNext ? mainAction(r, s) : ""}${interactive && !showNext && !isActive(r) && a?.state==='ended' ? btn("Hoàn tất phiên","finish-session","","small ghost") : ""}${interactive && a?.state === "ready" ? btn("Xem kết quả hiện tại", "agent-end", `data-run="${r.id}"`, "small ghost") : ""}${interactive && !isActive(r) && a?.state==='ended' ? ratingBar(r,s) : ""}${btn(r.reveal ? "Thu gọn lý do" : "Xem lý do", "toggle-details", `data-run="${r.id}"`, "small ghost")}${interactive ? btn("Hỏi thêm", "chat-open", `data-run="${r.id}"`, "small ghost") : ""}</div>` : ""}</div>`;
      }

      function baseRenderCheck(s) {
        const r = selectedRun(s);
        if (!r && !s.chatOpen)
          return (
            renderHero() +
            (s.evidence.length
              ? `<div class="note-card" style="max-width:712px;margin:8px auto">${s.evidence.length} nguồn trong bản nháp. Chọn Kiểm tra để bắt đầu.</div>`
              : "")
          );
        const chat = s.chatOpen
          ? `<section class="chat-area" aria-label="Hỏi thêm"><div class="chat-area-head"><h3>Hỏi thêm${r ? " về lần kiểm tra " + r.number : ""}</h3>${btn("Đóng chat", "chat-close", "", "small ghost")}</div><p class="fine-print">Chat chỉ giải thích/hướng dẫn theo template. Không thay cảnh báo hoặc tự phân tích lại nguồn.</p>${s.messages
              .filter(
                (m) =>
                  m.kind !== "run" &&
                  m.kind !== "system" &&
                  !m.autoRun &&
                  (!m.runId || m.runId === r?.id),
              )
              .map((m) => renderMessage(m, s))
              .join(
                "",
              )}${s.assistantBusy ? '<div class="dots"><i></i><i></i><i></i></div>' : ""}</section>`
          : "";
        return `<div class="thread agent-thread">${r ? (s.chatOpen ? `<div class="note-card">Hỏi thêm về lần kiểm tra ${r.number}. Kết quả được giữ nguyên; đóng chat để về kết quả.</div>` : flowSteps(r) + runCard(r, s)) : ""}${chat}</div>`;
      }
      function baseRenderComposer() {
        const s = current(),
          last = s.runs.at(-1),
          changed = last && last.inputVersion !== s.draftVersion,
          chat = s.chatOpen && s.inputMode === "chat",
          draft = !last || s.inputMode === "draft";
        $("composer-wrap").hidden = view !== "check" || (!chat && !draft);
        if ($("composer-wrap").hidden) return;
        const pending = s.evidence.filter(
          (e) => e.selected !== false && !e.removed,
        );
        $("composer-wrap").innerHTML = `${
          !chat
            ? `<div class="draft-strip">${pending
                .slice(0, 5)
                .map(
                  (e) =>
                    `<div class="evidence-chip ${e.status === "invalid" ? "invalid" : e.status === "review" ? "warning" : ""}"><button data-action="source-draft" data-id="${e.id}">${icon(KIND[e.kind]?.[0] || "file")}<span>${esc(e.name)}</span></button><button class="chip-remove" data-action="remove-draft" data-id="${e.id}" aria-label="Bỏ ${esc(e.name)}">×</button></div>`,
                )
                .join(
                  "",
                )}${changed ? '<div class="changed-note">Bản nháp mới chưa được phân tích. Kết quả trước được giữ nguyên.</div>' : ""}</div>`
            : ""
        }<div class="composer"><label for="composer-input" class="sr-only">${chat ? "Câu hỏi của bạn" : "Nội dung cần kiểm tra"}</label><textarea id="composer-input" rows="2" placeholder="${chat ? "Bạn muốn hiểu thêm điều gì?" : "Dán nội dung cần kiểm tra hoặc thêm nguồn…"}" maxlength="16000">${esc(s.composer)}</textarea><div class="composer-bottom"><div class="composer-tools">${!chat ? iconBtn("plus", "Thêm bằng chứng", "attach") + iconBtn("flask", "Xem tình huống mẫu", "agent-examples") : ""}${last && !chat ? btn("Giữ bản nháp, về kết quả", "draft-close", "", "small ghost") : !last && !chat ? btn("Chỉ hỏi trợ lý", "chat-open", "", "small ghost") : ""}</div><div class="composer-actions">${chat ? btn(s.assistantBusy ? "Dừng trả lời" : "Gửi câu hỏi", s.assistantBusy ? "stop-reply" : "send", "", "primary") : btn(icon("arrow") + (last ? "Kiểm tra bản mới" : "Kiểm tra"), "analyze", `id="analyze-button" ${!pending.some((e) => e.status !== "invalid") && !s.composer.trim() ? "disabled" : ""}`, "primary")}</div></div></div><p class="composer-note">Không nhập OTP / mật khẩu · Bản dùng thử không gửi dữ liệu ra ngoài</p>`;
      }
      function renderHero() {
        return `<div class="hero"><span class="demo-pill mobile-only"><i class="demo-dot"></i>Prototype · Mô phỏng</span><div class="hero-symbol">${icon("shield")}</div><div class="eyebrow">Kiểm tra rồi mới quyết định</div><h1>Bạn đang băn khoăn<br>về nội dung nào?</h1><p>Thêm tin nhắn, đường link hoặc media. MFI sẽ chỉ hỏi thêm nếu còn một thông tin thực sự hữu ích.</p><div class="starter-grid"><button class="starter" data-action="starter-url">${icon("link")}<strong>Nhập đường link</strong><small>Không tự mở trang nghi vấn.</small></button><button class="starter" data-action="attach">${icon("plus")}<strong>Thêm nội dung hoặc tệp</strong><small>Text, ảnh OCR, audio hoặc video.</small></button><button class="starter" data-action="agent-examples">${icon("flask")}<strong>Xem tình huống mẫu</strong><small>Thử cách xem căn cứ và kiểm chứng.</small></button></div><button class="urgent-link" data-action="urgent">${icon("info")}Tôi đã cung cấp thông tin hoặc làm theo yêu cầu đáng ngờ ${icon("arrow")}</button><div class="hero-bottom"><span>${icon("lock")} Không tự lưu lịch sử</span><span>•</span><span>Không kết nối API thật</span></div></div>`;
      }
      function agentExamplesDialog() {
        dialog(
          "Chọn tình huống kiểm chứng mẫu",
          `<p>Chọn một ca có dữ kiện được định nghĩa rõ. Mỗi ca mở một phiên mới; phiên đang mở vẫn được giữ.</p><div class="guide-grid">${Object.entries(
            AGENT_EXAMPLES,
          )
            .map(
              ([id, x]) =>
                `<button class="guide-card" data-action="agent-example" data-id="${id}"><strong>${esc(x.title)}</strong><small>${esc(x.desc)}</small></button>`,
            )
            .join("")}</div>`,
        );
      }
      async function loadAgentExample(id) {
        const x = AGENT_EXAMPLES[id];
        if (!x) return;
        closeDialog();
        persistComposer();
        const s = createSession();
        s.title = x.title;
        s.scenario = id === "low" ? "low" : "normal";
        s.inputMode = "draft";
        if (x.media) {
          const blob = toneBlob();
          addEvidence(
            "audio",
            "Âm thanh thử · mẫu",
            "",
            {
              demo: true,
              agentFixture: id,
              file: blob,
              previewUrl: URL.createObjectURL(blob),
              status: "ready",
            },
            s,
          );
        } else
          addEvidence(
            "text",
            "Nội dung · " + x.title,
            x.text,
            { demo: true, agentFixture: id },
            s,
          );
        activeSaved = null;
        setView("check");
        toast("Đã thêm ca mẫu. Chọn Kiểm tra để bắt đầu.");
      }
      function enterChat(runId) {
        const s = current();
        persistComposer();
        if (!s.chatOpen) {
          s.analysisDraft = s.composer;
          s.composer = s.chatDraft || "";
        }
        if (runId && runById(runId)) s.activeRun = runId;
        s.chatOpen = true;
        s.inputMode = "chat";
        if ($("composer-input")) $("composer-input").value = s.composer;
        closePanel();
        render();
        requestAnimationFrame(() => $("composer-input")?.focus());
      }
      function leaveChat(mode = "result") {
        const s = current();
        persistComposer();
        if (s.chatOpen) {
          s.chatDraft = s.composer;
          s.composer = s.analysisDraft || "";
        }
        s.chatOpen = false;
        s.inputMode = mode;
        if ($("composer-input")) $("composer-input").value = s.composer;
        render();
      }
      function showDraft() {
        const s = current();
        leaveChat("draft");
        requestAnimationFrame(() => $("composer-input")?.focus());
      }
      function baseRenderAgentActions(s, r) {
        const a = r?.agent,
          matched = a
            ? ruleResults(a.facts).filter((x) => x.status === "MATCHED")
            : [],
          key =
            matched.find((x) => x.level === "high")?.action ||
            matched[0]?.action ||
            "sender";
        const actions = {
          account: [
            "Đối chiếu yêu cầu xác thực",
            "Dùng một kênh chính thức bạn đã biết để kiểm tra yêu cầu; không gửi mã xác thực theo nội dung nghi vấn.",
          ],
          device: [
            "Kiểm tra yêu cầu truy cập thiết bị",
            "Đối chiếu người hỗ trợ qua một kênh độc lập trước khi cấp quyền.",
          ],
          app: [
            "Kiểm chứng nguồn ứng dụng",
            "Tìm thông tin từ nguồn chính thức độc lập với đường dẫn được gửi.",
          ],
          investment: [
            "Kiểm chứng cam kết và nguồn gửi",
            "Đối chiếu thông tin độc lập trước khi làm theo lời cam kết chắc chắn.",
          ],
          payment: [
            "Kiểm chứng điều kiện nhận hoặc rút tiền",
            "Đối chiếu yêu cầu nạp thêm tiền/phí qua một kênh độc lập.",
          ],
          sender: [
            "Xác minh nguồn gửi",
            "Đối chiếu qua một kênh chính thức hoặc liên hệ bạn đã biết trước.",
          ],
        };
        const [title, desc] = actions[key];
        return `<div class="overlay-title">Bước được ưu tiên</div><h3 style="font-size:20px">${title}</h3><p>${desc}</p>${a?.facts.acted?.value === true ? '<div class="inline-info amber">Bạn cho biết đã làm theo yêu cầu. Có thể xem hướng dẫn theo điều đã xảy ra ở bước bên dưới.</div>' : ""}<p class="fine-print">${matched.length ? "Được ưu tiên theo " + matched[0].id + " và dữ kiện của ca." : "Hướng dẫn chung cho phần đã kiểm tra; không xác nhận danh tính người gửi."} Không tự liên hệ hoặc thực hiện thao tác thay bạn.</p><div class="row-actions">${btn(a?.facts.acted?.value === true ? "Xem hướng dẫn theo sự việc" : "Chọn tình huống của tôi", "urgent", "", "primary")}</div><details><summary>Các lựa chọn khác</summary><div class="row-actions">${btn("Bổ sung nguồn", "draft-open", "", "small")}${btn("Hỏi thêm", "chat-open", `data-run="${r?.id || ""}"`, "small ghost")}</div><p>${refLink("norton")}<br>${refLink("ftc")}</p></details><div class="row-actions">${btn("Về kết quả", "close-panel", "", "small ghost")}</div>`;
      }
      function baseProgressPanel(r, s) {
        if (!r) return "<p>Chưa có lượt kiểm tra.</p>";
        return `<div class="overlay-title">Lần kiểm tra ${r.number} · Tiến trình mô phỏng</div><h3>${esc(agentOutcome(r).title)}</h3>${renderJobs(r)}${r.cancelFailed ? '<div class="inline-info error">Chưa nhận xác nhận dừng. Tác vụ không được ghi là đã dừng.</div>' : ""}${r.cancelFailed ? btn("Thử dừng lại", "cancel-run", `data-run="${r.id}"`, "primary") : r.slow ? btn("Cho hoàn tất ca kéo dài", "finish-long", `data-run="${r.id}"`, "primary") : ""}<div class="row-actions">${isActive(r) && !r.cancelFailed ? btn("Yêu cầu dừng xử lý", "cancel-run", `data-run="${r.id}"`, "small ghost") : ""}${r.cancelFailed ? btn("Chỉ ngừng theo dõi", "unfollow", `data-run="${r.id}"`, "small ghost") : ""}${btn("Về kết quả", "close-panel", "", r.slow || r.cancelFailed ? "small ghost" : "primary")}</div><details><summary>Nguồn của lượt này</summary>${r.items.map((e) => sourceCitation(e, r.id)).join("")}</details>`;
      }
      function actionPanel(s, r) {
        return renderAgentActions(s, r);
      }
      function questionHTML() {
        return "";
      }
      function finalizeRun(s, r) {
        if (!isActive(r)) return;
        const unfinished = r.jobs.some((j) =>
          ["running", "queued"].includes(j.status),
        );
        r.status = unfinished ? "partial" : "completed";
        if (!unfinished) {
          clearRunTimers(r);
          routeAgent(r);
          r.questionsAsked = false;
          if (s.activeRun === r.id && s.inputMode !== "draft" && !s.chatOpen)
            s.inputMode = "result";
          say(
            r.agent.gate === "VERIFY"
              ? "Đã có kết quả. Có một thông tin có thể bổ sung."
              : "Đã có kết quả; không cần hỏi thêm.",
          );
        }
      }
      function answerQuestion() {
        toast(
          "Câu hỏi cũ không còn hiệu lực. Hãy dùng câu hỏi hiện hành của lượt kiểm tra.",
        );
      }

      // All provider, release and metric fixtures below are local interaction tests, never live services.
      const DEMO_BUNDLE = {
        bundle: "MFI-demo-bundle-2",
        rule: "MR01–MR07/demo-1",
        question: "Q01–Q10/demo-1",
        policy: "ordinal/demo-1",
        model: "fixture-1",
        corpus: "guides/demo-1",
      };
      const workspace = {
        role: "product",
        actor: "preparer",
        errorScenario: "normal",
        knowledgeState: "active",
        audit: [],
        cloudPending: null,
        compareMode: "runs",
        feedback: null,
      };
      const viewerStates = new Map();
      KIND.file = ["file", "Nguồn chưa hỗ trợ"];
      const releaseLab = {
        knowledge: {
          state: "candidate",
          active: "KB-demo-1",
          previous: "KB-demo-0",
          candidate: "KB-demo-2",
          preparedBy: "preparer",
          reviewedBy: null,
          tests: false,
          reason: "",
          revoked: false,
        },
        ops: {
          state: "candidate",
          active: "MODEL-demo-1",
          previous: "MODEL-demo-0",
          candidate: "MODEL-demo-2",
          preparedBy: "preparer",
          reviewedBy: null,
          tests: false,
          reason: "",
          alert: false,
        },
      };
      function notice(text, code = "INVALID_SOURCE") {
        current().uiError = { text, code };
        render();
        say(text);
      }
      function validateSource(kind, value, sourceURL = "") {
        if (kind === "url" && (!canonicalURL(value) || value.length > 2048))
          return "URL phải là HTTP/HTTPS và tối đa 2.048 ký tự.";
        if (kind === "text" && [...value].length > 12000)
          return "Văn bản vượt 12.000 ký tự Unicode. Nội dung được giữ để bạn sửa; không tự cắt.";
        if (
          kind === "html" &&
          (new Blob([value]).size > 250000 ||
            !canonicalURL(sourceURL) ||
            sourceURL.length > 2048)
        )
          return "HTML tối đa 250.000 byte UTF-8 và cần URL nguồn HTTP/HTTPS tối đa 2.048 ký tự.";
        return "";
      }
      function createSession() {
        const s = baseCreateSession();
        s.expiresAt = Date.now() + 600000;
        setTimeout(() => {
          s.expired = true;
          for (const r of s.runs) {
            if (isActive(r)) {
              clearRunTimers(r);
              r.status = "expired";
              r.jobs
                .filter((j) => ["queued", "running"].includes(j.status))
                .forEach((j) => {
                  j.status = "expired";
                  j.reason = "Case hết hạn; chỉ đọc phần đã nhận.";
                });
            }
            if (r.agent && !r.snapshotOnly)
              invalidateRun(
                r,
                "Case đã hết hạn; không nhận đáp án hoặc call mới.",
              );
          }
          if (s.id === currentId) {
            s.uiError = {
              code: "EXPIRED",
              text: "Phiên đã hết hạn xử lý. Dữ liệu đã nhận còn đọc được; tạo phiên mới nếu muốn kiểm tra tiếp.",
            };
            render();
          }
        }, 600000);
        return s;
      }
      function setView(next) {
        const interrupted =
          view === "research" &&
          next !== "research" &&
          ["decision", "probe"].includes(research.stage);
        baseSetView(next);
        if (interrupted) {
          const r = research.records.at(-1);
          if (r)
            Object.assign(r, {
              protocol: research.protocol,
              case: RESEARCH_CASES[research.caseKey || "scam"].id,
              model: research.model,
              allocation: research.allocation,
            });
        }
      }
      function evidencePanel(s) {
        const selected = s.evidence.filter(
            (e) => e.selected !== false && !e.removed,
          ),
          pending = s.runs.some(
            (r) =>
              ["submitting", "reconciling"].includes(r.status) &&
              r.inputVersion === s.draftVersion,
          );
        return `<h3>Nguồn cho lần kiểm tra tiếp theo</h3><p>Bỏ khỏi bản nháp giữ nguyên nguồn của run cũ. Xóa raw sẽ làm mất hiệu lực kiểm chứng liên quan.</p><div class="row-actions">${btn("Thêm nguồn", "attach", "", "small")}${btn("Tệp mẫu", "samples", "", "small ghost")}</div>${s.evidence.map((e) => `<section class="evidence-row"><div class="evidence-row-title"><div class="flex"><b>${esc(e.name)}</b><small>${esc(KIND[e.kind]?.[1] || "Nguồn")} · bản ${e.version} · ${esc(e.source_provenance || "user_supplied")}</small></div><input type="checkbox" data-select-source="${e.id}" ${e.selected !== false ? "checked" : ""} ${e.status === "invalid" ? "disabled" : ""} aria-label="Chọn ${esc(e.name)}"></div>${e.status === "invalid" ? `<p class="inline-info error">${esc(e.error)}</p>` : e.status === "validating" ? '<p class="inline-info">Đang kiểm tra khả năng đọc media; chưa nhận tác vụ phân tích.</p>' : e.extraction && !e.extraction.applied && !e.extraction.skipped ? "<p>Bản trích chưa được áp dụng. Chưa dùng vào phân tích văn bản.</p>" : "<p>Sẵn sàng cho lần kiểm tra mới.</p>"}${e.origins?.length ? `<small>Nguồn xuất hiện: ${e.origins.map(esc).join(" / ")}</small>` : ""}<div class="row-actions">${btn("Xem nguồn", "source-draft", `data-id="${e.id}"`, "small")}${e.extraction ? btn("Rà soát bản trích", "review", `data-id="${e.id}"`, "small") : ""}</div><details><summary>Thao tác nguồn</summary><div class="row-actions">${["text", "url", "html"].includes(e.kind) ? btn("Sửa", "edit-source", `data-id="${e.id}"`, "small") : ""}${e.kind === "url" ? btn("Yêu cầu capture", "capture", `data-id="${e.id}"`, "small") : ""}${btn("Bỏ khỏi bản nháp", "remove-draft", `data-id="${e.id}"`, "small ghost")}${btn("Xóa raw khỏi phiên", "purge-source", `data-id="${e.id}"`, "small ghost")}</div></details></section>`).join("") || "<p>Chưa có nguồn. Chọn Thêm nguồn để bắt đầu.</p>"}${btn(pending ? "Đang tiếp nhận bản này" : "Kiểm tra bộ đã chọn", "analyze", pending || selected.some((e) => e.status === "validating") || !selected.some((e) => e.status !== "invalid") ? "disabled" : "", "primary")}`;
      }
      function renderGuides() {
        return (
          (workspace.knowledgeState !== "active"
            ? '<div class="inline-info amber">Nguồn trong corpus thử đã được rút. Không dùng cho query mới; phần đã đọc chỉ là thông tin lưu lại có nhãn.</div>'
            : "") +
          baseRenderGuides() +
          `<div class="row-actions">${btn("Tra cứu nguồn theo từ khóa hiện tại", "knowledge-retrieve", "", "small")}</div>`
        );
      }
      function retrieveKnowledge(query) {
        const c = cloudState();
        if (c.provider === "demo-cloud" && !cloudAllowed("embedding"))
          return openCloud("embedding", () => retrieveKnowledge(query));
        c.embeddingAttempts ||= 0;
        if (c.provider === "demo-cloud") {
          if (c.embeddingAttempts >= 6 || c.scenario === "quota")
            return notice(
              "Hết quota embedding mô phỏng (riêng với chat/phân tích). Dùng keyword local.",
              "EMBEDDING_QUOTA",
            );
          if (c.scenario === "blocked")
            return notice(
              "Embedding provider bị chặn; chưa gọi.",
              "CLOUD_DENIED",
            );
          c.embeddingAttempts++;
          c.log.push({
            purpose: "embedding",
            attempt: c.embeddingAttempts,
            status: c.scenario,
          });
        }
        const tokens = String(query || "")
            .toLowerCase()
            .split(/\s+/)
            .filter((t) => t.length > 2),
          hits =
            workspace.knowledgeState === "active" &&
            workspace.errorScenario !== "rag-no-match" &&
            c.scenario !== "timeout"
              ? GUIDES.filter((g) =>
                  tokens.some((t) =>
                    (g.title + " " + g.desc).toLowerCase().includes(t),
                  ),
                )
              : [];
        dialog(
          "Kết quả truy hồi tri thức · fixture",
          `<p>Đường: ${c.provider === "demo-cloud" ? "embedding mô phỏng" : "keyword local"}. Không dùng retrieval relevance làm risk score.</p>${hits.length ? hits.map((g) => `<h3>${esc(g.title)}</h3><p>${esc(g.desc)}</p>${refLink(g.source)}`).join("") : '<div class="inline-info">NO_MATCH: không có nguồn phù hợp còn hiệu lực. Đổi từ khóa hoặc dùng hướng dẫn tĩnh phù hợp; không ép lấy kết quả không liên quan.</div>'}`,
        );
      }
      function addEvidence(
        kind,
        name,
        content = "",
        extra = {},
        s = current(),
      ) {
        const e = baseAddEvidence(
          kind,
          name,
          kind === "html" ? content.replace(/\r\n?/g, "\n") : content,
          extra,
          s,
        );
        e.source_provenance =
          extra.source_provenance ||
          (kind === "html"
            ? "static_html"
            : kind === "text"
              ? "raw_text"
              : "user_supplied");
        const error = validateSource(
          kind,
          content,
          extra.sourceURL || e.sourceURL || "",
        );
        if (content && error) {
          e.status = "invalid";
          e.error = error;
        }
        return e;
      }
      function snapshotItem(e) {
        const x = baseSnapshotItem(e);
        if (x.extraction)
          x.extraction = {
            ...x.extraction,
            urls: (x.extraction.urls || []).map((u) => ({ ...u })),
          };
        return x;
      }
      function saveViewerState() {
        const media = $("inspector").querySelector("audio,video"),
          img = $("inspector").querySelector(".source-preview img");
        if (panel?.type === "source") {
          const key = [panel.runId, panel.id].join("/"),
            prior = viewerStates.get(key);
          viewerStates.set(key, {
            time:
              media && media.readyState === 0 && prior
                ? prior.time
                : media?.currentTime || 0,
            zoom: Number(img?.dataset.zoom) || 1,
            scroll:
              $("inspector").querySelector(".inspector-body")?.scrollTop || 0,
          });
        }
      }
      function setPanel(type, id = "", runId = "", taskId = "") {
        saveViewerState();
        if (!$("inspector").contains(document.activeElement))
          panelReturnFocus = document.activeElement;
        persistComposer();
        panel = { type, id, runId, taskId };
        panelSignature = "";
        renderInspector();
        restoreViewerState();
        requestAnimationFrame(() =>
          $("inspector-title")?.focus({ preventScroll: true }),
        );
      }
      function closePanel() {
        const back = panelReturnFocus,
          data = back?.dataset ? { ...back.dataset } : null;
        saveViewerState();
        baseClosePanel();
        if (back && !back.isConnected && data) {
          const replacement = Array.from(
            document.querySelectorAll("[data-action]"),
          ).find((el) =>
            ["action", "id", "run", "task"].every(
              (k) => (el.dataset[k] || "") === (data[k] || ""),
            ),
          );
          replacement?.focus({ preventScroll: true });
        }
      }
      function restoreViewerState() {
        if (panel?.type !== "source") return;
        const v = viewerStates.get([panel.runId, panel.id].join("/"));
        if (!v) return;
        const media = $("inspector").querySelector("audio,video");
        if (media) {
          const seek = () => {
            if (Number.isFinite(media.duration))
              media.currentTime = Math.min(
                v.time,
                Math.max(0, media.duration - 0.01),
              );
          };
          media.addEventListener("loadedmetadata", seek, { once: true });
          if (media.readyState) seek();
        }
        const img = $("inspector").querySelector(".source-preview img");
        if (img) {
          img.style.transform = `scale(${v.zoom})`;
          img.dataset.zoom = v.zoom;
        }
        const body = $("inspector").querySelector(".inspector-body");
        if (body) body.scrollTop = v.scroll;
      }
      function sourceCitation(e, runId, taskId = "") {
        return `<button class="citation" data-action="source" data-id="${esc(e.id)}" data-run="${esc(runId || "")}" data-task="${esc(taskId)}">${icon(KIND[e.kind]?.[0] || "file")}${esc(e.name)}</button>`;
      }
      function sourcePanel(e, r, s) {
        if (!e || e.removed || e.missing)
          return `<h3>${esc(e?.name || "Nguồn không còn")}</h3><div class="inline-info amber">Không còn nội dung nguồn. Không dùng nguồn khác thay thế.</div>${btn("Chọn lại cho lượt mới", activeSaved ? "reopen-saved" : "draft-open", activeSaved ? `data-id="${s.id}"` : "")}`;
        const job = r?.jobs.find((j) => j.id === panel?.taskId),
          text = job?.fromExtraction
            ? (e.extraction?.selectedText ?? e.extraction?.text ?? "")
            : e.content || "",
          needle = job?.needle || "";
        let rendered = esc(text),
          located = false;
        if (needle && text.toLowerCase().includes(needle.toLowerCase())) {
          const at = text.toLowerCase().indexOf(needle.toLowerCase());
          rendered =
            esc(text.slice(0, at)) +
            "<mark>" +
            esc(text.slice(at, at + needle.length)) +
            "</mark>" +
            esc(text.slice(at + needle.length));
          located = true;
        }
        return `<div class="overlay-title">${esc(e.name)} · bản ${e.version}</div><p>${r ? "Nguồn đã khóa của lần " + r.number : "Bản nháp"} · ${esc(e.source_provenance || "user_supplied")}</p>${job ? `<h3>${esc(job.label)}</h3><p>${esc(job.finding || job.reason)}</p>` : "<p>Đang xem nguồn chung. Chọn citation của một nhận định để mở đúng tác vụ.</p>"}${mediaHTML(e)}${e.kind === "image" ? `<div class="row-actions">${btn("Thu nhỏ", "viewer-zoom", 'data-delta="-0.25"', "small")}${btn("Phóng to", "viewer-zoom", 'data-delta="0.25"', "small")}${btn("100%", "viewer-reset", "", "small ghost")}</div>` : ""}${text ? `<div class="source-text">${rendered}</div>` : ""}${e.extraction && !job?.fromExtraction ? `<details><summary>Bản trích đã chọn</summary><div class="source-text">${esc(e.extraction.selectedText || e.extraction.text)}</div></details>` : ""}${job ? `<p class="fine-print">${located ? "Đã định vị trong nội dung nguồn của đúng tác vụ." : "Không có locator hợp lệ cho nhận định này; không tô vị trí tùy ý."}</p><details><summary>Giải thích mô hình và phiên bản</summary><p>${esc(r.modelVersion)} · ${esc(job.profile || "fixture-1")}</p><p>${job.attribution ? "Attribution fixture có nhãn mô phỏng, chỉ dùng để thử viewer." : "Không có SHAP/Grad-CAM thật; không dựng heatmap thay thế."}</p></details>` : ""}${e.kind === "url" ? `${btn("Sao chép URL", "copy-source", `data-id="${e.id}" data-run="${r?.id || ""}"`, "small")}${!activeSaved ? btn("Lấy bản sao trang", "capture", `data-id="${e.id}"`, "small") : ""}<p>Chỉ xem địa chỉ dạng chữ; chưa có HTML thì chưa kiểm tra nội dung trang.</p>` : ""}${e.extraction && view === "check" ? btn("Rà soát cho bản nháp mới", "review", `data-id="${e.id}"`, "small") : ""}`;
      }
      function invalidateRun(
        r,
        reason = "Nguồn đã bị xóa hoặc phiên không còn hợp lệ.",
      ) {
        if (!r.agent) return;
        r.agent.revision++;
        r.agent.state = "ended";
        r.agent.current = null;
        r.agent.selection = null;
        r.agent.termination = "STALE_CONTEXT";
        r.agent.stale = true;
        r.agent.lastUpdate = reason;
        if (r.decisions)
          r.decisions.push({
            id: uid("decision"),
            priority: r.agent.priority,
            reason: "STALE_CONTEXT",
            facts: JSON.parse(JSON.stringify(r.agent.facts)),
            revision: r.agent.revision,
          });
      }
      function validVerification(r) {
        return (
          r &&
          r.status === "completed" &&
          !r.agent?.stale &&
          r.items.every((e) => !e.removed && !e.missing) &&
          (!r.release || r.agent.release === r.release.bundle)
        );
      }
      function submitAgentAnswer(runId) {
        const r = runById(runId);
        if (!validVerification(r)) {
          if (r) invalidateRun(r);
          render();
          return;
        }
        baseSubmitAgentAnswer(runId);
      }
      function issueQuestion(r) {
        if (!validVerification(r)) {
          if (r) invalidateRun(r);
          render();
          return;
        }
        baseIssueQuestion(r);
      }
      function removeSource(id, purge = false) {
        if (!purge) return baseRemoveSource(id, false);
        const s = current();
        confirmAction(
          "Xóa dữ liệu nguồn?",
          "Xóa raw trong phiên, kể cả nguồn các lượt cũ tham chiếu. Phiên kiểm chứng liên quan sẽ mất hiệu lực. Bản đã lưu và tệp export phải xóa riêng.",
          "Xóa dữ liệu",
          () => {
            for (const r of s.runs) {
              if (!r.items.some((e) => e.id === id)) continue;
              invalidateRun(r);
              for (const e of r.items.filter((e) => e.id === id)) {
                e.removed = true;
                e.content = "";
                e.extraction = null;
                e.file = null;
                e.previewUrl = "";
                e.dataUrl = "";
              }
            }
            const e = s.evidence.find((e) => e.id === id);
            if (e?.previewUrl?.startsWith("blob:"))
              URL.revokeObjectURL(e.previewUrl);
            s.evidence = s.evidence.filter((e) => e.id !== id);
            s.draftVersion++;
            s.uiError = {
              code: "STALE_VERSION",
              text: "Đã xóa nguồn. Lượt kiểm chứng liên quan chỉ còn để xem, không nhận đáp án mới.",
            };
            render();
            setPanel("evidence");
          },
        );
      }
      function validateDuration(e, s) {
        e.status = "validating";
        const media = document.createElement(
          e.kind === "audio" ? "audio" : "video",
        );
        media.preload = "metadata";
        media.src = e.previewUrl;
        const finish = () => {
          panelSignature = "";
          if (s.id === currentId) render();
          media.removeAttribute("src");
          media.load();
        };
        media.onloadedmetadata = () => {
          e.duration = media.duration;
          const cap = e.kind === "audio" ? 300 : 120;
          if (
            !Number.isFinite(media.duration) ||
            media.duration <= 0 ||
            media.duration > cap
          ) {
            e.status = "invalid";
            e.error =
              "Không có thời lượng hợp lệ hoặc vượt giới hạn " + cap + " giây.";
          } else {
            e.status = "review";
            e.mediaValid = true;
          }
          finish();
        };
        media.onerror = () => {
          e.status = "invalid";
          e.error =
            "Không đọc được luồng media. Đổi định dạng hoặc chọn lại tệp; nguồn khác được giữ nguyên.";
          e.previewWarning = e.error;
          panelSignature = "";
          if (s.id === currentId) render();
        };
      }
      function validateImage(e, s) {
        e.status = "validating";
        const image = new Image();
        image.onload = () => {
          e.status = "review";
          e.mediaValid = true;
          if (s.id === currentId) render();
        };
        image.onerror = () => {
          e.status = "invalid";
          e.error =
            "Không đọc được ảnh PNG/JPEG/WebP. Hãy thay tệp; nguồn khác vẫn được giữ.";
          if (s.id === currentId) render();
        };
        image.src = e.previewUrl;
      }
      function beforeCompletionRenderInspector() {
        const key =
            panel?.type === "source" ? [panel.runId, panel.id].join("/") : null,
          r = panel?.runId ? runById(panel.runId, context()) : null,
          j = r?.jobs.find((j) => j.id === panel?.taskId),
          sig = JSON.stringify([
            key,
            panel?.taskId,
            j?.status,
            j?.finding,
            j?.reason,
          ]);
        if (workspace.viewerSignature !== sig) {
          if (key && $("inspector").dataset.sourceKey === key)
            saveViewerState();
          panelSignature = "";
          workspace.viewerSignature = sig;
        }
        baseRenderInspector();
        $("inspector").dataset.sourceKey = key || "";
        restoreViewerState();
      }
      function reviewPanel(e) {
        if (!e?.extraction) return "<p>Không có bản trích.</p>";
        const x = e.extraction,
          urls = x.urls || extractURLs(x.text || "");
        return `<h3>${esc(e.name)} · bản ${e.version}</h3>${mediaHTML(e)}${e.status === "extracting" ? "<p>Đang chuẩn bị bản trích mẫu; có thể trở về nguồn khác.</p>" : `<p class="inline-info">${e.demo ? "Bản trích fixture có nhãn mô phỏng." : "Chưa chạy OCR/transcript thật. Nhập và rà soát nội dung từ tệp."} ${e.kind==='image'?'Ảnh chỉ dùng OCR và xem nguồn; áp dụng văn bản không xác nhận ảnh thật/giả.':'Sửa text không đổi kết quả đánh giá giọng giả.'}</p><label for="extraction-text">Toàn bộ bản trích</label><textarea id="extraction-text" rows="6" maxlength="24000">${esc(x.text || "")}</textarea><div class="row-actions">${btn("Dùng đoạn đang bôi chọn", "extract-selection", "", "small")}${btn("Rà soát URL trong bản trích", "extract-urls", "", "small")}</div><label for="extraction-selection">Đoạn sẽ dùng (có thể sửa)</label><textarea id="extraction-selection" rows="4">${esc(x.selectedText ?? x.text ?? "")}</textarea><div id="extraction-url-list">${extractionURLChoices(urls)}</div><div class="row-actions">${btn("Áp dụng nội dung", "apply-extraction", `data-id="${e.id}"`, "primary")}${btn(e.kind === "image" ? "Bỏ bản trích, chỉ giữ ảnh" : "Bỏ bản trích, giữ media", "skip-extraction", `data-id="${e.id}"`, "ghost")}</div><p class="fine-print">Chỉ phần bạn chọn được dùng cho lần kiểm tra tiếp theo. Tệp gốc không bị thay đổi; áp dụng không tự phân tích.</p>`}`;
      }
      function extractURLs(text) {
        return [
          ...new Set(
            (text.match(/https?:\/\/[^\s<>"'\u201c\u201d]+/gi) || []).map((u) =>
              u.replace(/[.,;!?)]*$/, ""),
            ),
          ),
        ].map((url) => ({ url, selected: true }));
      }
      function extractionURLChoices(urls) {
        return urls.length
          ? `<fieldset><legend>URL sẽ dùng</legend>${urls.map((u, i) => `<label class="check-line"><input type="checkbox" data-extract-url="${i}" data-url="${esc(u.url)}" ${u.selected !== false ? "checked" : ""}>${esc(u.url)}</label>`).join("")}</fieldset>`
          : '<p class="fine-print">Không có URL trích được. Không tự tạo URL từ nội dung không rõ.</p>';
      }
      function applyExtraction(id, skip = false) {
        const e = itemById(id);
        if (!e?.extraction) return;
        const text = $("extraction-text")?.value || "",
          selected = $("extraction-selection")
            ? $("extraction-selection").value.trim()
            : text.trim();
        const error = validateSource("text", selected);
        if (!skip && (!selected || error)) {
          const node = document.createElement("p");
          node.className = "inline-info error";
          node.textContent = error || "Cần nội dung trước khi áp dụng.";
          $("inspector").querySelector(".inspector-body").prepend(node);
          return;
        }
        const urls = Array.from(
          document.querySelectorAll("[data-extract-url]"),
        ).map((el) => ({ url: el.dataset.url, selected: el.checked }));
        e.extraction = {
          ...e.extraction,
          text,
          selectedText: skip ? "" : selected,
          urls,
          applied: !skip,
          skipped: skip,
          source_provenance: "user_edited",
          revision: (e.extraction.revision || 0) + 1,
        };
        e.version++;
        e.status = "ready";
        current().draftVersion++;
        current().inputMode = "draft";
        current().chatOpen = false;
        if (!skip)
          for (const u of urls.filter((u) => u.selected)) {
            const error = validateSource("url", u.url);
            if (error) continue;
            addEvidence("url", new URL(u.url).hostname, u.url, {
              origin: e.id,
              source_provenance:
                e.kind === "image" ? "ocr_extracted" : "transcript_extracted",
            });
          }
        render();
        setPanel("evidence");
      }
      function makeJobs(items) {
        const jobs = [];
        const seen = new Map();
        const add = (e, kind, capability, label, fromExtraction = false) => {
          let key =
            capability +
            ":" +
            (kind === "url" ? canonicalURL(e.content) : e.id + ":" + e.version);
          if (seen.has(key)) {
            seen.get(key).sourceIds.push(e.id);
            return;
          }
          const j = {
            id: uid("task"),
            kind,
            capability,
            label: label + " · " + e.name,
            icon: KIND[kind]?.[0] || "file",
            sourceIds: [e.id],
            status: "queued",
            reason: "Nguồn và phiên bản đã khóa.",
            finding: "",
            level: "",
            needle: "",
            fromExtraction,
            profile: capability + "/fixture-1",
            score: null,
            scoreSemantics: "Mức ordinal của fixture; không phải xác suất.",
            source_provenance: fromExtraction
              ? e.extraction?.source_provenance
              : e.source_provenance,
          };
          jobs.push(j);
          seen.set(key, j);
        };
        for (const e of items) {
          if (["text", "url", "html"].includes(e.kind))
            add(
              e,
              e.kind,
              e.kind === "html" ? "page-content" : e.kind,
              e.kind === "url"
                ? "Kiểm tra URL"
                : e.kind === "html"
                  ? "Nội dung HTML"
                  : "Nội dung văn bản",
            );
          if (["audio", "video", "image"].includes(e.kind)) {
            if (e.kind === "audio" || e.kind === "video")
              add(e, "audio", "voice-forgery", "Tín hiệu giọng giả");
            if (e.kind === "video")
              add(e, "video", "visual-forgery", "Tín hiệu hình ảnh video");
            add(
              e,
              "text",
              e.kind === "image" ? "ocr" : "transcript",
              e.kind === "image" ? "Trích văn bản OCR" : "Transcript",
              true,
            );
            if (e.extraction?.applied)
              add(e, "text", "text", "Phân tích bản trích đã chọn", true);
          }
        }
        return jobs;
      }
      function completeJob(r, j) {
        if (
          j.sourceIds.some((id) => {
            const e = r.items.find((e) => e.id === id);
            return !e || e.removed || e.missing;
          })
        ) {
          j.status = "unavailable";
          j.level = "";
          j.finding = "";
          j.reason =
            "Nguồn không còn hợp lệ; không tạo kết quả mới từ nguồn đã xóa.";
          return;
        }
        if (
          ["allerror", "partialerror"].includes(r.scenario) &&
          (r.scenario === "allerror" || j === r.jobs.at(-1))
        ) {
          if (["queued", "running"].includes(j.status)) {
            j.status = "error";
            j.level = "";
            j.reason =
              "Tác vụ thất bại trong kịch bản mô phỏng; các kết quả độc lập được giữ nguyên.";
          }
          return;
        }
        if (["ocr", "transcript"].includes(j.capability)) {
          if (!["queued", "running"].includes(j.status)) return;
          const e = r.items.find((e) => e.id === j.sourceIds[0]);
          if (e?.extraction?.applied) {
            j.status = "done";
            j.finding =
              "Đã dùng bản trích được người dùng rà soát; không phải kết luận thật/giả media.";
            j.reason = "Bản trích và phiên bản được khóa.";
          } else {
            j.status = "abstained";
            j.reason =
              "Chưa có bản trích được áp dụng. Không đoán thay văn bản/tiếng nói.";
          }
          j.level = "";
          return;
        }
        baseCompleteJob(r, j);
        if (j.kind === "text" && j.fromExtraction)
          j.needle = "bảo toàn vốn 100%";
        j.score = null;
        if (j.capability === "visual-forgery" && j.finding)
          j.finding =
            "Fixture: phần hình ảnh video có tín hiệu cần xem lại; không kết luận danh tính.";
        if (j.capability === "voice-forgery" && j.finding)
          j.finding =
            "Fixture: phần giọng nói có tín hiệu cần xem lại; không xác nhận danh tính.";
      }
      function seedAgent(r) {
        baseSeedAgent(r);
        r.release = { ...DEMO_BUNDLE };
        r.agent.release = r.release.bundle;
        r.agent.sourceVersion = r.items
          .map((e) => e.id + ":" + e.version)
          .join("|");
        r.decisions = [];
        r.analysisBudget = { attempts: 0, limit: 1, status: "TEMPLATE" };
      }
      function captureDecision(r) {
        if (!r.agent?.baseline || r.agent.stale) return;
        const a = r.agent,
          signature = JSON.stringify([a.priority, a.answers, a.termination]);
        if (r.decisions.at(-1)?.signature === signature) return;
        r.decisions.push({
          id: uid("decision"),
          signature,
          priority: a.priority,
          baseline: a.baseline,
          revision: a.revision,
          facts: JSON.parse(JSON.stringify(a.facts)),
          answers: JSON.parse(JSON.stringify(a.answers)),
          rules: ruleResults(a.facts)
            .filter((x) => x.status === "MATCHED")
            .map((x) => x.id),
          termination: a.termination,
          release: { ...r.release },
        });
      }
      function routeAgent(r) {
        if (r.agent?.stale) {
          invalidateRun(r, "Nguồn không còn hợp lệ; giữ phần đã nhận chỉ đọc.");
          return;
        }
        baseRouteAgent(r);
        captureDecision(r);
      }
      function beforeCompletionAnalyze(options = {}) {
        persistComposer();
        const s = current(),
          value = s.composer.trim();
        let kind = /^https?:\/\/\S+$/i.test(value) ? "url" : "text";
        const error = value && validateSource(kind, value);
        if (error) {
          notice(error);
          return;
        }
        if (s.expired) {
          notice(
            "Phiên cũ đã hết hạn xử lý. Tạo phiên mới từ dữ liệu còn trên thiết bị hoặc bắt đầu lại.",
            "EXPIRED",
          );
          return;
        }
        if (
          s.runs.some(
            (r) =>
              ["submitting", "reconciling"].includes(r.status) &&
              r.inputVersion === s.draftVersion &&
              !value,
          )
        ) {
          notice(
            "Yêu cầu của bản dữ liệu này đang được tiếp nhận. Theo dõi hoặc đối soát cùng lượt, không gửi lại.",
            "IDEMPOTENCY_CONFLICT",
          );
          return;
        }
        if (workspace.errorScenario === "capacity") {
          notice(
            "Hệ thống mẫu chưa nhận tác vụ vì hết năng lực xử lý. Bản nháp được giữ; thử lại theo chủ đích.",
            "CAPACITY_REJECTED",
          );
          return;
        }
        if (workspace.errorScenario === "idempotency") {
          notice(
            "Cùng request key nhưng nội dung khác. Chọn bản nháp hiện hành và tạo yêu cầu mới.",
            "IDEMPOTENCY_CONFLICT",
          );
          return;
        }
        const items = options.items || s.evidence;
        for (const e of items.filter(
          (e) => e.selected !== false && !e.missing && !e.removed,
        )) {
          const err = validateSource(
            e.kind,
            e.content || "",
            e.sourceURL || "",
          );
          if (err) {
            e.status = "invalid";
            e.error = err;
          }
        }
        if (items.some((e) => e.status === "validating")) {
          notice(
            "Đang kiểm tra khả năng đọc media. Có thể bỏ chọn nguồn đang chờ để dùng các nguồn khác.",
          );
          return;
        }
        s.uiError = null;
        const before = s.runs.length;
        baseAnalyze(options);
        if (s.runs.length > before) {
          const r = s.runs.at(-1);
          r.requestKey = uid("request");
          r.evidenceDigest = r.items
            .map((e) => e.id + ":" + e.version)
            .join("|");
          r.created = Date.now();
          render();
        }
      }
      function resultDetails(r) {
        const a = r.agent,
          unknown = AGENT_QUESTIONS.filter(
            (q) =>
              a?.topics?.some((t) => q.topics?.includes(t)) &&
              !["boolean"].includes(typeof a.facts[q.fact]?.value),
          );
        return `<section class="result-details"><h4>Phạm vi và căn cứ</h4>${r.jobs
          .map(
            (j) =>
              `<div class="detail-finding"><b>${esc(j.label)}</b><p>${esc(j.finding || j.reason || "Chưa có nhận định.")}</p><p>${badge({ done: "Đã xử lý", degraded: "Có giới hạn", abstained: "Chưa đủ căn cứ", error: "Lỗi", unavailable: "Không hỗ trợ", running: "Đang chạy", queued: "Đang chờ", cancelled: "Đã dừng", expired: "Hết hạn" }[j.status] || j.status)} · ${esc(j.capability || j.kind)}</p>${j.level ? `<p>Mức riêng của mô hình: <b>${esc(riskText(j.level))}</b>. Điểm số: không có trong fixture này; không tạo giá trị giả.</p>` : "<p>Không có mức/điểm thay cho phần chưa biết hoặc tác vụ trích xuất.</p>"}<small>${esc(j.profile || r.modelVersion)} · ${esc(j.scoreSemantics || "Không có score profile được cung cấp")}</small><div>${j.sourceIds
                .map((id) => {
                  const e = r.items.find((e) => e.id === id);
                  return e ? sourceCitation(e, r.id, j.id) : "";
                })
                .join("")}</div></div>`,
          )
          .join("")}<h4>Phần chưa kiểm tra / chưa biết</h4><ul>${r.jobs
          .filter((j) => !["done", "degraded"].includes(j.status))
          .map(
            (j) =>
              `<li>${esc(j.label)}: ${esc(j.reason || "Chưa kết thúc")}</li>`,
          )
          .join("")}${r.items
          .filter(
            (e) =>
              e.kind === "url" &&
              !r.items.some(
                (h) =>
                  h.kind === "html" &&
                  canonicalURL(h.sourceURL || "") === canonicalURL(e.content),
              ),
          )
          .map(
            (e) =>
              `<li>${esc(e.name)}: chưa có HTML, chưa kiểm tra nội dung trang.</li>`,
          )
          .join("")}${
          unknown
            .slice(0, 4)
            .map(
              (q) =>
                `<li>${esc(q.fact)}: chưa biết, không đồng nghĩa an toàn.</li>`,
            )
            .join("") ||
          "<li>Không có mục thiếu bổ sung được xác định ở phần này. Kết quả vẫn chỉ có phạm vi của nguồn đã chọn.</li>"
        }</ul>${a?.answers?.length ? `<h4>Lời bạn đã bổ sung · chưa xác minh</h4>${a.answers.map((x) => `<p>${esc(AGENT_QUESTIONS.find((q) => q.id === x.questionId)?.text || x.questionId)}<br><b>${esc({ yes: "Có", no: "Không", unknown: "Không chắc", skip: "Bỏ qua" }[x.answer])}</b></p>`).join("")}` : ""}<details><summary>Baseline, quyết định và phiên bản</summary><p>Baseline: ${esc(riskText(a?.baseline))} · Hiện tại: ${esc(riskText(a?.priority))}. ModelResult không bị đổi.</p><pre>${esc(JSON.stringify(r.release || { model: r.modelVersion }, null, 2))}</pre>${btn("Đối chiếu trước / sau kiểm chứng", "compare-decision", `data-run="${r.id}"`, "small")}</details><details><summary>Diễn đạt và ngân sách phân tích</summary><p>${r.analysisBudget?.attempts || 0}/1 lần thử cloud cho toàn lượt. ${esc(r.explanation || "Đang dùng template có căn cứ.")}</p>${!activeSaved ? btn("Thử nhánh diễn đạt cloud", "cloud-explain", `data-run="${r.id}"`, "small") : ""}</details></section>`;
      }
      function beforeCompletionRenderCheck(s) {
        const r = selectedRun(s);
        if (r) {
          captureDecision(r);
          if (
            r.agent?.stale &&
            ["asking", "evaluating", "ready", "continue"].includes(
              r.agent.state,
            )
          )
            invalidateRun(r);
        }
        let html = baseRenderCheck(s);
        if (r && !s.chatOpen) {
          const matched = ruleResults(r.agent?.facts || {}).find(
            (x) => x.status === "MATCHED",
          );
          if (matched) {
            const source = r.items.find((e) =>
              Object.values(r.agent.facts).some((f) => f.sourceId === e.id),
            );
            if (source)
              html = html.replace(
                "<b>Lý do nổi bật</b>",
                "<b>Lý do nổi bật</b>" + sourceCitation(source, r.id),
              );
          }
          if (r.agent?.stale)
            html =
              '<div class="inline-info error">Phiên kiểm chứng không còn hiệu lực. Không nhận đáp án; phần đã có chỉ để xem. ' +
              btn(
                "Tạo kiểm tra từ nguồn hiện hành",
                "draft-open",
                "",
                "small",
              ) +
              "</div>" +
              html;
        }
        if (r && !s.following && isActive(r))
          html =
            '<div class="inline-info amber">Đã ngừng theo dõi; chưa xác nhận dừng tác vụ. ' +
            btn("Theo dõi lại", "follow", "", "small") +
            "</div>" +
            html;
        if (s.uiError)
          html =
            `<div class="inline-info error" role="alert"><b>${esc(s.uiError.code)}</b><p>${esc(s.uiError.text)}</p>${btn("Đã hiểu", "dismiss-error", "", "small ghost")}${["CAPACITY_REJECTED", "IDEMPOTENCY_CONFLICT"].includes(s.uiError.code) ? btn("Về bản nháp", "draft-open", "", "small") : ""}</div>` +
            html;
        return html;
      }
      function beforeCompletionRenderComposer() {
        baseRenderComposer();
        if (view === "check" && current().expired) {
          if (selectedRun()) $("composer-wrap").hidden = true;
          else {
            $("composer-wrap").hidden = false;
            $("composer-wrap").innerHTML = btn(
              "Tạo phiên mới từ dữ liệu còn trên máy",
              "new-case",
              "",
              "primary",
            );
          }
        }
      }
      function recoverCase() {
        persistComposer();
        const old = current(),
          items = old.evidence
            .filter((e) => !e.missing && !e.removed)
            .map(snapshotItem),
          draft = old.chatOpen ? old.analysisDraft || "" : old.composer;
        const s = createSession();
        s.title = old.title + " · phiên mới";
        s.evidence = items.map((e) => ({ ...e, id: uid("source") }));
        s.draftVersion = 1;
        s.composer = draft;
        setView("check");
      }
      function progressPanel(r, s) {
        return (
          baseProgressPanel(r, s) +
          `<details><summary>Phạm vi tác vụ và yêu cầu</summary><p>Mỗi capability có trạng thái riêng. Transcript/OCR không có điểm rủi ro; giọng giả và hình ảnh video là hai tác vụ khác.</p><p>Request: ${esc(r.requestKey || "đang cấp")} · ${esc(r.release?.bundle || DEMO_BUNDLE.bundle)}</p></details>`
        );
      }
      function renderAgentActions(s,r){
        if(!r)return '<p>Chưa có kết quả để chọn hướng dẫn.</p>';
        const n=nextStepFor(r),state=s.actions[r.id]||'not_done';
        return `<div class="overlay-title">Hướng dẫn theo kết quả lần ${r.number}</div><h3>${esc(n.title)}</h3><p>${esc(n.text)}</p><ol class="recommended-steps">${n.steps.map(t=>`<li>${esc(t)}</li>`).join('')}</ol><div class="row-actions">${btn('Đọc hướng dẫn theo tình huống','article',`data-id="${n.guide}"`,'primary')}</div><label for="action-status">Bạn đã thực hiện bước kiểm chứng chưa?</label><select id="action-status" data-run="${r.id}"><option value="not_done" ${state==='not_done'?'selected':''}>Chưa làm</option><option value="done" ${state==='done'?'selected':''}>Đã làm</option><option value="help" ${state==='help'?'selected':''}>Cần hỗ trợ</option></select><p class="fine-print">Lời bạn tự báo cáo không đổi cảnh báo hoặc điểm mô hình.</p><details><summary>Tôi đã cung cấp thông tin hoặc làm theo yêu cầu</summary><p>Chọn hướng dẫn theo điều đã xảy ra; không cần phân tích lại.</p>${btn('Hướng dẫn theo sự việc','urgent','','small')}</details><div class="row-actions">${btn('Về kết quả','close-panel','','small ghost')}${btn('Hỏi trợ lý về kết quả','chat-open',`data-run="${r.id}"`,'small ghost')}</div>`;
      }
      function renderHistory() {
        let html = baseRenderHistory();
        if (historyQuery) {
          const extra = savedRecords.filter(
            (r) =>
              !r.title.toLowerCase().includes(historyQuery.toLowerCase()) &&
              JSON.stringify([
                r.evidence.map((e) => e.name),
                r.runs.map((x) => "lần " + x.number),
              ])
                .toLowerCase()
                .includes(historyQuery.toLowerCase()),
          );
          if (extra.length)
            html += `<section class="note-card"><h3>Tìm thấy theo nguồn / lần kiểm tra</h3>${extra.map((r) => btn(esc(r.title), "open-saved", `data-id="${r.id}"`, "small")).join("")}</section>`;
        }
        return html;
      }
      function renderCompare() {
        const s = compareContext(),
          r = selectedRun(s);
        if (workspace.compareMode !== "decisions")
          return (
            `<div class="row-actions">${btn("So sánh hai lượt", "compare-runs", "", "small")}${btn("Baseline và các quyết định của lượt đang chọn", "compare-decision", `data-run="${r?.id || ""}"`, "small")}</div>` +
            baseRenderCompare()
          );
        if (!r) return "<p>Chưa có lượt kiểm tra.</p>";
        captureDecision(r);
        const decisions = r.decisions || [];
        return `<div class="page-title"><h1>Trước / sau kiểm chứng · lần ${r.number}</h1>${btn("Về kết quả", "nav", 'data-view="check"', "primary")}</div><p>Điểm/mức từng mô hình được giữ nguyên. Khác biệt dưới đây đến từ facts và policy; không phải kiểm định chất lượng mô hình.</p><div class="compare-grid"><section class="note-card"><h3>Baseline đã khóa</h3><p>${esc(riskText(r.agent?.baseline))}</p>${r.jobs.map((j) => `<p>${esc(j.label)}: ${esc(j.level ? riskText(j.level) : "Không có mức rủi ro")}</p>`).join("")}</section><section class="note-card"><h3>Quyết định đang chọn</h3><select id="decision-choice">${decisions.map((d, i) => `<option value="${i}" ${i === (r.selectedDecision ?? decisions.length - 1) ? "selected" : ""}>Quyết định ${i + 1} · ${esc(riskText(d.priority))}</option>`).join("")}</select>${decisionDetail(decisions[r.selectedDecision ?? decisions.length - 1], r)}</section></div>${btn("So sánh hai lượt khác", "compare-runs", "", "small")}`;
      }
      function decisionDetail(d, r) {
        return d
          ? `<p>Mức chung: <b>${esc(riskText(d.priority))}</b></p><p>Luật khớp: ${esc(d.rules?.join(", ") || "Không có thêm")}</p><p>${esc(d.reason || d.termination || "Quyết định theo thông tin hiện có")}</p>${Object.entries(
              d.facts || {},
            )
              .map(
                ([k, f]) =>
                  `<p>${esc(k)}: ${f.value === null ? "Chưa biết" : f.value ? "Có" : "Không"} · ${esc(f.provenance || "Không có nguồn")}</p>`,
              )
              .join(
                "",
              )}<pre>${esc(JSON.stringify(d.release || r.release || {}, null, 2))}</pre>${r.items.map((e) => sourceCitation(e, r.id)).join("")}`
          : "<p>Chưa có quyết định hợp lệ.</p>";
      }
      function beforeCompletionUpdateRecordPreview(s = previewRecord || context()) {
        baseUpdateRecordPreview(s);
        if ($("record-preview") && $("save-results")?.checked)
          $("record-preview").textContent +=
            "\nĐáp án kiểm chứng sẽ lưu:\n" +
            s.runs
              .map(
                (r) =>
                  "Lần " +
                  r.number +
                  ": " +
                  (r.agent?.answers || [])
                    .map((x) => x.questionId + "=" + x.answer)
                    .join(", "),
              )
              .join("\n");
      }
      async function beforeCompletionMakeRecord(s, opts) {
        const record = await baseMakeRecord(s, opts);
        for (const rr of record.runs) {
          const r = s.runs.find((x) => x.id === rr.id);
          rr.release = r.release;
          rr.decisions = JSON.parse(JSON.stringify(r.decisions || []));
          rr.analysisBudget = r.analysisBudget;
          for (const j of rr.jobs) {
            const orig = r.jobs.find((x) => x.id === j.id);
            Object.assign(j, {
              capability: orig.capability,
              fromExtraction: orig.fromExtraction,
              profile: orig.profile,
            });
          }
        }
        record.actions = opts.results ? { ...s.actions } : {};
        return record;
      }
      async function serializeItem(e, includeSources) {
        const x = await baseSerializeItem(e, includeSources);
        x.source_provenance = e.source_provenance;
        return x;
      }
      function beforeCompletionSafeRecord(raw) {
        for (const e of [
          ...(raw.evidence || []),
          ...(raw.runs || []).flatMap((r) => r.items || []),
        ]) {
          if (!e.missing && !e.removed && e.content) {
            const error = validateSource(
              e.kind,
              String(e.content),
              String(e.sourceURL || ""),
            );
            if (error) throw new Error(error);
          }
        }
        const clean = baseSafeRecord(raw);
        for (const [items, original] of [
          [clean.evidence, raw.evidence],
          ...clean.runs.map((r, i) => [r.items, raw.runs[i].items]),
        ])
          for (const e of items) {
            const o = original.find((x) => x.id === e.id) || {};
            e.sourceURL = String(o.sourceURL || "").slice(0, 2048);
            e.source_provenance = [
              "raw_text",
              "static_html",
              "user_supplied",
              "ocr_extracted",
              "transcript_extracted",
              "user_report",
              "user_edited",
            ].includes(o.source_provenance)
              ? o.source_provenance
              : "user_supplied";
            if (e.extraction) {
              e.extraction.selectedText = String(
                o.extraction?.selectedText ?? e.extraction.text,
              );
              e.extraction.source_provenance = "user_edited";
            }
          }
        for (const r of clean.runs) {
          const orig = raw.runs.find((x) => x.id === r.id);
          r.release =
            orig.release && typeof orig.release === "object"
              ? Object.fromEntries(
                  Object.keys(DEMO_BUNDLE).map((k) => [
                    k,
                    String(orig.release[k] || "").slice(0, 100),
                  ]),
                )
              : null;
          r.decisions = Array.isArray(orig.decisions)
            ? orig.decisions
                .slice(0, 10)
                .map((d) => ({
                  id: String(d.id || "").slice(0, 100),
                  priority: ["high", "medium", "low", "none"].includes(
                    d.priority,
                  )
                    ? d.priority
                    : "none",
                  facts: cleanSavedAgent({ facts: d.facts })?.facts || {},
                  rules: Array.isArray(d.rules)
                    ? d.rules.filter((x) => AGENT_RULES.some((r) => r.id === x))
                    : [],
                  release: r.release,
                  termination: String(d.termination || "").slice(0, 100),
                }))
            : [];
          for (const j of r.jobs) {
            const o = orig.jobs.find((x) => x.id === j.id) || {};
            j.capability = String(o.capability || j.kind).slice(0, 60);
            j.fromExtraction = !!o.fromExtraction;
            j.profile = String(o.profile || "fixture-1").slice(0, 100);
          }
        }
        clean.actions = Object.fromEntries(
          Object.entries(raw.actions || {}).filter(
            ([id, v]) =>
              clean.runs.some((r) => r.id === id) &&
              ["done", "not_done", "help"].includes(v),
          ),
        );
        return clean;
      }
      function redact(text) {
        return String(text || "")
          .replace(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi, "[email]")
          .replace(
            /(?:otp|mật khẩu|password)\s*[:=]?\s*\S+/gi,
            "[credential đã che]",
          )
          .replace(/<[^>]*>/g, "[HTML đã bỏ]")
          .replace(/\b\d{5,}\b/g, "[chuỗi số]")
          .replace(/https?:\/\/[^\s]+/g, "[URL]")
          .slice(0, 800);
      }
      function cloudState() {
        const s = current();
        return (
          s.cloud ||
          (s.cloud = {
            provider: "local",
            purpose: "chat",
            consents: {},
            turns: 0,
            turnLimit: 8,
            tokenLimit: 4000,
            tokens: 0,
            scenario: "ok",
            log: [],
          })
        );
      }
      function cloudAllowed(purpose) {
        return cloudState().consents[purpose] === "allowed";
      }
      function openCloud(purpose = "chat", callback = null, preview = null) {
        workspace.cloudPending = callback;
        const c = cloudState();
        c.purpose = purpose;
        c.preview =
          preview ??
          redact(
            purpose === "chat"
              ? current().composer
              : purpose === "explanation"
                ? JSON.stringify({
                    run: selectedRun()?.id,
                    priority: selectedRun()?.agent?.priority,
                    reason:
                      selectedRun()?.agent?.lastUpdate ||
                      "Decision và giới hạn",
                  })
                : guideQuery || "Từ khóa kiểm chứng",
          );
        closeDialog();
        setView("cloud");
      }
      function renderCloud() {
        const c = cloudState(),
          purpose = c.purpose;
        return `<div class="page-title"><div><div class="eyebrow">SC-18 · Đồng ý theo mục đích</div><h1>Sử dụng cloud</h1></div>${btn("Về kết quả / phiên", "cloud-back", "", "small")}</div><div class="inline-info">Hồ sơ provider dưới đây hoàn toàn mô phỏng, không đại diện một dịch vụ thật. Không có dữ liệu nào rời file HTML.</div><label for="cloud-purpose">Mục đích</label><select id="cloud-purpose">${[
          ["chat", "Trả lời chat"],
          ["explanation", "Diễn đạt kết quả phân tích"],
          ["embedding", "Tìm nguồn tham khảo bằng embedding"],
        ]
          .map(
            ([v, t]) =>
              `<option value="${v}" ${purpose === v ? "selected" : ""}>${t}</option>`,
          )
          .join(
            "",
          )}</select><label for="cloud-provider">Phương án</label><select id="cloud-provider"><option value="local" ${c.provider === "local" ? "selected" : ""}>Local / template</option><option value="demo-cloud" ${c.provider === "demo-cloud" ? "selected" : ""}>Cloud thử nghiệm · mô phỏng</option></select><section class="note-card"><h3>Phạm vi cho phép</h3><p>Provider profile: demo-cloud-1 · region: vùng thử nghiệm mô phỏng · không retention/training trong fixture. Bản sản phẩm phải cấu hình chính sách provider thật trước khi sử dụng.</p><p>Payload: chỉ đoạn đã rà soát và giảm định danh, cùng decision có cấu trúc; không raw media, HTML hoặc credential. Preview không bảo đảm loại được mọi dữ liệu nhạy cảm, bạn cần rà soát trước khi chọn.</p><label for="cloud-preview">Đoạn tối thiểu sẽ dùng</label><textarea id="cloud-preview" rows="4">${esc(c.preview ?? redact(current().chatOpen ? current().composer : selectedRun()?.agent?.lastUpdate || "Tóm tắt quyết định và giới hạn; không kèm nguồn gốc."))}</textarea><label class="check-line"><input type="checkbox" id="cloud-reviewed">Tôi đã rà soát đoạn preview và hiểu phạm vi của mục đích này</label><p>Trạng thái: <b>${esc(c.consents[purpose] || "Chưa cho phép")}</b>. Consent này không bao gồm lưu hồ sơ, feedback hoặc train.</p><div class="row-actions">${btn("Cho phép phạm vi này", "cloud-allow", "", "primary")}${btn("Dùng local / template", "cloud-deny", "", "ghost")}${c.consents[purpose] === "allowed" ? btn("Thu hồi cho phép", "cloud-revoke", "", "ghost") : ""}</div></section><details><summary>Ngân sách và trạng thái provider để thử</summary><p>Phân tích: tối đa 1 attempt cho toàn assessment. Chat: tối đa 1 attempt/turn; profile demo giới hạn ${c.turnLimit} lượt, ${c.tokenLimit} token quy ước/phiên; embedding quota riêng. Đây là cấu hình mô phỏng, không phải số đo hay quota sản phẩm đã chốt.</p><label for="provider-scenario">Kịch bản</label><select id="provider-scenario">${[
          ["ok", "Trả lời có căn cứ"],
          ["timeout", "Timeout"],
          ["invalid", "Schema/citation không hợp lệ"],
          ["quota", "Hết quota"],
          ["blocked", "Provider bị policy chặn"],
        ]
          .map(
            ([v, t]) =>
              `<option value="${v}" ${c.scenario === v ? "selected" : ""}>${t}</option>`,
          )
          .join(
            "",
          )}</select>${btn("Thử truy hồi tri thức", "knowledge-retrieve", "", "small")}<pre>${esc(JSON.stringify(c.log, null, 2))}</pre></details>`;
      }
      function cloudGrant(allow) {
        const c = cloudState();
        if (
          allow &&
          (!$("cloud-reviewed").checked || !$("cloud-preview").value.trim())
        ) {
          notice(
            "Cần rà soát preview và đánh dấu xác nhận trước khi cho phép.",
            "CLOUD_DENIED",
          );
          return;
        }
        c.preview = redact($("cloud-preview").value);
        const useCloud = allow && c.provider === "demo-cloud";
        c.consents[c.purpose] = useCloud ? "allowed" : "denied";
        if (!useCloud) c.provider = "local";
        const cb = workspace.cloudPending;
        workspace.cloudPending = null;
        setView("check");
        if (cb && useCloud) cb();
      }
      function explainCloud(r) {
        if (!r || isActive(r))
          return notice(
            "Chỉ diễn đạt sau khi có quyết định hiện hành.",
            "WAIT_RESULTS",
          );
        if (!cloudAllowed("explanation"))
          return openCloud("explanation", () => explainCloud(r));
        r.analysisBudget ||= { attempts: 0, limit: 1 };
        if (r.analysisBudget.attempts >= 1)
          return notice(
            "Đã dùng một lần thử cho assessment này; giữ template, không retry ngầm.",
            "BUDGET_EXHAUSTED",
          );
        const c = cloudState();
        if (c.scenario === "blocked")
          return notice(
            "Provider bị chặn. Chưa gọi; giữ template.",
            "CLOUD_DENIED",
          );
        r.analysisBudget.attempts++;
        r.analysisBudget.status =
          c.scenario === "ok" ? "GROUNDED_FIXTURE" : "FALLBACK";
        r.explanation =
          c.scenario === "ok"
            ? "Diễn đạt fixture từ decision " +
              riskText(r.agent.priority) +
              ": xem đúng nguồn trước khi làm theo."
            : "Provider " +
              c.scenario +
              " trong mô phỏng; dùng template của quyết định, không thay mức cảnh báo.";
        c.log.push({
          purpose: "explanation",
          run: r.id,
          status: r.analysisBudget.status,
          attempt: 1,
        });
        render();
      }
      function knowledgeDialog(id = "norton") {
        const source = SOURCES[id];
        if (!source) return;
        dialog(
          "Nguồn tham khảo · không phải bằng chứng của ca",
          `<h3>${esc(source.title)}</h3><p>Publisher: ${id === "ftc" ? "FTC" : "Norton"} · version corpus: guides/demo-1 · trạng thái: ${workspace.knowledgeState === "active" ? "ACTIVE trong corpus mô phỏng" : "ĐÃ RÚT / không dùng cho query mới"}.</p><p>Phạm vi: ${id === "ftc" ? "Hướng dẫn của Mỹ; không mặc định áp dụng hotline hoặc quy định cho Việt Nam." : "Hướng dẫn tham khảo chung; cần đối chiếu hoàn cảnh và khu vực."}</p><p>Chưa khai báo thời hạn hiệu lực thực tế trong fixture; không trình bày là nguồn đã được rà soát pháp lý.</p>${refLink(id)}<p class="fine-print">KnowledgeItem giải thích cách kiểm chứng, không chứng minh sự kiện trong nội dung của bạn.</p>`,
        );
      }
      function refLink(key) {
        const s = SOURCES[key];
        return s
          ? `<button class="citation" data-action="knowledge-open" data-id="${esc(key)}">${icon("book")}${esc(s.title)}${workspace.knowledgeState !== "active" ? " · nguồn đã rút" : ""}</button>`
          : "";
      }
      function externalKnowledgeLink(key) {
        const s = SOURCES[key];
        return s
          ? `<a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">Mở nguồn gốc khi bạn chọn ${icon("external")}</a>`
          : "";
      }
      function sendChat(forceText, forceSuccess = false) {
        const s = current();
        if (!s.chatOpen) enterChat();
        persistComposer();
        const text = String(forceText ?? s.composer).trim();
        if (!text || s.assistantBusy) return;
        if ([...text].length > 12000)
          return notice("Câu hỏi vượt 12.000 ký tự; nội dung được giữ để sửa.");
        if (s.expired)
          return notice(
            "Phiên đã hết hạn. Đọc kết quả đã nhận hoặc tạo phiên mới để hỏi tiếp.",
            "EXPIRED",
          );
        const c = cloudState(),
          cloud = c.provider === "demo-cloud";
        if (cloud && !cloudAllowed("chat"))
          return openCloud(
            "chat",
            () => sendChat(text, forceSuccess),
            redact(text),
          );
        if (
          cloud &&
          (c.scenario === "quota" ||
            c.turns >= c.turnLimit ||
            c.tokens + text.length > c.tokenLimit)
        ) {
          addMessage(
            "assistant",
            "Đã hết ngân sách chat mô phỏng. Kết quả phân tích không bị ảnh hưởng; có thể dùng hướng dẫn local/template.",
            { runId: selectedRun()?.id },
            s,
          );
          s.uiError = {
            code: "CHAT_QUOTA",
            text: "Không gọi thêm provider. Đổi local trong Quyền riêng tư / cloud hoặc xem hướng dẫn.",
          };
          render();
          return;
        }
        if (cloud && c.scenario === "blocked") {
          s.uiError = {
            code: "CLOUD_DENIED",
            text: "Policy chặn provider. Không có call; chuyển local/template để tiếp tục.",
          };
          render();
          return;
        }
        if (cloud) {
          c.turns++;
          c.tokens += text.length;
          c.log.push({
            purpose: "chat",
            turn: c.turns,
            attempts: 1,
            status: c.scenario,
          });
        }
        if (
          workspace.knowledgeState !== "active" ||
          workspace.errorScenario === "rag-no-match"
        ) {
          s.composer = "";
          if ($("composer-input")) $("composer-input").value = "";
          addMessage("user", text, {}, s);
          addMessage(
            "assistant",
            "Không có nguồn tham khảo còn hợp lệ phù hợp với câu hỏi trong fixture. Có thể đổi từ khóa hoặc đọc kết quả có sẵn; không dùng top-k không liên quan.",
            { runId: selectedRun()?.id },
            s,
          );
          render();
          return;
        }
        if (cloud && ["timeout", "invalid"].includes(c.scenario)) {
          s.composer = "";
          if ($("composer-input")) $("composer-input").value = "";
          addMessage("user", text, {}, s);
          addMessage(
            "assistant",
            c.scenario === "timeout"
              ? "Provider timeout trong mô phỏng. Dùng template: đối chiếu nguồn gửi qua kênh độc lập đã biết."
              : "Câu trả lời mẫu bị loại vì schema/citation không hợp lệ. Dùng template có nguồn, không hiển thị output sai.",
            { runId: selectedRun()?.id, knowledge: "norton" },
            s,
          );
          render();
          return;
        }
        baseSendChat(text, forceSuccess);
      }
      function previewChatSource(messageId) {
        const m = current().messages.find((x) => x.id === messageId);
        if (!m) return;
        dialog(
          "Xem trước nội dung đưa vào bản nháp",
          `<p>Chưa tự phân tích và chưa coi đây là FactObservation. Thông tin chỉ thành nguồn mới khi bạn xác nhận.</p><textarea id="chat-source-preview" rows="6">${esc(m.text)}</textarea><p>Nếu đang có câu hỏi kiểm chứng, bạn có thể giữ nội dung ở chat và trả lời bằng Có/Không/Không chắc/Bỏ qua tại câu hiện hành.</p>`,
          {
            submitText: "Thêm vào bản nháp",
            onSubmit: () => {
              const text = $("chat-source-preview").value.trim(),
                kind = /^https?:\/\/\S+$/i.test(text) ? "url" : "text",
                error = validateSource(kind, text);
              if (!text || error) return formError(error || "Cần nội dung.");
              leaveChat("draft");
              addEvidence(kind, "Nguồn từ hội thoại", text, {
                source_provenance: "user_report",
              });
              closeDialog();
              render();
              setPanel("evidence");
            },
          },
        );
      }
      function privacyDialog() {
        basePrivacyDialog();
        $("modal")
          .querySelector(".modal-content")
          .insertAdjacentHTML(
            "beforeend",
            `<div class="row-actions">${btn("Xem và quản lý cloud consent", "cloud-open", "", "small")}${btn("Môi trường thử theo vai trò", "role-open", "", "small")}</div>`,
          );
      }
      function roleDialog() {
        dialog(
          "Môi trường thử theo vai trò",
          `<p>Đây là bộ chọn vai trò mô phỏng để kiểm thử UI v0.9; không phải cơ chế xác thực/phân quyền thật. Research, Knowledge Admin và Operations là các luồng giao diện minh họa, chưa chứng minh backend, mô hình hoặc quy trình phát hành đã triển khai.</p><label for="demo-role">Không gian</label><select id="demo-role"><option value="product">Người dùng sản phẩm</option><option value="research">Research Workspace</option><option value="knowledge">Knowledge Admin</option><option value="ops">MLOps / Operations</option></select><label for="demo-actor">Danh tính thử</label><select id="demo-actor"><option value="preparer">Người chuẩn bị</option><option value="reviewer">Người duyệt độc lập</option><option value="operator">Người vận hành</option></select>`,
          {
            submitText: "Mở không gian theo vai trò",
            onSubmit: () => {
              workspace.role = $("demo-role").value;
              workspace.actor = $("demo-actor").value;
              closeDialog();
              setView(workspace.role === "product" ? "check" : workspace.role);
            },
          },
        );
        $("demo-role").value = workspace.role;
        $("demo-actor").value = workspace.actor;
      }
      function beforeCompletionRenderSidebar() {
        if (workspace.role === "product") {
          baseRenderSidebar();
          return;
        }
        $("sidebar").innerHTML =
          `<div class="brand workspace-brand"><span class="brandmark">${icon("shield")}</span><strong>MFI · không gian theo vai trò</strong></div><p class="fine-print">${esc(workspace.role)} · ${esc(workspace.actor)}<br>Không dùng dữ liệu người dùng để giả lập release hoặc nghiên cứu.</p><div class="nav">${btn("Không gian hiện tại", "workspace-home", "", "small")}${btn("Đổi vai trò thử", "role-open", "", "small")}${btn("Về sản phẩm", "role-product", "", "small")}</div>`;
        $("sidebar").classList.toggle("mobile-open", mobileNav);
        $("nav-backdrop").classList.toggle("open", mobileNav);
      }
      function renderTop() {
        baseRenderTop();
        if (["cloud", "knowledge", "ops"].includes(view))
          $("topbar").querySelector(".top-title").textContent = {
            cloud: "Quyền riêng tư / Cloud",
            knowledge: "Knowledge Admin",
            ops: "MLOps / Operations",
          }[view];
      }
      function renderMenu() {
        baseRenderMenu();
        if (menuOpen)
          $("top-menu").insertAdjacentHTML(
            "beforeend",
            `<button data-action="cloud-open">Quyền riêng tư / cloud</button><button data-action="role-open">Môi trường thử theo vai trò</button><button data-action="error-lab">Thử các trạng thái lỗi</button>`,
          );
      }
      function auditEntry(type, action, reason = "") {
        workspace.audit.push({
          type,
          action,
          actor: workspace.actor,
          reason,
          sequence: workspace.audit.length + 1,
        });
      }
      function renderReleaseLab(type) {
        if (workspace.role !== type)
          return (
            "<p>Chọn đúng vai trò mô phỏng để mở không gian này.</p>" +
            btn("Chọn vai trò", "role-open", "", "primary")
          );
        const x = releaseLab[type],
          knowledge = type === "knowledge";
        return `<div class="research-banner">${knowledge ? "SC-19 · Knowledge Admin" : "SC-20 · MLOps / Operations"} · toàn bộ release, số liệu và kết quả kiểm tra là fixture</div><div class="page-title"><h1>${knowledge ? "Quản trị tri thức, rule và câu hỏi" : "Vận hành mô hình và chất lượng Agent"}</h1>${btn("Đổi người thao tác", "role-open", "", "small")}</div><section class="note-card"><p>Người thao tác: <b>${esc(workspace.actor)}</b> · Người chuẩn bị: ${x.preparedBy}</p><p>Active: ${esc(x.active)} · Previous/rollback target: ${esc(x.previous)} · Candidate: ${esc(x.candidate)}</p><p>Trạng thái: <b>${esc(x.state)}</b>${x.revoked ? " · Đã thu hồi" : ""}</p><div class="review-grid"><div><h3>${knowledge ? "Nguồn và diff" : "Artifact và profile"}</h3>${knowledge ? "<p>Corpus mẫu dùng metadata nguồn Norton/FTC. Mọi quyền tái sử dụng vẫn phải được người chuẩn bị xác nhận; không tự coi link public là quyền huấn luyện.</p><p>Diff fixture: 1 metadata nguồn; MR01–MR07 và Q01–Q10 không đổi. Giữ mapping đảo Q09, canonical groups và unknown semantics.</p>" : "<p>Model/preprocessing/profile: MODEL-demo-2 / PRE-demo-2 / PROFILE-demo-2. Hash fixture: DEMO-SHA256-MODEL-2 (không phải checksum artifact thật).</p><p>Train/validation/test: bộ manifest mô phỏng; group/domain/subject không chồng lấn trong báo cáo fixture. Threshold chọn bằng validation; không tự dùng feedback làm test label.</p>"}<p>Corpus/rule/question/model/profile versions pin trong bundle, không sửa run cũ.</p></div><div><h3>Kiểm tra tương thích</h3><p>${x.tests ? "PASS trong kịch bản mô phỏng" : "Chưa chạy smoke/replay mô phỏng"}</p><ul>${(knowledge ? ["Quyền nguồn, publisher, jurisdiction, checksum và hiệu lực", "Rule truth tables, Q09 inverse và câu hỏi lặp", "Corpus/index/embedding version tương thích", "Benign false alarms, no-match và citation"] : ["Artifact/config/preprocessing checksum", "Readiness, smoke/replay và rollback compatibility", "Coverage, benign false alarms và calibration report", "Resource, error/latency và Agent trace giảm PII"]).map((t) => `<li>${t}</li>`).join("")}</ul>${btn("Xem test report / manifest", "lab-report", `data-type="${type}"`, "small")}</div></div><label class="check-line"><input type="checkbox" id="lab-review-check">Tôi đã rà soát nguồn/quyền sử dụng, manifest và test report trong kịch bản mô phỏng</label><label for="lab-reason">Lý do quyết định</label><textarea id="lab-reason" rows="2" placeholder="Bắt buộc khi reject, thu hồi hoặc rollback">${esc(x.reason)}</textarea><div class="row-actions">${["rejected", "revoked", "rolled_back"].includes(x.state) ? btn("Chuẩn bị candidate mới", "lab-new", `data-type="${type}"`, "primary") : x.state === "candidate" ? btn("Chạy smoke / replay mô phỏng", "lab-test", `data-type="${type}"`, "primary") : x.state === "tested" ? btn("Gửi review", "lab-submit", `data-type="${type}"`, "primary") : x.state === "review" ? btn("Duyệt bản candidate", "lab-approve", `data-type="${type}"`, "primary") : x.state === "rollback_review" ? btn("Duyệt yêu cầu rollback", "lab-approve-rollback", `data-type="${type}"`, "primary") : x.state === "rollback_ready" ? btn("Thực hiện rollback đã duyệt", "lab-rollback", `data-type="${type}"`, "primary") : x.state === "ready" ? btn("Activate bản đã duyệt", "lab-activate", `data-type="${type}"`, "primary") : btn(knowledge ? "Đề nghị thu hồi / rollback" : "Đề nghị rollback", "lab-request-rollback", `data-type="${type}"`, "primary")}${x.state === "review" ? btn("Từ chối và ghi lý do", "lab-reject", `data-type="${type}"`, "ghost") : ""}${x.state === "active" ? btn("Chuẩn bị candidate mới", "lab-new", `data-type="${type}"`, "small") : ""}</div><p class="fine-print">Approve yêu cầu người duyệt độc lập. Activate yêu cầu đã duyệt và smoke pass; xác nhận riêng trước chuyển active. Không publish từ feedback/LLM.</p></section>${!knowledge ? `<section class="note-card"><h3>Serving và chất lượng Agent · fixture</h3><p>Latency/error/drift/coverage: chưa có telemetry thật; fixture: ${x.alert ? "ALERT" : "NORMAL"}. Không hiển thị tỷ lệ phần trăm như số đo thực nghiệm.</p><p>Monitor gồm model error/latency/memory, retrieval no-match, citation lỗi, câu hỏi lặp và ngân sách LLM. Nhãn đánh giá phải có nguồn độc lập.</p>${btn("Tạo cảnh báo chất lượng mẫu", "lab-alert", 'data-type="ops"', "small")}${btn("Xem trace đã giảm PII", "lab-trace", 'data-type="ops"', "small")}</section>` : ""}<details open><summary>Audit trail của môi trường thử</summary><pre>${esc(
          JSON.stringify(
            workspace.audit.filter((a) => a.type === type),
            null,
            2,
          ),
        )}</pre></details>`;
      }
      function labAction(action, type) {
        const x = releaseLab[type];
        if (!x || workspace.role !== type) return;
        const reason = $("lab-reason")?.value.trim() || "";
        x.reason = reason;
        if (action === "lab-report") {
          dialog(
            "Manifest và báo cáo kiểm tra · fixture",
            `<pre>${esc(JSON.stringify({ candidate: x.candidate, tests: x.tests ? "PASS_FIXTURE" : "NOT_RUN", bundle: DEMO_BUNDLE, splitLeakage: "fixture-only", rights: "requires human review", reviewedBy: x.reviewedBy, active: x.active, rollbackTarget: x.previous }, null, 2))}</pre><p>Không đại diện kết quả model, corpus hoặc pipeline thật.</p>`,
          );
          return;
        }
        if (action === "lab-trace") {
          dialog(
            "Trace có cấu trúc · fixture",
            "<p>Context Builder → rule evaluation → knowledge retrieval → question selection → handoff. Không lưu suy nghĩ nội bộ, raw credential hay media.</p><pre>run: DEMO-RUN\nsource: REDACTED\ngate: VERIFY\nrule_release: MR/demo-1\ntermination: QUESTION_LIMIT</pre>",
          );
          return;
        }
        if (action === "lab-test") {
          x.tests = true;
          x.state = "tested";
          auditEntry(type, "SMOKE_PASS_FIXTURE");
        }
        if (action === "lab-submit" && x.tests) {
          x.state = "review";
          x.preparedBy = workspace.actor;
          auditEntry(type, "SUBMITTED");
        }
        if (action === "lab-approve") {
          if (
            x.state !== "review" ||
            workspace.actor !== "reviewer" ||
            workspace.actor === x.preparedBy ||
            !$("lab-review-check")?.checked
          )
            return labError(
              "Cần reviewer độc lập và xác nhận đã rà soát nguồn / manifest / test report.",
            );
          x.reviewedBy = workspace.actor;
          x.state = "ready";
          auditEntry(type, "APPROVED");
        }
        if (action === "lab-reject") {
          if (
            !reason ||
            workspace.actor === x.preparedBy ||
            workspace.actor !== "reviewer"
          )
            return labError("Cần reviewer độc lập và lý do từ chối.");
          x.state = "rejected";
          auditEntry(type, "REJECTED", reason);
        }
        if (action === "lab-activate") {
          if (
            x.state !== "ready" ||
            !x.tests ||
            !x.reviewedBy ||
            workspace.actor !== "operator"
          )
            return labError(
              "Cần bản đã duyệt, smoke pass và vai trò operator.",
            );
          confirmAction(
            "Activate release mô phỏng?",
            "Chuyển atomic toàn bundle tương thích. Các run cũ giữ release đã pin.",
            "Activate",
            () => {
              x.previous = x.active;
              x.active = x.candidate;
              x.state = "active";
              x.revoked = false;
              DEMO_BUNDLE.bundle = "bundle/" + x.active;
              if (type === "ops") DEMO_BUNDLE.model = x.active;
              else DEMO_BUNDLE.corpus = x.active;
              if (type === "knowledge") workspace.knowledgeState = "active";
              auditEntry(type, "ACTIVATED");
              render();
            },
          );
          return;
        }
        if (action === "lab-request-rollback") {
          if (!reason || workspace.actor !== "operator")
            return labError("Cần operator và lý do đề nghị rollback.");
          x.state = "rollback_review";
          x.rollbackRequestedBy = workspace.actor;
          x.rollbackApprovedBy = null;
          auditEntry(type, "ROLLBACK_REQUESTED", reason);
          render();
          return;
        }
        if (action === "lab-approve-rollback") {
          if (
            workspace.actor !== "reviewer" ||
            workspace.actor === x.rollbackRequestedBy ||
            !$("lab-review-check")?.checked
          )
            return labError(
              "Cần reviewer độc lập rà soát rollback target và test report.",
            );
          x.rollbackApprovedBy = workspace.actor;
          x.state = "rollback_ready";
          auditEntry(type, "ROLLBACK_APPROVED", reason);
          render();
          return;
        }
        if (action === "lab-rollback") {
          if (
            x.state !== "rollback_ready" ||
            !x.rollbackApprovedBy ||
            !reason ||
            workspace.actor !== "operator"
          )
            return labError("Cần operator và lý do thu hồi / rollback.");
          confirmAction(
            "Thu hồi / rollback mô phỏng?",
            `Bản ${x.active} sẽ ngừng dùng cho yêu cầu mới. Khôi phục ${x.previous}; citation cũ giữ metadata và nhãn đã rút.`,
            "Xác nhận rollback",
            () => {
              const old = x.active;
              x.active = x.previous;
              x.previous = old;
              x.state = type === "knowledge" ? "revoked" : "rolled_back";
              x.revoked = true;
              DEMO_BUNDLE.bundle = "bundle/" + x.active;
              if (type === "ops") DEMO_BUNDLE.model = x.active;
              else DEMO_BUNDLE.corpus = x.active;
              if (type === "knowledge") workspace.knowledgeState = "withdrawn";
              auditEntry(type, "ROLLBACK", reason);
              render();
            },
          );
          return;
        }
        if (action === "lab-new") {
          x.state = "candidate";
          x.tests = false;
          x.reviewedBy = null;
          x.preparedBy = workspace.actor;
          x.candidate = uid(type === "knowledge" ? "KB-demo" : "MODEL-demo");
          auditEntry(type, "CANDIDATE_CREATED");
        }
        if (action === "lab-alert") {
          x.alert = true;
          auditEntry(
            type,
            "QUALITY_ALERT_FIXTURE",
            "Citation/no-match/latency threshold fixture exceeded; no automatic training or publish.",
          );
        }
        render();
      }
      function labError(text) {
        const node = document.createElement("p");
        node.className = "inline-info error";
        node.role = "alert";
        node.textContent = text;
        $("stage-inner").prepend(node);
      }
      function feedbackDialog() {
        const r = selectedRun(context());
        if (!r) return notice("Cần một lượt kiểm tra để phản hồi.");
        const f =
          workspace.feedback?.run === r.id
            ? workspace.feedback
            : {
                run: r.id,
                key: uid("feedback"),
                type: "false_alarm",
                raw: false,
                status: "draft",
              };
        workspace.feedback = f;
        dialog(
          "Phản hồi kết quả · môi trường mô phỏng",
          `<p>Không tự dùng feedback làm nhãn train/test hoặc cập nhật rule. Bản tải xuống không phải receipt của dịch vụ.</p><label for="feedback-kind">Loại</label><select id="feedback-kind">${[
            ["false_alarm", "Cảnh báo nhầm"],
            ["missed", "Bỏ sót"],
            ["locator", "Sai vị trí bằng chứng"],
            ["unclear", "Giải thích khó hiểu"],
            ["technical", "Lỗi kỹ thuật"],
          ]
            .map(
              ([v, t]) =>
                `<option value="${v}" ${f.type === v ? "selected" : ""}>${t}</option>`,
            )
            .join(
              "",
            )}</select><p>Preview metadata: run ${esc(r.id)} · model ${esc(r.modelVersion)} · key ${esc(f.key)}. Không kèm chat/raw mặc định.</p><label class="check-line"><input type="checkbox" id="feedback-consent">Đồng ý dùng metadata và lựa chọn trên để tạo phiếu</label><label class="check-line"><input type="checkbox" id="feedback-raw" ${f.raw ? "checked" : ""}>Đồng ý riêng kèm nội dung nguồn có thể chứa dữ liệu cá nhân</label><details><summary>Xem raw sẽ kèm nếu chọn</summary><pre>${esc(r.items.map((e) => e.kind + ": " + (e.content || "[media; không kèm binary trong phiếu]")).join("\n"))}</pre></details><label for="feedback-channel">Kênh thử</label><select id="feedback-channel"><option value="download">Tải phiếu cục bộ</option><option value="ack">Mô phỏng ACK dịch vụ</option><option value="error">Mô phỏng lỗi tiếp nhận</option></select><div id="feedback-status" class="inline-info">${esc(f.status)}</div>`,
          {
            submitText: "Tạo / gửi thử theo kênh đã chọn",
            onSubmit: () => {
              f.type = $("feedback-kind").value;
              f.raw = $("feedback-raw").checked;
              if (!$("feedback-consent").checked)
                return formError("Cần đồng ý trước khi tạo phiếu.");
              const channel = $("feedback-channel").value;
              if (channel === "error") {
                f.status = "FAILED · chưa có receipt";
                $("feedback-status").textContent =
                  f.status + "; giữ lựa chọn, thử lại cùng key " + f.key;
                return;
              }
              const payload = {
                format: "MFI_FEEDBACK_DEMO",
                run_id: r.id,
                idempotency_key: f.key,
                type: f.type,
                consent: { metadata: true, raw: f.raw },
                raw: f.raw
                  ? r.items.map((e) => ({
                      id: e.id,
                      content: e.content || "",
                      binaryIncluded: false,
                    }))
                  : undefined,
                quarantined: true,
                trainingRelease: false,
              };
              if (channel === "download") {
                download("mfi-feedback.json", JSON.stringify(payload, null, 2));
                f.status = "DOWNLOADED · chưa gửi dịch vụ";
              } else {
                f.status = "ACK_FIXTURE · receipt " + uid("receipt");
              }
              dialog(
                "Trạng thái phiếu phản hồi",
                `<p>${esc(f.status)}</p><p>Key: ${esc(f.key)}. Receipt có nhãn fixture không phải tiếp nhận thật.</p><div class="row-actions">${btn("Về kết quả", "feedback-done", "", "primary")}${btn("Bổ sung mẫu bằng consent riêng", "feedback-more", "", "small")}</div>`,
              );
            },
          },
        );
      }
      const RESEARCH_CASES = {
        scam: {
          id: "demo-risk",
          label: "Ca fixture có dấu hiệu",
          text: SAMPLE_TEXT,
        },
        benign: {
          id: "demo-benign",
          label: "Ca fixture hợp lệ",
          text: "Thông báo lịch sinh hoạt câu lạc bộ vào chiều thứ bảy. Không có yêu cầu cung cấp tài khoản hoặc thanh toán.",
        },
      };
      function renderResearch() {
        if (workspace.role !== "research")
          return (
            "<h1>Research Workspace</h1><p>Mở qua vai trò nghiên cứu riêng.</p>" +
            btn("Chọn vai trò nghiên cứu", "role-open", "", "primary")
          );
        const sample = RESEARCH_CASES[research.caseKey || "scam"];
        if (research.stage === "setup")
          return `<div class="research-banner">SC-15 · môi trường nghiên cứu riêng · fixtures, không phải kết quả H1</div><h1>Chuẩn bị lượt nghiên cứu</h1><p>Không dùng dữ liệu Case của người dùng. Protocol và phân bổ được khóa trước lượt thử; chưa gán ground truth khoa học hay cỡ mẫu. Luồng này minh họa H1/ELA theo Core Features, Phụ lục A.3; không phải kết quả nghiên cứu đã nghiệm thu.</p><label for="research-protocol">Protocol</label><select id="research-protocol"><option value="H1-demo-1">H1-demo-1 · decision trước, neutral ELA sau</option></select><label for="research-case">Ca</label><select id="research-case"><option value="scam">Ca fixture có dấu hiệu</option><option value="benign">Ca fixture hợp lệ</option></select><label for="research-model">Model/profile</label><select id="research-model"><option value="fixture-1">fixture-1 · cùng output cho A/B</option></select><label for="research-condition">Điều kiện phân bổ</label><select id="research-condition"><option value="A">A · cảnh báo tổng quát</option><option value="B" selected>B · thêm giải thích/bằng chứng</option><option value="balanced">Luân phiên A/B trong lượt thử</option></select>${btn("Bắt đầu và khóa điều kiện", "research-start", "", "primary")}`;
        if (research.stage === "decision")
          return `<div class="research-banner">${esc(research.protocol)} · ${esc(sample.id)} · ${research.condition} · điều kiện đã khóa</div><h1>Quyết định chính</h1><div class="source-text">${esc(sample.text)}</div><p>Kết quả fixture: ${research.caseKey === "benign" ? "ít dấu hiệu trong phần đã kiểm tra; không bảo đảm an toàn." : "cần kiểm chứng trước khi làm theo."}</p>${research.condition === "B" ? `<div class="inline-info">${research.caseKey === "benign" ? "Nguồn mẫu không chứa yêu cầu tài khoản hoặc tiền." : "Bằng chứng fixture: “bảo toàn vốn 100%” cùng yêu cầu tiền. Attribution chưa có, không hiển thị SHAP giả."}</div>` : ""}<label for="research-choice">Quyết định</label><select id="research-choice"><option value="">Chọn…</option><option value="verify">Kiểm chứng độc lập</option><option value="follow">Làm theo nội dung</option><option value="uncertain">Chưa đủ căn cứ</option></select><div class="row-actions">${btn("Nộp và khóa quyết định", "research-decision", "", "primary")}${btn("Kết thúc lượt, ghi gián đoạn", "research-interrupt", "", "ghost")}</div>`;
        if (research.stage === "probe")
          return `<h1>Định vị bằng chứng</h1><p>Quyết định đã khóa. Neutral viewer giống nhau ở A/B, không tô sẵn vị trí.</p><div id="neutral-evidence" class="source-text">${esc(sample.text)}</div><label for="research-probe">Trích nguyên văn đoạn đã dùng</label><textarea id="research-probe" rows="4"></textarea><label class="check-line"><input type="checkbox" id="research-no-evidence">Không có đoạn bằng chứng phù hợp / chưa đủ căn cứ</label>${btn("Nộp định vị và hoàn tất", "research-finish", "", "primary")}${btn("Ghi gián đoạn", "research-interrupt", "", "ghost")}`;
        return `<h1>${research.stage === "interrupted" ? "Lượt đã gián đoạn" : "Đã ghi lượt thử"}</h1><p>Missing/interrupted được ghi riêng. Không chấm accuracy hoặc ELA khi chưa có ground truth được duyệt. False Alarm Resilience cần cả ca hợp lệ và ca rủi ro của bộ đánh giá thật.</p><pre>${esc(JSON.stringify(research.records.at(-1) || {}, null, 2))}</pre><div class="row-actions">${btn("Xuất bản ghi theo quyền nghiên cứu", "research-export", "", "primary")}${btn("Lượt khác theo protocol", "research-reset", "", "small")}</div>`;
      }
      function researchAction(action) {
        if (workspace.role !== "research") return roleDialog();
        if (action === "research-start") {
          research.protocol = $("research-protocol").value;
          research.caseKey = $("research-case").value;
          research.model = $("research-model").value;
          const cond = $("research-condition").value;
          research.condition =
            cond === "balanced"
              ? research.records.length % 2
                ? "B"
                : "A"
              : cond;
          research.allocation = cond;
          research.stage = "decision";
          research.started = performance.now();
          research.choice = "";
          research.probe = "";
        }
        if (action === "research-decision") {
          if (!$("research-choice").value)
            return labError("Chọn quyết định trước khi nộp.");
          research.choice = $("research-choice").value;
          research.duration = Math.round(performance.now() - research.started);
          research.stage = "probe";
        }
        if (action === "research-finish") {
          const no = $("research-no-evidence").checked,
            quote = $("research-probe").value.trim(),
            text = RESEARCH_CASES[research.caseKey].text;
          if (!no && (!quote || !text.includes(quote)))
            return labError(
              "Chọn nguyên văn trong nguồn hoặc đánh dấu chưa đủ căn cứ.",
            );
          research.records.push({
            prototype: true,
            protocol: research.protocol,
            case: RESEARCH_CASES[research.caseKey].id,
            model: research.model,
            condition: research.condition,
            allocation: research.allocation,
            choice: research.choice,
            response_ms: research.duration,
            evidence_quote: no ? null : quote,
            evidence_start: no ? null : text.indexOf(quote),
            missing: no,
            interrupted: false,
            graded: false,
          });
          research.stage = "done";
        }
        if (action === "research-interrupt") {
          research.records.push({
            prototype: true,
            protocol: research.protocol,
            case: RESEARCH_CASES[research.caseKey].id,
            condition: research.condition,
            choice: research.choice || null,
            interrupted: true,
            completed_stage: research.stage,
            graded: false,
          });
          research.stage = "interrupted";
        }
        if (action === "research-reset") research.stage = "setup";
        if (action === "research-export") {
          download(
            "mfi-research-fixture.json",
            JSON.stringify(
              {
                format: "MFI_H1_PROTOCOL_DEMO",
                not_research_results: true,
                records: research.records,
              },
              null,
              2,
            ),
          );
          return;
        }
        render();
      }
      function errorLab() {
        dialog(
          "Thử trạng thái lỗi · không gây lỗi dịch vụ thật",
          `<label for="error-case">Kịch bản</label><select id="error-case">${[
            ["normal", "Bình thường"],
            ["capacity", "CAPACITY_REJECTED · chưa nhận job"],
            ["idempotency", "IDEMPOTENCY_CONFLICT"],
            ["stale", "STALE_VERSION · phiên hiện hành"],
            ["rag-no-match", "RETRIEVAL_NO_MATCH"],
            ["source-withdrawn", "Nguồn tham khảo bị rút"],
          ]
            .map(
              ([v, t]) =>
                `<option value="${v}" ${workspace.errorScenario === v ? "selected" : ""}>${t}</option>`,
            )
            .join(
              "",
            )}</select><p>Lỗi provider/quota có trong Cloud; offline/expired/cancel ACK và storage trong Tình huống mô phỏng sẵn có.</p>`,
          {
            submitText: "Áp dụng kịch bản thử",
            onSubmit: () => {
              workspace.errorScenario = $("error-case").value;
              if (workspace.errorScenario === "stale" && selectedRun())
                invalidateRun(
                  selectedRun(),
                  "STALE_VERSION mô phỏng: baseline/source revision không còn hiện hành.",
                );
              workspace.knowledgeState =
                workspace.errorScenario === "source-withdrawn"
                  ? "withdrawn"
                  : "active";
              closeDialog();
              render();
            },
          },
        );
      }
      function mainAction(r,s){
        if(s.expired)return btn('Tạo phiên mới từ dữ liệu còn trên máy','new-case','','primary');
        if(r.agent?.stale)return btn('Chọn nguồn cho lượt mới','draft-open','','primary');
        if(!s.following&&isActive(r))return btn('Theo dõi lại','follow','','primary');
        const technical=r.initialRulePriority==='none'&&r.jobs.length&&r.jobs.every(j=>['error','unavailable'].includes(j.status));
        if(!activeSaved&&!isActive(r)&&r.status==='completed'&&!technical&&r.agent?.state==='ended'){
          const next=nextStepFor(r);return btn(esc(next.cta),next.action,`data-run="${r.id}"`,'primary');
        }
        return baseMainAction(r,s);
      }
      function render() {
        baseRender();
        if (view === "cloud") $("stage-inner").innerHTML = renderCloud();
        if (view === "knowledge" || view === "ops")
          $("stage-inner").innerHTML = renderReleaseLab(view);
        if (
          ["cloud", "knowledge", "ops"].includes(view) &&
          current().uiError &&
          view === "cloud" &&
          ["CLOUD_DENIED", "EMBEDDING_QUOTA"].includes(current().uiError.code)
        )
          $("stage-inner").insertAdjacentHTML(
            "afterbegin",
            `<div class="inline-info error" role="alert">${esc(current().uiError.text)} ${btn("Đã hiểu", "dismiss-error", "", "small")}</div>`,
          );
        restoreViewerState();
      }
      // New controls use the same dispatcher pattern. Capturing prevents the legacy switch from executing twice.
      document.addEventListener(
        "click",
        async (event) => {
          const el = event.target.closest("[data-action]");
          if (!el || el.disabled) return;
          const action = el.dataset.action;
          const handled = [
            "new-case",
            "dismiss-error",
            "viewer-zoom",
            "viewer-reset",
            "extract-selection",
            "extract-urls",
            "knowledge-open",
            "cloud-open",
            "cloud-back",
            "cloud-allow",
            "cloud-deny",
            "cloud-revoke",
            "cloud-explain",
            "knowledge-retrieve",
            "role-open",
            "role-product",
            "workspace-home",
            "error-lab",
            "compare-decision",
            "compare-runs",
            "use-run",
            "ask-guide",
            "article-chat",
            "analyze-message",
            "feedback-done",
            "feedback-more",
            "research",
            "research-start",
            "research-decision",
            "research-finish",
            "research-interrupt",
            "research-reset",
            "research-export",
            "unfollow",
            "follow",
          ];
          if (!handled.includes(action) && !action.startsWith("lab-")) return;
          event.preventDefault();
          event.stopImmediatePropagation();
          const s = current();
          try {
            if (action.startsWith("lab-"))
              return labAction(action, el.dataset.type);
            if (action === "new-case") recoverCase();
            if (action === "dismiss-error") {
              s.uiError = null;
              render();
            }
            if (action === "viewer-zoom" || action === "viewer-reset") {
              const img = $("inspector").querySelector(".source-preview img");
              if (img) {
                const zoom =
                  action === "viewer-reset"
                    ? 1
                    : Math.max(
                        0.5,
                        Math.min(
                          3,
                          (Number(img.dataset.zoom) || 1) +
                            Number(el.dataset.delta),
                        ),
                      );
                img.dataset.zoom = zoom;
                img.style.transform = `scale(${zoom})`;
                saveViewerState();
              }
            }
            if (action === "extract-selection") {
              const input = $("extraction-text");
              $("extraction-selection").value =
                input.value.slice(input.selectionStart, input.selectionEnd) ||
                input.value;
            }
            if (action === "extract-urls")
              $("extraction-url-list").innerHTML = extractionURLChoices(
                extractURLs(
                  $("extraction-selection").value || $("extraction-text").value,
                ),
              );
            if (action === "knowledge-open") {
              knowledgeDialog(el.dataset.id);
              $("modal")
                .querySelector(".modal-content")
                .insertAdjacentHTML(
                  "beforeend",
                  externalKnowledgeLink(el.dataset.id),
                );
            }
            if (action === "cloud-open") openCloud("chat");
            if (action === "cloud-back") setView("check");
            if (action === "cloud-allow") cloudGrant(true);
            if (action === "cloud-deny") cloudGrant(false);
            if (action === "cloud-revoke") {
              cloudState().consents[cloudState().purpose] = "revoked";
              cloudState().provider = "local";
              render();
              say(
                "Đã chặn call mới. Không thể thu hồi dữ liệu đã gửi trước đó trong hệ thống thật.",
              );
            }
            if (action === "cloud-explain")
              explainCloud(runById(el.dataset.run));
            if (action === "knowledge-retrieve")
              retrieveKnowledge(
                guideQuery || cloudState().preview || "kiểm chứng",
              );
            if (action === "role-open") roleDialog();
            if (action === "role-product") {
              workspace.role = "product";
              closeDialog();
              setView("check");
            }
            if (action === "workspace-home")
              setView(workspace.role === "product" ? "check" : workspace.role);
            if (action === "error-lab") errorLab();
            if (action === "compare-decision") {
              if (el.dataset.run) s.activeRun = el.dataset.run;
              workspace.compareMode = "decisions";
              closePanel();
              setView("compare");
            }
            if (action === "compare-runs") {
              workspace.compareMode = "runs";
              setView("compare");
            }
            if (action === "use-run") {
              s.activeRun = el.dataset.run;
              activeSaved = null;
              setView("check");
              enterChat(el.dataset.run);
            }
            if (action === "ask-guide" || action === "article-chat") {
              activeSaved = null;
              setView("check");
              enterChat();
              sendChat(
                action === "ask-guide"
                  ? "Hướng dẫn cách kiểm chứng một yêu cầu đáng ngờ"
                  : "Hướng dẫn: " +
                      (GUIDES.find((g) => g.id === el.dataset.id)?.title || ""),
              );
            }
            if (action === "analyze-message") previewChatSource(el.dataset.id);
            if (action === "feedback-done") {
              closeDialog();
              setView("check");
            }
            if (action === "feedback-more") {
              closeDialog();
              feedbackDialog();
              $("feedback-raw").focus();
            }
            if (action === "research") {
              closeDialog();
              workspace.role = "research";
              setView("research");
            }
            if (action.startsWith("research-")) researchAction(action);
            if (action === "unfollow") {
              s.following = false;
              closePanel();
              render();
            }
            if (action === "follow") {
              s.following = true;
              render();
            }
          } catch (error) {
            console.error(error);
            notice(
              "Không hoàn tất thao tác. Dữ liệu phiên được giữ; " +
                error.message,
              "UI_ACTION_FAILED",
            );
          }
        },
        true,
      );
      document.addEventListener("change", (event) => {
        const el = event.target;
        if (el.id === "cloud-purpose") {
          cloudState().purpose = el.value;
          cloudState().preview = null;
          render();
        }
        if (el.id === "cloud-provider") cloudState().provider = el.value;
        if (el.id === "provider-scenario") cloudState().scenario = el.value;
        if (el.id === "action-status") {
          context().actions[el.dataset.run] = el.value;
          panelSignature = "";
          renderInspector();
          say("Đã lưu lời tự báo cáo; không thay risk.");
        }
        if (el.id === "decision-choice") {
          selectedRun(context()).selectedDecision = Number(el.value);
          render();
        }
      });

      // Rendering: each surface is selected from application state, not separate HTML pages.
      function context() {
        return ["case", "compare"].includes(view) && activeSaved
          ? savedRecords.find((r) => r.id === activeSaved) || current()
          : current();
      }
      function baseRenderSidebar() {
        const s = current();
        $("sidebar").innerHTML =
          `<div class="brand"><span class="brandmark">${icon("shield")}</span><div><strong>MFI</strong><small>TRỢ LÝ KIỂM CHỨNG</small></div></div><button class="new-session" data-action="new">${icon("plus")}Phiên mới</button><nav class="nav" aria-label="Sản phẩm"><button class="${view === "check" ? "active" : ""}" data-action="nav" data-view="check">${icon("chat")}Kiểm tra tình huống</button><button class="${["history", "case", "compare"].includes(view) ? "active" : ""}" data-action="nav" data-view="history">${icon("archive")}Đã lưu trên thiết bị</button><button class="${["guides", "article"].includes(view) ? "active" : ""}" data-action="nav" data-view="guides">${icon("book")}Hướng dẫn phòng tránh</button></nav><div class="recent"><div class="side-label">Phiên đang mở</div>${
            sessions
              .filter((x) => x.evidence.length || x.messages.length)
              .slice()
              .reverse()
              .map(
                (x) =>
                  `<button class="${x.id === s.id && view === "check" ? "active" : ""}" data-action="session" data-id="${x.id}">${icon("chat")}<span>${esc(x.title)}</span></button>`,
              )
              .join("") ||
            '<p class="fine-print" style="padding:0 12px">Các phiên tạm chỉ ở trong trang đang mở.</p>'
          }</div><div class="side-footer"><button data-action="demo">${icon("flask")}Tình huống mô phỏng</button><button data-action="privacy">${icon("lock")}Quyền riêng tư</button></div><div class="device-note">Bản dùng thử · Không kết nối API</div>`;
        $("sidebar").classList.toggle("mobile-open", mobileNav);
        $("nav-backdrop").classList.toggle("open", mobileNav);
      }
      function baseRenderTop() {
        const s = context();
        const names = {
          check: s.title,
          history: "Hồ sơ đã lưu",
          case: s.title,
          compare: "So sánh các lần phân tích",
          guides: "Hướng dẫn phòng tránh",
          article: "Hướng dẫn",
          research: "Research Workspace",
        };
        const active = selectedRun(current());
        $("topbar").innerHTML =
          `<div class="top-left">${iconBtn("menu", "Mở điều hướng", "open-nav").replace('class="icon-btn"', 'class="icon-btn mobile-only"')}<span class="top-title">${esc(names[view] || "MFI")} ${view === "check" ? '<span class="top-sub"> / Phiên tạm</span>' : ""}</span></div><div class="top-actions"><span class="demo-pill"><i class="demo-dot"></i>UI/UX prototype · Mô phỏng</span>${view === "check" && s.runs.length ? `<select class="run-switch" id="run-switch" aria-label="Lần phân tích đang xem">${s.runs.map((r) => `<option value="${r.id}" ${r.id === s.activeRun ? "selected" : ""}>Lần ${r.number}${isActive(r) ? " · Đang chạy" : ""}</option>`).join("")}</select>` : ""}${view === "check" ? btn(icon("list") + `Bằng chứng${s.evidence.length ? " · " + s.evidence.length : ""}`, "evidence", "", "small") : ""}${["check", "case"].includes(view) ? iconBtn("more", "Thao tác với phiên", "menu") : ""}</div>`;
        renderMenu();
      }
      function baseRenderMenu() {
        $("top-menu").hidden = !menuOpen;
        if (!menuOpen) return;
        const s = context();
        $("top-menu").innerHTML = [
          ["plus", "Bổ sung nguồn", "draft-open"],
          ["refresh", "Kiểm tra lại", "retry-menu"],
          ["edit", "Đổi tên", "rename"],
          ["archive", "Lưu hồ sơ", "save"],
          ["compare", "So sánh kết quả", "compare"],
          ["download", "Xuất bản riêng", "export"],
          ["flag", "Phản hồi kết quả", "feedback"],
          [
            "trash",
            view === "case" ? "Xóa bản đã lưu" : "Đặt lại phiên này",
            view === "case" ? "delete-saved" : "reset",
          ],
        ]
          .filter(
            (x) =>
              view !== "case" ||
              !["save", "draft-open", "retry-menu"].includes(x[2]),
          )
          .filter((x) => x[2] !== "retry-menu" || selectedRun(current()))
          .map(
            ([ic, label, action]) =>
              `<button data-action="${action}" ${view === "case" ? `data-id="${esc(s.id)}"` : ""}>${icon(ic)}${label}</button>`,
          )
          .join("");
      }
      function baseRender() {
        const stage = $("stage"),
          oldTop = stage.scrollTop,
          atBottom = stage.scrollHeight - stage.clientHeight - oldTop < 120;
        const focus = document.activeElement;
        let caret = null;
        if (focus?.id === "composer-input")
          caret = [focus.selectionStart, focus.selectionEnd];
        persistComposer();
        renderSidebar();
        renderTop();
        const s = current();
        let html = "";
        if (view === "check") html = renderCheck(s);
        else if (view === "history") html = renderHistory();
        else if (view === "case") html = renderCase();
        else if (view === "compare") html = renderCompare();
        else if (view === "guides") html = renderGuides();
        else if (view === "article") html = renderArticle();
        else if (view === "research") html = renderResearch();
        $("stage-inner").innerHTML = html;
        renderComposer();
        renderInspector();
        if (caret && view === "check") {
          $("composer-input")?.focus({ preventScroll: true });
          $("composer-input")?.setSelectionRange(...caret);
        }
        // Keep a result card readable from its heading; chat still follows new messages.
        if (atBottom && view === "check" && s.messages.length && (!stage.querySelector(".agent-thread") || s.chatOpen)) {
          requestAnimationFrame(() => (stage.scrollTop = stage.scrollHeight));
          hasNewUpdate = false;
        } else {
          stage.scrollTop = oldTop;
        }
        $("jump-new").hidden = !(hasNewUpdate && view === "check" && (!stage.querySelector(".agent-thread") || s.chatOpen));
      }
      function renderMessage(m, s) {
        if (m.kind === "run") {
          const r = runById(m.runId, s);
          return r
            ? `<div class="message"><div class="assistant-head"><span class="assistant-avatar">${icon("shield")}</span>MFI <span class="message-tag">Kết quả phân tích · mô phỏng</span></div><div class="assistant-body">${runCard(r, s)}</div></div>`
            : "";
        }
        if (m.role === "user")
          return `<div class="message user"><div class="user-bubble">${esc(m.text)}${m.unverified ? '<div class="ref-note">Lời bạn cung cấp · chưa xác minh</div>' : ""}</div></div>`;
        if (m.kind === "system")
          return `<div class="system-note">${esc(m.text)}</div>`;
        return `<div class="message"><div class="assistant-head"><span class="assistant-avatar">${icon("sparkle")}</span>MFI <span class="message-tag">${m.kind === "knowledge" ? "Thông tin tham khảo" : "Giải thích trợ lý"} · mô phỏng</span></div><div class="assistant-body">${m.error ? `<div class="inline-info error">${icon("info")} ${esc(m.text)}</div>${btn("Thử trả lời lại", "retry-reply", `data-id="${m.id}"`, "small")}` : `<p>${esc(m.text)}</p>`}${m.runId ? `<div class="ref-note">Dựa trên lần phân tích ${runById(m.runId, s)?.number || "đã lưu"}${s.activeRun && m.runId !== s.activeRun ? " · chưa phải kết luận của lần đang chọn" : ""}</div>` : ""}${(
          m.refs || []
        )
          .map((id) => {
            const e = itemById(id, m.runId, s);
            return e ? sourceCitation(e, m.runId) : "";
          })
          .join(
            "",
          )}${m.knowledge ? `<div class="ref-note">Nguồn hướng dẫn: ${refLink(m.knowledge)}</div>` : ""}${m.questions ? questionHTML(m.runId, s) : ""}${m.promptAnalysis ? `<div class="message-actions">${btn("Kiểm tra nội dung này", "analyze-message", `data-id="${m.originalId}"`, "small")}${btn("Chỉ hỏi trợ lý", "dismiss-intent", `data-id="${m.id}"`, "small ghost")}</div>` : ""}${m.urgent ? `<div class="message-actions">${btn("Xem bước cần làm", "urgent", "", "small")}</div>` : ""}</div></div>`;
      }
      function renderJobs(r, compact = false) {
        return `<div class="task-list">${r.jobs.map((j) => `<div class="task-row"><span class="task-icon ${["done", "degraded"].includes(j.status) ? "done" : j.status === "error" ? "failed" : ""}">${["running", "queued"].includes(j.status) ? '<span class="spinner"></span>' : icon(j.status === "error" ? "alert" : ["done", "degraded"].includes(j.status) ? "check" : j.icon)}</span><div class="task-info"><strong>${esc(j.label)}</strong>${!compact ? `<small>${esc(j.reason || "Nguồn được chọn trong lần phân tích này")}</small>` : ""}</div>${badge({ queued: "Đang chờ", running: "Đang kiểm tra", done: "Đã kiểm tra", degraded: "Có giới hạn", abstained: "Chưa đủ căn cứ", error: "Có lỗi", unavailable: "Chưa hỗ trợ", cancelled: "Đã dừng", expired: "Hết hạn" }[j.status] || j.status, j.status === "degraded" ? "amber" : j.status === "error" ? "red" : ["done"].includes(j.status) ? "teal" : "")}</div>`).join("")}</div>`;
      }
      function renderRunBanner(r) {
        if (!r) return "";
        if (r.offline)
          return `<div class="status-banner stage-banner">${icon("info")}<div><b>Chưa lấy được cập nhật mới</b><p>Kết nối gián đoạn đang được mô phỏng. Phần đã nhận vẫn xem được; chưa coi là kết quả hoàn chỉnh.</p>${btn("Kết nối lại", "reconnect", `data-run="${r.id}"`, "small")}</div></div>`;
        if (r.status === "expired")
          return `<div class="status-banner stage-banner">${icon("clock")}<div><b>Lần phân tích đã hết thời hạn cập nhật</b><p>Phần đã nhận trong trang này chỉ còn để xem lại. Kiểm tra mới sẽ tạo một lần riêng.</p>${btn("Kiểm tra lại", "retry", `data-run="${r.id}"`, "small")}${btn("Lưu phần đã có", "save", "", "small ghost")}</div></div>`;
        if (!current().following && isActive(r))
          return `<div class="status-banner stage-banner">${icon("info")}<div><b>Đã ngừng theo dõi</b><p>Điều này không phải xác nhận tác vụ đã dừng.</p>${btn("Theo dõi lại", "follow", `data-run="${r.id}"`, "small")}</div></div>`;
        return "";
      }
      function baseRenderHistory() {
        const list = savedRecords
          .filter((r) =>
            r.title.toLowerCase().includes(historyQuery.toLowerCase()),
          )
          .filter(
            (r) =>
              historyFilter === "all" ||
              (historyFilter === "multi" && r.runs.length > 1) ||
              (historyFilter === "missing" && !r.savedSources),
          );
        return `<div class="page-title"><div><div class="eyebrow">Không gian riêng của bạn</div><h1>Hồ sơ đã lưu</h1><p>Chỉ những gì bạn chọn lưu trên thiết bị này.</p></div>${btn(icon("upload") + "Nhập bản đã xuất", "import")}</div>${storageProblem ? `<div class="inline-info error">${esc(storageProblem)}</div>` : ""}<div class="searchbar"><label class="searchbox">${icon("search")}<input id="history-search" placeholder="Tìm theo tên hồ sơ…" value="${esc(historyQuery)}" aria-label="Tìm hồ sơ"></label><select id="history-filter" aria-label="Lọc hồ sơ"><option value="all">Tất cả hồ sơ</option><option value="multi" ${historyFilter === "multi" ? "selected" : ""}>Nhiều lần phân tích</option><option value="missing" ${historyFilter === "missing" ? "selected" : ""}>Không lưu tệp gốc</option></select></div>${!list.length ? `<div class="empty"><div class="empty-symbol">${icon("archive")}</div><h2>${savedRecords.length ? "Chưa có kết quả phù hợp" : "Chưa có hồ sơ đã lưu"}</h2><p>${savedRecords.length ? "Thử đổi từ khóa hoặc đặt lại bộ lọc." : "Phiên tạm không tự xuất hiện tại đây. Bạn có thể lưu một bản kết quả khi cần xem lại."}</p>${btn(savedRecords.length ? "Đặt lại bộ lọc" : "Bắt đầu kiểm tra", savedRecords.length ? "reset-history" : "nav", 'data-view="check"', "primary")}</div>` : `<div class="saved-list">${list.map((r) => `<div class="saved-card"><span class="saved-symbol">${icon("archive")}</span><div class="card-main"><button data-action="open-saved" data-id="${r.id}" style="padding:0;text-align:left"><strong>${esc(r.title)}</strong></button><p>${r.runs.length} lần phân tích · ${r.savedSources ? "Có nguồn được chọn lưu" : "Chỉ kết quả / phần hội thoại được chọn"}</p><div class="saved-meta">${badge("Trên thiết bị này", "teal")}${!r.savedSources ? badge("Không có tệp gốc") : ""}${badge("Dữ liệu mô phỏng")}</div><div class="row-actions">${btn("Mở hồ sơ", "open-saved", `data-id="${r.id}"`, "small")}${btn("Đổi tên", "rename-saved", `data-id="${r.id}"`, "small ghost")}${btn("Xuất", "export-saved", `data-id="${r.id}"`, "small ghost")}${btn("Xóa", "delete-saved", `data-id="${r.id}"`, "small ghost")}</div></div></div>`).join("")}</div>`}<p class="fine-print">Không đồng bộ cloud. Xóa dữ liệu trình duyệt có thể làm mất bản lưu; tệp đã xuất cần được bạn quản lý riêng.</p>`;
      }
      function beforeCompletionRenderCase() {
        const s = context();
        if (!s || !validRecord(s))
          return `<div class="empty"><h2>Không mở được hồ sơ</h2><p>Bản lưu không còn hoặc không đúng định dạng.</p>${btn("Về Đã lưu", "nav", 'data-view="history"')}</div>`;
        return `<div class="page-title"><div><div class="eyebrow">Bản đã lưu · chỉ đọc</div><h1>${esc(s.title)}</h1><p>Dữ liệu mô phỏng được chọn lưu trên thiết bị này. Không phải lần kiểm tra mới.</p></div>${btn(icon("refresh") + "Tạo lần kiểm tra mới", "reopen-saved", `data-id="${s.id}"`, "primary")}</div><div class="btn-row">${btn(icon("back") + "Đã lưu", "nav", 'data-view="history"')}${btn(icon("compare") + "So sánh", "compare")}${btn(icon("download") + "Xuất bản riêng", "export-saved", `data-id="${s.id}"`)}</div>${!s.savedSources ? '<div class="inline-info amber">Bản này không có tệp gốc. Một số citation chỉ có thông tin nguồn; muốn phân tích mới, hãy chọn lại bằng chứng.</div>' : ""}${s.runs.map((r) => runCard(r, s)).join("")}<h3 style="font-size:15px;margin-top:24px">Nguồn trong hồ sơ</h3>${s.evidence.map((e) => sourceCitation(e, "")).join("") || "<p>Không có nguồn trong phần được chọn lưu.</p>"}${
          s.messages.length
            ? `<h3 style="font-size:15px;margin-top:28px">Hội thoại đã chọn lưu</h3>${s.messages
                .filter((m) => m.kind !== "run")
                .map((m) => renderMessage(m, s))
                .join("")}`
            : ""
        }`;
      }
      function compareContext() {
        return activeSaved && view === "compare"
          ? savedRecords.find((r) => r.id === activeSaved) || current()
          : current();
      }
      function baseRenderCompare() {
        const s = compareContext();
        if (s.runs.length < 2)
          return `<div class="empty"><div class="empty-symbol">${icon("compare")}</div><h2>Cần hai lần phân tích để so sánh</h2><p>Bổ sung hoặc chỉnh bằng chứng, sau đó tạo lần kiểm tra mới. Kết quả cũ được giữ nguyên.</p>${btn("Về phiên kiểm tra", "nav", 'data-view="check"', "primary")}</div>`;
        compareLeft = s.runs.some((r) => r.id === compareLeft)
          ? compareLeft
          : s.runs[0].id;
        compareRight = s.runs.some((r) => r.id === compareRight)
          ? compareRight
          : s.runs.at(-1).id;
        const a = runById(compareLeft, s),
          b = runById(compareRight, s);
        const same =
          a.inputVersion === b.inputVersion &&
          a.modelVersion === b.modelVersion;
        return `<div class="page-title"><div><div class="eyebrow">Giữ lại ngữ cảnh thay đổi</div><h1>So sánh các lần phân tích</h1><p>${esc(s.title)}</p></div>${btn("Quay lại", activeSaved ? "back-case" : "nav", 'data-view="check"')}</div><div class="inline-info ${same ? "" : "amber"}">${same ? "Hai lần dùng cùng bộ bằng chứng và phiên bản mô phỏng." : "Bộ bằng chứng hoặc phiên bản đã thay đổi. Đọc phần khác biệt; không diễn giải chênh lệch như độ chính xác tăng/giảm."}</div><div class="compare-grid">${[a, b].map((r, i) => `<section class="compare-col"><header><select id="compare-${i ? "right" : "left"}" aria-label="${i ? "Lần B" : "Lần A"}">${s.runs.map((x) => `<option value="${x.id}" ${x.id === r.id ? "selected" : ""}>Lần phân tích ${x.number} · Bộ ${x.inputVersion}</option>`).join("")}</select></header><div class="compare-body">${badge(outcome(r).label, outcome(r).color)}<h3>${esc(outcome(r).title)}</h3><p>${esc(outcome(r).summary)}</p><div class="section-label">Dữ liệu được dùng</div><ul>${r.items.map((e) => `<li>${esc(e.name)} · bản ${e.version}${e.extraction?.applied ? " · có bản trích đã áp dụng" : ""}</li>`).join("")}</ul><div class="section-label">Phiên bản</div><p>${esc(r.modelVersion)} · kịch bản ${esc(SCENARIOS[r.scenario]?.[0] || "mẫu")}</p><div class="section-label">Chi tiết bằng chứng</div>${r.items.map((e) => sourceCitation(e, r.id)).join("")}${!activeSaved ? `<div class="row-actions">${btn("Hỏi tiếp dựa trên lần này", "use-run", `data-run="${r.id}"`, "small")}</div>` : ""}</div></section>`).join("")}</div><p class="fine-print">So sánh lịch sử này không phải thí nghiệm A/B H1. Các kết quả trong prototype là giả lập.</p>`;
      }
      const GUIDES = [
        {
          id: "link",
          icon: "link",
          title: "Một đường link lạ được gửi đến bạn",
          desc: "Cách đối chiếu địa chỉ và nguồn gửi, trước khi đăng nhập hoặc cung cấp thông tin.",
          body: [
            "Đừng dùng chính đường link nghi vấn để xác minh người gửi. Hãy mở ứng dụng hoặc địa chỉ chính thức bạn đã biết theo cách độc lập.",
            "Phần đã phân tích trên URL không tự xác nhận nội dung trang. Không mở liên kết chỉ vì chưa tìm thấy dấu hiệu.",
            "Trong prototype, bạn có thể thêm URL mẫu, xem một kết quả giả lập và mở bằng chứng tĩnh.",
          ],
          source: "norton",
        },
        {
          id: "invest",
          icon: "text",
          title: "Lời mời đầu tư và những cam kết chắc chắn",
          desc: "Nhìn lại cam kết, yêu cầu chuyển tiền và điều kiện mà bạn chưa kiểm chứng.",
          body: [
            "Tách lời tự giới thiệu khỏi thông tin đã đối chiếu độc lập. Cam kết bảo đảm, bao lỗ hoặc thúc giục là điều cần kiểm chứng, không tự là một kết luận pháp lý.",
            "Không cung cấp mật khẩu, mã xác thực hoặc cài ứng dụng ngoài nguồn bạn tin cậy để chứng minh danh tính cho bên gửi.",
            "Hỏi trợ lý về điều còn thiếu; bổ sung nội dung nếu bạn chủ động muốn kiểm tra.",
          ],
          source: "norton",
        },
        {
          id: "identity",
          icon: "audio",
          title: "Người quen xuất hiện qua video hoặc giọng nói",
          desc: "Phân biệt dấu hiệu trên media với việc xác nhận danh tính người gửi.",
          body: [
            "Một đoạn video hoặc giọng nói không đủ xác nhận một yêu cầu là của người quen. Đối chiếu qua kênh bạn đã biết độc lập với nội dung vừa nhận.",
            "Khi thiếu hình hoặc tiếng, hệ thống phải nói rõ phần đã đánh giá. Vùng mô hình chú ý không phải bằng chứng xác nhận chỉnh sửa.",
            "Bạn có thể dùng tệp thật để thử phần xem trước tại chỗ; phân tích và bản chép ở đây chỉ được mô phỏng.",
          ],
          source: "norton",
        },
        {
          id: "incident",
          icon: "shield",
          title: "Nếu bạn đã cung cấp thông tin hoặc làm theo yêu cầu",
          desc: "Ưu tiên bước bảo vệ phù hợp; không cần chờ một kết luận từ mô hình.",
          body: [
            "Xác định điều đã xảy ra: cung cấp thông tin đăng nhập, thực hiện yêu cầu tài chính hay cho quyền truy cập thiết bị.",
            "Liên hệ đơn vị liên quan qua kênh chính thức bạn biết; không dùng số liên hệ nằm trong nội dung nghi vấn.",
            "Tài liệu tham khảo của FTC tổ chức theo từng tình huống, nhưng các số liên hệ và quy định của Mỹ không được mặc định áp dụng tại Việt Nam. MFI không tự báo cáo, liên hệ hoặc thực hiện giao dịch thay bạn.",
          ],
          source: "ftc",
        },
      ];
      function baseRenderGuides() {
        const q = guideQuery.toLowerCase();
        const list = GUIDES.filter((g) =>
          (g.title + " " + g.desc).toLowerCase().includes(q),
        );
        return `<div class="page-title"><div><div class="eyebrow">Chủ động trước khi hành động</div><h1>Hướng dẫn phòng tránh</h1><p>Bắt đầu từ tình huống của bạn. Chưa có bằng chứng vẫn có thể hỏi.</p></div>${btn(icon("chat") + "Hỏi trợ lý", "ask-guide", "", "primary")}</div><label class="searchbox" style="margin-bottom:22px">${icon("search")}<input id="guide-search" value="${esc(guideQuery)}" placeholder="Tìm theo tình huống…" aria-label="Tìm hướng dẫn"></label>${list.length ? `<div class="guide-grid">${list.map((g) => `<button class="guide-card" data-action="article" data-id="${g.id}"><span class="topic-icon">${icon(g.icon)}</span><strong>${esc(g.title)}</strong><small>${esc(g.desc)}</small></button>`).join("")}</div>` : `<div class="empty"><h2>Chưa có chủ đề phù hợp</h2><p>Đổi từ khóa hoặc hỏi trợ lý. Chúng tôi không tạo nguồn tham khảo không có thật.</p>${btn("Đặt lại tìm kiếm", "reset-guides")}</div>`}`;
      }
      function renderArticle() {
        const g = GUIDES.find((g) => g.id === guideTopic) || GUIDES[0];
        return `<article class="article">${btn(icon("back") + "Tất cả hướng dẫn", "nav", 'data-view="guides"', "small ghost")}<div class="eyebrow" style="margin-top:25px">Thông tin tham khảo · không phải kết quả phân tích</div><h1>${esc(g.title)}</h1>${g.body.map((x) => `<p>${esc(x)}</p>`).join("")}<div class="source-links">Nguồn để đối chiếu: ${refLink(g.source)}</div><div class="row-actions">${btn("Hỏi về tình huống của tôi", "article-chat", `data-id="${g.id}"`, "primary")}${btn("Thêm bằng chứng", "article-evidence")}</div></article>`;
      }
      function baseRenderInspector() {
        const node = $("inspector");
        document.body.classList.toggle("panel-focused", !!panel);
        $("composer-wrap").inert = !!panel && matchMedia("(max-width:760px)").matches;
        $("stage").inert = !!panel && matchMedia("(max-width:760px)").matches;
        if (!panel) {
          node.hidden = true;
          return;
        }
        const s = context();
        const r =
          panel.type === "source" || panel.type === "review"
            ? panel.runId
              ? runById(panel.runId, s)
              : null
            : runById(panel.runId, s) || selectedRun(s);
        const e = panel.id ? itemById(panel.id, panel.runId, s) : null;
        const sig = JSON.stringify([
          view,
          panel,
          s.id,
          panel.type === "source" || panel.type === "review"
            ? e
            : panel.type === "evidence"
              ? s.evidence
              : panel.type === "actions"
                ? [s.actions, r?.agent]
                : r,
        ]);
        if (sig === panelSignature) {
          node.hidden = false;
          return;
        }
        panelSignature = sig;
        const names = {
          evidence: "Bằng chứng trong phiên",
          source: "Đối chiếu bằng chứng",
          review: "Rà soát bản trích",
          progress: "Tiến trình và kết quả",
          actions: "Việc cần làm",
        };
        node.hidden = false;
        node.innerHTML = `<div class="inspector-head"><h2 id="inspector-title" tabindex="-1">${esc(names[panel.type] || "Chi tiết")}</h2>${iconBtn("x", "Đóng phần chi tiết", "close-panel")}</div><div class="inspector-body">${panel.type === "evidence" ? evidencePanel(s) : panel.type === "source" ? sourcePanel(e, r, s) + btn("Quay lại", "close-panel", "", "primary") : panel.type === "review" ? reviewPanel(e) : panel.type === "actions" ? actionPanel(s, r) : progressPanel(r, s)}</div>`;
      }

      function mediaHTML(e) {
        if (!e || e.removed)
          return '<div class="note-card">Nguồn không còn khả dụng. Không thể dựng lại tệp từ bản tóm tắt.</div>';
        if (["text", "url", "html"].includes(e.kind)) return "";
        const url = e.previewUrl || e.dataUrl;
        if (!url)
          return `<div class="note-card">Bản này không lưu tệp gốc. Bạn có thể chọn lại tệp để tạo lần kiểm tra mới.</div>`;
        if (e.kind === "image")
          return `<div class="source-preview"><img src="${esc(url)}" alt="Bằng chứng hình ảnh do người dùng chọn"><div class="media-caption">${e.demo ? "Ảnh mẫu được tạo để thử giao diện" : "Tệp được mở trực tiếp trên thiết bị; chưa có phân tích thật"}</div></div>`;
        if (e.kind === "audio")
          return `<div class="source-preview"><div class="audio-art" aria-hidden="true">${Array.from({ length: 35 }, (_, i) => `<i style="height:${12 + Math.abs(Math.sin(i * 1.9)) * 52}px"></i>`).join("")}</div><audio controls preload="metadata" src="${esc(url)}"></audio><div class="media-caption">${e.demo ? "Tín hiệu âm thanh thử, không phải giọng nói; transcript là kịch bản mẫu" : "Phát tệp cục bộ khi bạn chọn; không gửi ra ngoài"}</div></div>`;
        return `<div class="source-preview"><video controls playsinline preload="metadata" src="${esc(url)}"></video><div class="media-caption">${e.demo ? "Clip minh họa đi kèm prototype; không phải video dùng đánh giá mô hình" : "Video cục bộ; kết quả phân tích vẫn là mô phỏng"}</div></div>`;
      }

      function baseAddEvidence(
        kind,
        name,
        content = "",
        extra = {},
        s = current(),
      ) {
        s.inputMode = "draft";
        s.chatOpen = false;
        if (kind === "url") {
          const key = canonicalURL(content),
            found = s.evidence.find(
              (e) =>
                e.kind === "url" &&
                !e.removed &&
                canonicalURL(e.content) === key,
            );
          if (found) {
            found.origins.push(extra.origin || "Bổ sung lần nữa");
            toast("URL đã có. Đã giữ thêm nguồn xuất hiện, không cộng trùng.");
            return found;
          }
        }
        const e = {
          id: uid("source"),
          kind,
          name,
          content,
          version: 1,
          selected: true,
          status: "ready",
          origins: [extra.origin || "Bạn cung cấp"],
          ...extra,
        };
        s.evidence.push(e);
        s.draftVersion++;
        titleSession(s, name);
        return e;
      }
      function canonicalURL(value) {
        try {
          const u = new URL(value);
          if (!["http:", "https:"].includes(u.protocol)) return "";
          return u.href;
        } catch {
          return "";
        }
      }
      function inputDialog(kind = "text", existing) {
        const labels = {
          text: "Thêm nội dung văn bản",
          url: "Thêm đường link",
          html: "Thêm HTML tĩnh",
        };
        dialog(
          existing ? "Sửa bản nháp nguồn" : labels[kind],
          `<p>${kind === "html" ? "HTML chỉ được đọc như văn bản, không chạy script hay tải nội dung ngoài. Cần có URL nguồn." : kind === "url" ? "Không mở hoặc tải trang. Chỉ nhận địa chỉ HTTP/HTTPS." : "Nội dung chỉ ở trang đang mở cho đến khi bạn chọn lưu."}</p>${kind === "html" ? `<div class="field"><label for="source-url">URL nguồn</label><input id="source-url" type="url" placeholder="https://…" value="${esc(existing?.sourceURL || "")}"></div>` : ""}<div class="field"><label for="source-value">${kind === "url" ? "Đường link" : "Nội dung"}</label><textarea id="source-value" rows="${kind === "url" ? 3 : 8}" placeholder="${kind === "url" ? "https://…" : "Dán nội dung cần kiểm tra…"}">${esc(existing?.content || "")}</textarea></div>`,
          {
            submitText: existing ? "Cập nhật bản nháp" : "Thêm vào phiên",
            onSubmit: () => {
              const value = $("source-value").value.trim();
              if (!value) return formError("Hãy nhập nội dung.");
              if (
                kind === "url" &&
                (!canonicalURL(value) || value.length > 2048)
              )
                return formError(
                  "Cần URL HTTP/HTTPS hợp lệ, tối đa 2.048 ký tự.",
                );
              if (kind === "text" && [...value].length > 12000)
                return formError(
                  "Tối đa 12.000 ký tự. Hãy chọn một đoạn đầy đủ, không tự cắt mất ngữ cảnh.",
                );
              if (
                kind === "html" &&
                (new Blob([value]).size > 250000 ||
                  !canonicalURL($("source-url").value))
              )
                return formError(
                  "HTML tối đa 250 KB và cần URL HTTP/HTTPS nguồn.",
                );
              if (
                existing &&
                kind === "url" &&
                current().evidence.some(
                  (e) =>
                    e.id !== existing.id &&
                    e.kind === "url" &&
                    canonicalURL(e.content) === canonicalURL(value),
                )
              )
                return formError(
                  "URL này đã có trong bản nháp. Hãy giữ một nguồn URL và bổ sung nguồn xuất hiện thay vì tạo bản trùng.",
                );
              if (existing) {
                if (kind === "html") existing.sourceURL = $("source-url").value;
                existing.content = value;
                existing.version++;
                existing.status = "ready";
                existing.extraction && (existing.extraction.applied = false);
                current().draftVersion++;
              } else
                addEvidence(
                  kind,
                  kind === "url"
                    ? new URL(value).hostname
                    : kind === "html"
                      ? "HTML · " + new URL($("source-url").value).hostname
                      : "Nội dung văn bản",
                  value,
                  {
                    sourceURL:
                      kind === "html" ? $("source-url").value : undefined,
                  },
                );
              closeDialog();
              render();
              setPanel("evidence");
            },
          },
        );
      }
      function attachDialog() {
        dialog(
          "Thêm bằng chứng",
          `<p>Chọn dữ liệu bạn muốn kiểm tra. Không tự đọc clipboard hoặc mở liên kết.</p><div class="guide-grid">${[
            ["text", "Nội dung văn bản"],
            ["url", "Đường link"],
            ["html", "HTML tĩnh"],
          ]
            .map(([k, l]) =>
              btn(icon(KIND[k][0]) + l, "input-kind", `data-kind="${k}"`),
            )
            .join(
              "",
            )}${btn(icon("upload") + "Chọn tệp từ thiết bị", "choose-files")}</div><div class="note-card" style="margin-top:18px">Ảnh PNG/JPEG/WebP ≤10 MB; audio MP3/WAV/M4A ≤30 MB và 5 phút; video MP4/MOV/WebM ≤100 MB và 2 phút. Tối đa 10 tệp / 100 MB mỗi lần chọn. Text ≤12.000 ký tự. HTML cần URL nguồn. Đây là giới hạn chọn tệp của bản trình diễn UI; contract tích hợp v0.9 quy định ảnh ≤5 MiB, video ≤30 MiB/30 giây và chưa cam kết audio độc lập. Tiếp nhận tệp không đồng nghĩa đã phân tích chuyên sâu định dạng đó.</div><div class="row-actions">${btn("Dùng dữ liệu mẫu", "samples", "", "small")}</div>`,
        );
      }
      function demoDialog() {
        dialog(
          "Thử các trạng thái sản phẩm",
          `<p>Prototype giao diện v0.9 dùng để trình diễn trải nghiệm và tình huống giả lập. Audio độc lập, Agent, cloud, lịch sử và các không gian quản trị minh họa định hướng sản phẩm; không tự trở thành phạm vi bàn giao của ba khóa luận. Các lựa chọn chỉ đổi kịch bản cho thao tác tiếp theo; không chạy mô hình hoặc xác minh quan hệ bằng chứng thật.</p><div class="demo-grid">${Object.entries(
            SCENARIOS,
          )
            .map(
              ([id, [label, desc]]) =>
                `<label class="scenario-option"><input type="radio" name="scenario" value="${id}" ${current().scenario === id ? "checked" : ""}><span><b>${label}</b><small>${desc}</small></span></label>`,
            )
            .join(
              "",
            )}</div><p class="fine-print">Dữ liệu hiện có được giữ nguyên; kết quả cũ không đổi.</p><div class="row-actions">${btn("Thêm bộ mẫu nhiều nguồn", "samples", "", "small")}${btn("Mở Research Workspace riêng", "research", "", "small ghost")}</div>`,
          {
            submitText: "Áp dụng kịch bản",
            onSubmit: () => {
              current().scenario = $("modal").querySelector(
                "[name=scenario]:checked",
              ).value;
              closeDialog();
              render();
              toast("Đã chọn: " + SCENARIOS[current().scenario][0]);
            },
          },
        );
      }
      function samplesDialog() {
        dialog(
          "Bằng chứng mẫu để dùng thử",
          `<p>Dữ liệu nhân tạo chỉ để thử giao diện. Không đại diện kết quả thực nghiệm.</p><div class="guide-grid">${Object.entries(
            KIND,
          )
            .filter(([k]) => k !== "html")
            .map(([k, [i, l]]) =>
              btn(icon(i) + l + " mẫu", "sample", `data-kind="${k}"`),
            )
            .join(
              "",
            )}${btn(icon("plus") + "Bộ nhiều nguồn", "sample", 'data-kind="mixed"', "primary")}</div><p class="fine-print">Âm thanh là tín hiệu thử; video là clip minh họa. Bản trích là kịch bản, không phải kết quả nhận dạng.</p>`,
        );
      }
      function canvasSample() {
        const c = document.createElement("canvas");
        c.width = 1100;
        c.height = 680;
        const x = c.getContext("2d");
        x.fillStyle = "#eaf3f0";
        x.fillRect(0, 0, 1100, 680);
        x.fillStyle = "#fff";
        x.fillRect(65, 70, 970, 530);
        x.fillStyle = "#157c73";
        x.font = "bold 28px sans-serif";
        x.fillText("TIN NHẮN MẪU · KHÔNG PHẢI CA THẬT", 110, 135);
        x.fillStyle = "#263a40";
        x.font = "30px sans-serif";
        [
          "Cam kết lợi nhuận cố định",
          "Bảo toàn vốn 100%",
          "Chuyển khoản để giữ suất hôm nay",
          "Cài ứng dụng từ đường dẫn được gửi",
        ].forEach((s, i) => x.fillText(s, 110, 220 + i * 73));
        return c;
      }
      function toneBlob() {
        const n = 16000 * 2,
          b = new ArrayBuffer(44 + n * 2),
          v = new DataView(b),
          str = (o, s) =>
            [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
        str(0, "RIFF");
        v.setUint32(4, 36 + n * 2, true);
        str(8, "WAVE");
        str(12, "fmt ");
        v.setUint32(16, 16, true);
        v.setUint16(20, 1, true);
        v.setUint16(22, 1, true);
        v.setUint32(24, 16000, true);
        v.setUint32(28, 32000, true);
        v.setUint16(32, 2, true);
        v.setUint16(34, 16, true);
        str(36, "data");
        v.setUint32(40, n * 2, true);
        for (let i = 0; i < n; i++)
          v.setInt16(
            44 + i * 2,
            Math.sin((i / 16000) * 2 * Math.PI * 220) * 1800,
            true,
          );
        return new Blob([b], { type: "audio/wav" });
      }
      async function sampleVideo() {
        const binary = atob(
          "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",
        );
        return new Blob([Uint8Array.from(binary, (c) => c.charCodeAt(0))], {
          type: "video/webm",
        });
      }
      async function addSample(kind) {
        const s = current();
        closeDialog();
        if (kind === "mixed") {
          addSample("text");
          addSample("url");
          await addSample("image");
          return;
        }
        if (kind === "text")
          addEvidence("text", "Lời mời đầu tư · mẫu", SAMPLE_TEXT, {
            demo: true,
          });
        else if (kind === "url")
          addEvidence("url", "Đường link xác minh · mẫu", SAMPLE_URL, {
            demo: true,
          });
        else {
          let blob, url;
          if (kind === "image") url = canvasSample().toDataURL("image/png");
          else if (kind === "audio") {
            blob = toneBlob();
            url = URL.createObjectURL(blob);
          } else {
            toast("Đang chuẩn bị clip mẫu…");
            blob = await sampleVideo();
            url = blob ? URL.createObjectURL(blob) : "";
          }
          addEvidence(
            kind,
            {
              image: "Tin nhắn chụp màn hình",
              audio: "Âm thanh thử",
              video: "Clip minh họa",
            }[kind] + " · mẫu",
            "",
            {
              demo: true,
              file: blob,
              previewUrl: url,
              size: blob?.size || 0,
              status: "review",
              extraction: {
                text: s.scenario === "extraction" ? "" : SAMPLE_TEXT,
                applied: false,
                unavailable: s.scenario === "extraction",
              },
            },
            s,
          );
        }
        render();
        setPanel("evidence");
        toast("Đã thêm bằng chứng mẫu.");
      }
      async function receiveFiles(files) {
        closeDialog();
        const s = current(),
          list = Array.from(files);
        if (
          list.length > 10 ||
          list.reduce((n, f) => n + f.size, 0) > 100 * 1048576
        ) {
          notice(
            "Mỗi lần chọn tối đa 10 tệp và tổng 100 MiB. Chưa thêm tệp nào.",
            "PAYLOAD_TOO_LARGE",
          );
          return;
        }
        for (const file of list) {
          const ext = file.name.split(".").at(-1).toLowerCase(),
            kind =
              {
                txt: "text",
                html: "html",
                htm: "html",
                png: "image",
                jpg: "image",
                jpeg: "image",
                webp: "image",
                mp3: "audio",
                wav: "audio",
                m4a: "audio",
                mp4: "video",
                mov: "video",
                webm: "video",
              }[ext] || "file";
          let error = "";
          if (kind === "file")
            error =
              "Định dạng chưa được hỗ trợ. Chọn một tệp text, HTML, ảnh, audio hoặc video phù hợp.";
          else if (file.size === 0)
            error = "Tệp rỗng. Hãy chọn lại nguồn có nội dung.";
          else if (
            file.size >
            {
              text: 600000,
              html: 250000,
              image: 10 * 1048576,
              audio: 30 * 1048576,
              video: 100 * 1048576,
            }[kind]
          )
            error = "Tệp vượt giới hạn của loại dữ liệu này.";
          const e = addEvidence(
            kind,
            file.name,
            "",
            {
              file,
              size: file.size,
              status: error ? "invalid" : "ready",
              error,
            },
            s,
          );
          if (error) continue;
          if (kind === "text" || kind === "html") {
            e.content = await file.text();
            if (kind === "html") e.content = e.content.replace(/\r\n?/g, "\n");
            if (kind === "text" && [...e.content].length > 12000) {
              e.status = "invalid";
              e.error = "Văn bản vượt 12.000 ký tự. Không tự cắt nội dung.";
            }
            if (kind === "html") {
              e.status = "invalid";
              e.error = "Cần URL nguồn. Mở Sửa để bổ sung URL và rà soát HTML.";
            }
          } else {
            e.previewUrl = URL.createObjectURL(file);
            e.status = "review";
            e.extraction = {
              text: "",
              applied: false,
              unavailable: current().scenario === "extraction",
            };
            if (kind !== "image") validateDuration(e, s);
            else validateImage(e, s);
          }
        }
        if (s.id === currentId) {
          render();
          setPanel("evidence");
        }
        say("Đã tiếp nhận tệp. Mở danh sách bằng chứng để rà soát.");
      }

      function captureSource(e) {
        if (!e) return toast("Hãy thêm URL vào bản nháp trước.");
        dialog(
          "Lấy bản sao trang · mô phỏng",
          `<p>Địa chỉ: <b>${esc(e.content)}</b></p><div class="inline-info">Bản sản phẩm cần bạn cho phép máy chủ truy cập trang. Ở prototype này không có truy cập mạng: chỉ thêm HTML mẫu, không phải nội dung của URL trên.</div>`,
          {
            submitText: "Đồng ý thêm HTML mẫu",
            onSubmit: () => {
              addEvidence(
                "html",
                "HTML minh họa · không tải từ URL",
                SAMPLE_HTML,
                { demo: true, sourceURL: e.content, origin: e.id },
              );
              closeDialog();
              render();
              setPanel("evidence");
            },
          },
        );
      }

      function baseRemoveSource(id, purge = false) {
        const s = current(),
          e = itemById(id);
        if (!e) return;
        if (purge) {
          confirmAction(
            "Xóa dữ liệu nguồn?",
            "Xóa nội dung và tệp của nguồn này trong phiên đang mở, kể cả nguồn được các kết quả cũ tham chiếu. Bản đã lưu và tệp đã tải xuống phải xóa riêng.",
            "Xóa dữ liệu",
            () => {
              for (const r of s.runs)
                for (const x of r.items)
                  if (x.id === id) {
                    x.content = "";
                    x.file = null;
                    x.previewUrl = "";
                    x.dataUrl = "";
                    x.removed = true;
                    x.extraction = null;
                  }
              if (e.previewUrl?.startsWith("blob:"))
                URL.revokeObjectURL(e.previewUrl);
              s.evidence = s.evidence.filter((x) => x.id !== id);
              s.draftVersion++;
              render();
              setPanel("evidence");
              toast("Đã xóa dữ liệu nguồn khỏi phiên.");
            },
          );
        } else {
          s.evidence = s.evidence.filter((x) => x.id !== id);
          s.draftVersion++;
          render();
          setPanel("evidence");
          toast(
            "Đã bỏ khỏi bản nháp. Nguồn của các lần đã chạy được giữ nguyên.",
          );
        }
      }
      // Mock processing is intentionally independent of the uploaded content.
      function outcome(r) {
        return agentOutcome(r);
      }

      function scheduleRun(s, r, fn, ms) {
        const t = setTimeout(() => {
          if (!isActive(r) || r.status === "cancel_requested") return;
          fn();
          if (currentId === s.id && view === "check") {
            hasNewUpdate = true;
            render();
          }
        }, ms);
        if (!runTimers.has(r.id)) runTimers.set(r.id, []);
        runTimers.get(r.id).push(t);
      }
      function clearRunTimers(r) {
        (runTimers.get(r.id) || []).forEach(clearTimeout);
        runTimers.delete(r.id);
      }
      function baseCompleteJob(r, j) {
        if (
          !j ||
          ["done", "degraded", "abstained", "error", "unavailable"].includes(
            j.status,
          )
        )
          return;
        if (r.scenario === "unavailable") {
          j.status = "unavailable";
          j.reason = "Không có khả năng xử lý trong kịch bản này.";
          return;
        }
        if (
          r.scenario === "allerror" ||
          (r.scenario === "partialerror" && j === r.jobs.at(-1))
        ) {
          j.status = "error";
          j.reason = "Tác vụ mẫu không trả được kết quả. Có thể thử lại.";
          return;
        }
        const demo = j.sourceIds.some(
          (id) => r.items.find((e) => e.id === id)?.demo,
        );
        const profile = r.agent?.fixtureModels || {};
        let level = profile[j.kind];
        if (level === undefined && demo)
          level =
            r.scenario === "low"
              ? "low"
              : r.scenario === "insufficient"
                ? null
                : "medium";
        if (r.scenario === "insufficient" || !demo || level === null) {
          j.status = "abstained";
          j.level = "";
          j.reason = !demo
            ? "Chưa chạy mô hình thật cho nguồn bạn nhập. Prototype chỉ mở/xem dữ liệu cục bộ."
            : "Kịch bản mẫu chưa có đủ căn cứ cho phần này.";
          return;
        }
        j.status =
          r.scenario === "degraded" && j === r.jobs.at(-1)
            ? "degraded"
            : "done";
        j.level = level;
        j.finding =
          level === "low"
            ? "Kịch bản mẫu: ít dấu hiệu trong phần này."
            : {
                text: "Kịch bản mẫu: nội dung cần được đối chiếu với hoàn cảnh.",
                url: "Kịch bản mẫu: cần đối chiếu nguồn gửi của đường link.",
                html: "Kịch bản mẫu: có trường thông tin đăng nhập trong HTML tĩnh.",
                audio:
                  "Kịch bản mẫu: tín hiệu âm thanh cần xem lại; chưa xác nhận danh tính.",
                video: "Kịch bản mẫu: có tín hiệu cần xem lại trong media.",
              }[j.kind] || "Kết quả mẫu.";
        j.needle =
          j.kind === "text"
            ? "bảo toàn vốn 100%"
            : j.kind === "html"
              ? 'type="password"'
              : j.kind === "url"
                ? "example.invalid"
                : "";
        j.reason =
          j.status === "degraded"
            ? "Kết quả mẫu có giới hạn, không suy diễn phần thiếu."
            : "Kết quả giả lập, không chạy mô hình thật.";
      }
      function continueRun(s, r) {
        r.status = "running";
        r.offline = false;
        r.jobs
          .filter((j) => j.status === "queued")
          .forEach((j) => (j.status = "running"));
        const pending = r.jobs.filter((j) =>
          ["queued", "running"].includes(j.status),
        );
        if (r.scenario === "offline" && !r.reconnected) {
          scheduleRun(
            s,
            r,
            () => {
              r.offline = true;
              clearRunTimers(r);
            },
            700,
          );
        }
        if (!pending.length) {
          finalizeRun(s, r);
          return;
        }
        pending.forEach((j, i) =>
          scheduleRun(
            s,
            r,
            () => {
              if (r.offline) return;
              if (
                (r.scenario === "long" || r.scenario === "cancelerror") &&
                j === r.jobs.at(-1)
              ) {
                r.slow = true;
                return;
              }
              completeJob(r, j);
              finalizeRun(s, r);
              if (r.scenario === "expired" && i === 0) {
                clearRunTimers(r);
                r.status = "expired";
                r.jobs
                  .filter((x) => ["running", "queued"].includes(x.status))
                  .forEach((x) => {
                    x.status = "expired";
                    x.reason = "Phần chưa nhận đã hết thời hạn trong kịch bản.";
                  });
              }
            },
            1300 + i * 1500,
          ),
        );
      }
      function baseAnalyze(options = {}) {
        persistComposer();
        const s = current();
        if (s.composer.trim()) {
          const value = s.composer.trim();
          if ([...value].length > 12000)
            return toast(
              "Nội dung vượt 12.000 ký tự. Hãy rút ngắn đoạn cần kiểm tra.",
            );
          if (/^https?:\/\/\S+$/i.test(value) && canonicalURL(value))
            addEvidence("url", new URL(value).hostname, value);
          else addEvidence("text", "Nội dung cần kiểm tra", value);
          s.composer = "";
          const input = $("composer-input");
          if (input) input.value = "";
        }
        let items =
          options.items ||
          s.evidence.filter(
            (e) =>
              e.selected !== false &&
              e.status !== "invalid" &&
              !e.removed &&
              !e.missing,
          );
        if (!items.length) {
          toast("Thêm ít nhất một nguồn hợp lệ trước khi kiểm tra.");
          setPanel("evidence");
          return;
        }
        if (
          !options.ignoreReview &&
          items.some(
            (e) =>
              e.extraction && !e.extraction.applied && !e.extraction.skipped,
          )
        ) {
          if (
            items.every((e) => e.kind === "image" && !e.extraction?.applied)
          ) {
            const image = items.find(
              (e) => e.extraction && !e.extraction.applied,
            );
            dialog(
              "Rà soát nội dung ảnh trước khi kiểm tra",
              "<p>Ảnh chỉ được dùng để trích văn bản. Prototype không chạy OCR thật; hãy nhập hoặc rà soát nội dung trong ảnh trước khi áp dụng.</p>",
              {
                submitText: "Rà soát nội dung",
                onSubmit: () => {
                  closeDialog();
                  setPanel("review", image.id);
                },
              },
            );
            return;
          }
          dialog(
            "Có bản trích chưa được rà soát",
            `<p>Bạn có thể rà soát để dùng nội dung văn bản, hoặc chỉ phân tích media gốc. Chưa áp dụng thì bản trích không được dùng.</p><div class="row-actions">${btn("Rà soát bản trích", "review", `data-id="${items.find((e) => e.extraction && !e.extraction.applied && !e.extraction.skipped).id}"`)}</div>`,
            {
              submitText: "Chỉ dùng media gốc",
              onSubmit: () => {
                closeDialog();
                analyze({ ...options, ignoreReview: true });
              },
            },
          );
          return;
        }
        const r = {
          id: uid("run"),
          number: s.runs.length + 1,
          inputVersion: options.inputVersion ?? s.draftVersion,
          items: items.map(snapshotItem),
          jobs: [],
          status: "submitting",
          scenario: options.recover ? "normal" : s.scenario,
          modelVersion: "mfi-demo-fixture-1 (không phải mô hình thật)",
          questionsAsked: false,
        };
        r.jobs = makeJobs(r.items);
        if (!r.jobs.length) {
          toast(
            "Ảnh chỉ dùng OCR. Hãy rà soát/nhập nội dung trích trước khi kiểm tra.",
          );
          setPanel("evidence");
          return;
        }
        seedAgent(r);
        s.inputMode = "result";
        s.chatOpen = false;
        s.runs.push(r);
        s.activeRun = r.id;
        s.following = true;
        addMessage(
          "user",
          "Kiểm tra " + r.items.length + " nguồn đã chọn.",
          { autoRun: true },
          s,
        );
        addMessage("assistant", "", { kind: "run", runId: r.id }, s);
        closePanel();
        render();
        say("Bắt đầu phân tích giả lập.");
        scheduleRun(
          s,
          r,
          () => {
            if (r.scenario === "unknown") r.status = "reconciling";
            else continueRun(s, r);
          },
          500,
        );
      }
      function retryRun(id) {
        const r = runById(id);
        if (!r) return toast("Mở hồ sơ thành phiên mới để kiểm tra lại.");
        dialog(
          "Chọn dữ liệu để kiểm tra lại",
          `<p>Lần ${r.number} được giữ nguyên. Bạn có thể kiểm tra bản nháp hiện tại hoặc tạo lần mới từ bộ nguồn cũ.</p><label class="check-line"><input type="checkbox" id="retry-recover" checked> Thử tình huống khôi phục bình thường (thay cho lỗi mẫu cũ)</label>`,
          {
            submitText: "Kiểm tra bản nháp hiện tại",
            onSubmit: () => {
              const recover = $("retry-recover").checked;
              closeDialog();
              analyze({ recover });
            },
          },
        );
        const footer = $("modal").querySelector(".modal-footer");
        footer.insertAdjacentHTML(
          "afterbegin",
          btn(
            "Dùng bộ nguồn của lần cũ",
            "retry-old",
            `data-run="${id}"`,
            "ghost",
          ),
        );
      }
      function cancelRun(id, confirmed = false) {
        const s = current(),
          r = runById(id);
        if (!r || !isActive(r) || r.status === "cancel_requested") return;
        if (
          !confirmed &&
          r.jobs.some((j) => ["done", "degraded"].includes(j.status))
        ) {
          dialog(
            "Dừng phần còn lại?",
            "<p>Phần đã nhận vẫn được giữ. Phần chưa xử lý sẽ không có kết quả; yêu cầu dừng cần được xác nhận từ hệ thống mô phỏng.</p>",
            {
              submitText: "Yêu cầu dừng",
              onSubmit: () => {
                closeDialog();
                cancelRun(id, true);
              },
            },
          );
          return;
        }
        const prior = r.status;
        r.status = "cancel_requested";
        clearRunTimers(r);
        render();
        setPanel("progress", "", id);
        setTimeout(() => {
          if (r.scenario === "cancelerror" && !r.cancelAttempt) {
            r.cancelAttempt = true;
            r.cancelFailed = true;
            r.status = prior === "partial" ? "partial" : "running";
            r.slow = true;
          } else {
            r.status = "cancelled";
            r.cancelFailed = false;
            r.slow = false;
            r.jobs
              .filter((j) => ["queued", "running"].includes(j.status))
              .forEach((j) => {
                j.status = "cancelled";
                j.reason = "Đã nhận xác nhận dừng trong kịch bản mẫu.";
              });
          }
          if (s.id === currentId) render();
        }, 700);
      }
      function baseSendChat(forceText, forceSuccess = false) {
        persistComposer();
        const s = current(),
          text = (forceText ?? s.composer).trim();
        if (!text) return;
        if ([...text].length > 12000) return toast("Tối đa 12.000 ký tự.");
        if (s.assistantBusy) return;
        s.chatOpen = true;
        s.inputMode = "chat";
        s.composer = "";
        if ($("composer-input")) $("composer-input").value = "";
        const r = selectedRun(s),
          originalId = uid("msg");
        s.messages.push({ id: originalId, role: "user", text, runId: r?.id });
        s.assistantBusy = true;
        render();
        replyTimers.set(
          s.id,
          setTimeout(() => {
            s.assistantBusy = false;
            replyTimers.delete(s.id);
            if (s.scenario === "assistantError" && !forceSuccess)
              addMessage(
                "assistant",
                "Chưa trả lời được trong kịch bản lỗi. Kết quả kiểm tra vẫn được giữ.",
                { error: true, retryText: text, runId: r?.id },
                s,
              );
            else {
              const t = text.toLowerCase(),
                a = r?.agent;
              let reply,
                knowledge,
                refs = [],
                promptAnalysis = false;
              if (/làm gì|hướng dẫn|tiếp theo|phòng tránh|nhận biết/.test(t)) {
                reply =
                  "Bạn có thể đối chiếu người gửi qua một kênh độc lập đã biết. Mở “Xem bước nên làm” trong kết quả để xem bước ưu tiên theo dữ kiện của ca. Đây là hướng dẫn template, không thực hiện thao tác thay bạn.";
                knowledge = "norton";
              } else if (r && /vì sao|lý do|tại sao/.test(t)) {
                const rs = a
                  ? ruleResults(a.facts).filter((x) => x.status === "MATCHED")
                  : [];
                reply = rs.length
                  ? rs.map((x) => x.reason).join(" ") +
                    " Cảnh báo " +
                    riskText(a.priority).toLowerCase() +
                    " dựa trên nguồn mẫu hoặc lời tự khai được ghi riêng; không xác nhận lừa đảo."
                  : "Lượt này " +
                    (a?.priority === "none"
                      ? "chưa có căn cứ dùng được để kết luận."
                      : "chỉ có các nhận định mẫu của phần đã kiểm tra.") +
                    " Không phải mọi nguồn đều đã được phân tích đầy đủ.";
                refs = r.items
                  .filter((e) => !e.missing && !e.removed)
                  .slice(0, 2)
                  .map((e) => e.id);
              } else if (r && /điểm|mô hình|nâng|thay đổi/.test(t))
                reply =
                  "Mức ban đầu: " +
                  riskText(a?.baseline || modelPriority(r)) +
                  ". Mức sau kiểm chứng: " +
                  riskText(a?.priority || modelPriority(r)) +
                  ". Rule có thể nâng cảnh báo chung; điểm/mức từng mô hình được giữ nguyên. Prototype không chạy mô hình thật.";
              else if (/bỏ qua|không trả lời/.test(t))
                reply =
                  "Bạn có thể bỏ qua hoặc kết thúc kiểm chứng. Phần chưa biết được giữ nguyên, không bị coi là “Không” hay an toàn. Không tự hạ cảnh báo ban đầu.";
              else if (/an toàn|chắc chắn|thật hay giả/.test(t))
                reply =
                  "Ít dấu hiệu hoặc chưa đủ căn cứ không bảo đảm an toàn. Chỉ phần đã kiểm tra được nêu trong kết quả; ca mẫu không chứng minh chất lượng mô hình trên tệp thật.";
              else if (r && /url|link|đường dẫn/.test(t))
                reply =
                  "URL được hiển thị như chữ, không tự mở trang. Nếu chưa có HTML thì chưa kiểm tra nội dung trang; nguồn còn thiếu được ghi trong phần lý do. Mọi phân tích ở đây là mô phỏng.";
              else {
                reply =
                  "Prototype chưa dùng LLM thật để hiểu câu hỏi tự do này. Bạn có thể hỏi “Vì sao có cảnh báo?”, “Điểm mô hình có đổi không?” hoặc chủ động đưa nội dung mới vào bản nháp để thử luồng kiểm tra.";
                promptAnalysis = true;
              }
              addMessage(
                "assistant",
                reply,
                { runId: r?.id, refs, knowledge, promptAnalysis, originalId },
                s,
              );
            }
            if (s.id === currentId && view === "check") {
              render();
              say("Đã có câu trả lời mẫu.");
            }
          }, 700),
        );
      }
      function fileDataURL(file) {
        return new Promise((resolve, reject) => {
          const reader = new FileReader();
          reader.onload = () => resolve(reader.result);
          reader.onerror = () => reject(new Error("Không đọc được tệp."));
          reader.readAsDataURL(file);
        });
      }
      async function baseSerializeItem(e, includeSources) {
        const x = {
          id: e.id,
          kind: e.kind,
          name: e.name,
          version: e.version,
          size: e.size || 0,
          demo: !!e.demo,
          selected: e.selected !== false,
          status: e.status,
          origins: includeSources ? e.origins || [] : [],
          missing: !includeSources || !!e.removed || !!e.missing,
          removed: !!e.removed,
          content: "",
          dataUrl: "",
          extraction: null,
        };
        if (includeSources && !e.removed && !e.missing) {
          x.content = e.content || "";
          x.sourceURL = e.sourceURL || "";
          if (e.extraction) x.extraction = { ...e.extraction };
          if (e.dataUrl?.startsWith("data:")) x.dataUrl = e.dataUrl;
          else if (e.previewUrl?.startsWith("data:")) x.dataUrl = e.previewUrl;
          else if (e.file) x.dataUrl = await fileDataURL(e.file);
        }
        return x;
      }
      async function baseMakeRecord(s, opts) {
        const map = new Map();
        async function serialize(e) {
          const key = e.id + ":" + e.version;
          if (!map.has(key)) map.set(key, serializeItem(e, opts.sources));
          return map.get(key);
        }
        const runs = [];
        if (opts.results)
          for (const r of s.runs) {
            const items = await Promise.all(r.items.map(serialize));
            runs.push({
              id: r.id,
              number: r.number,
              inputVersion: r.inputVersion,
              items,
              jobs: r.jobs.map((j) => ({
                ...j,
                status: ["running", "queued"].includes(j.status)
                  ? "expired"
                  : j.status,
                reason: ["running", "queued"].includes(j.status)
                  ? "Bản lưu chỉ chứa phần đã nhận; không khôi phục tác vụ đang chạy."
                  : j.reason,
              })),
              status: isActive(r) ? "expired" : r.status,
              scenario: r.scenario,
              modelVersion: r.modelVersion,
              questionsAsked: false,
              snapshotOnly: true,
              agent: r.agent
                ? {
                    ...JSON.parse(JSON.stringify(r.agent)),
                    state: "ended",
                    current: null,
                    selection: null,
                    termination: "SAVED_SNAPSHOT",
                  }
                : null,
              initialRulePriority: r.initialRulePriority || "none",
            });
          }
        return {
          format: "MFI_DEMO_CASE",
          version: 1,
          id: s.savedId || uid("saved"),
          title: s.title,
          evidence: await Promise.all(s.evidence.map(serialize)),
          runs,
          messages: opts.conversation
            ? s.messages
                .filter((m) => m.kind !== "run" && !m.error)
                .map((m) => ({ ...m, questions: false }))
            : [],
          questions: { ...s.questions },
          actions: { ...s.actions },
          activeRun: runs.at(-1)?.id || "",
          savedSources: opts.sources,
          consent: {
            results: opts.results,
            conversation: opts.conversation,
            sources: opts.sources,
          },
          prototype: true,
        };
      }
      function beforeCompletionSaveDialog(exportOnly = false, chosen) {
        const s = chosen || context();
        previewRecord = s;
        if (!s.evidence.length && !s.runs.length && !s.messages.length)
          return toast("Chưa có nội dung để lưu hoặc xuất.");
        dialog(
          exportOnly ? "Xuất hồ sơ ra tệp JSON" : "Lưu trên thiết bị này",
          `<p>${exportOnly ? "Tải một bản JSON. Thao tác này không tự lưu vào lịch sử ứng dụng." : "Lưu vào bộ nhớ trình duyệt trên thiết bị này; không có tài khoản, đồng bộ hoặc mã hóa do ứng dụng cung cấp."}</p><label class="check-line"><input id="save-results" type="checkbox" checked> Kết quả, thông tin nguồn, đáp án kiểm chứng và đánh giá hữu ích</label><label class="check-line"><input id="save-conversation" type="checkbox"> Nội dung hội thoại</label><label class="check-line"><input id="save-sources" type="checkbox"> Nội dung nguồn và tệp gốc</label><div class="note-card" id="save-preview">Mặc định chỉ giữ kết quả mẫu và tên / loại nguồn. Bao gồm đáp án kiểm chứng đã dùng. Không thể mở lại nội dung gốc nếu chưa chọn lưu.</div><details style="margin-top:12px"><summary>Xem nội dung sẽ xuất / lưu</summary><div id="record-preview" class="source-text" style="margin-top:10px;max-height:220px;overflow:auto"></div></details><p class="fine-print">Hội thoại có thể chứa đoạn trích dữ liệu nhạy cảm. Tệp media lớn có thể vượt dung lượng trình duyệt. Tệp xuất ra ngoài ứng dụng phải được quản lý riêng.</p>`,
          {
            submitText: exportOnly ? "Tải tệp JSON" : "Đồng ý lưu",
            onSubmit: async () => {
              const opts = {
                results: $("save-results").checked,
                conversation: $("save-conversation").checked,
                sources: $("save-sources").checked,
              };
              if (!opts.results && !opts.conversation && !opts.sources)
                return formError("Chọn ít nhất một loại dữ liệu.");
              $("modal-submit").disabled = true;
              try {
                const record = await makeRecord(s, opts);
                if (exportOnly) {
                  download(
                    "mfi-ho-so-" + record.id + ".json",
                    JSON.stringify(record, null, 2),
                  );
                  closeDialog();
                  toast("Đã tạo tệp tải xuống; không gửi đến dịch vụ.");
                } else {
                  const next = savedRecords.filter((x) => x.id !== record.id);
                  next.unshift(record);
                  writeSaved(next);
                  if (view === "check") s.savedId = record.id;
                  closeDialog();
                  render();
                  toast("Đã lưu trên trình duyệt của thiết bị này.");
                }
              } catch (e) {
                formError(
                  "Chưa lưu được: " +
                    e.message +
                    " Phiên vẫn được giữ. Có thể thử lại hoặc xuất ra tệp.",
                );
                if ($("modal-submit")) $("modal-submit").disabled = false;
              }
            },
          },
        );
        updateRecordPreview(s);
      }
      function baseUpdateRecordPreview(s = previewRecord || context()) {
        const preview = $("record-preview");
        if (!preview) return;
        const mask = (t) =>
          String(t || "")
            .replace(
              /[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi,
              "[email đã che trong preview]",
            )
            .replace(/\b\d{6,}\b/g, "[chuỗi số đã che trong preview]");
        const lines = ["Tên: " + s.title];
        if ($("save-results").checked)
          lines.push(
            "Kết quả mô phỏng: " +
              s.runs.length +
              " lần; thông tin nguồn: " +
              s.evidence.map((e) => e.name).join(", "),
          );
        if ($("save-conversation").checked)
          lines.push(
            "Hội thoại sẽ gồm toàn bộ " +
              s.messages.filter((m) => m.kind !== "run").length +
              " tin nhắn. Xem trước 3 tin đầu:",
            ...s.messages
              .filter((m) => m.kind !== "run")
              .slice(0, 3)
              .map((m) => mask(m.text).slice(0, 500)),
          );
        if ($("save-sources").checked)
          lines.push(
            "Nguồn được chọn lưu:",
            ...s.evidence.map(
              (e) =>
                e.name +
                ": " +
                (e.content
                  ? mask(e.content).slice(0, 300)
                  : "[tệp gốc, nếu có]"),
            ),
          );
        lines.push(
          "Chỉ preview được che email / chuỗi số; bản JSON giữ nội dung các mục bạn chọn. Không tự ẩn mọi loại thông tin nhạy cảm.",
        );
        preview.textContent = lines.join("\n");
      }
      function cleanSavedAgent(raw) {
        if (!raw || typeof raw !== "object") return null;
        const facts = {};
        for (const q of AGENT_QUESTIONS) {
          const f = raw.facts?.[q.fact];
          if (f && [true, false, null].includes(f.value))
            facts[q.fact] = {
              value: f.value,
              provenance:
                f.provenance === "SELF_DECLARED"
                  ? "SELF_DECLARED"
                  : "DEMO_SOURCE",
            };
        }
        const baseline = ["high", "medium", "low", "none"].includes(
          raw.baseline,
        )
          ? raw.baseline
          : "none";
        return {
          facts,
          topics: [],
          asked: Array.isArray(raw.asked)
            ? raw.asked
                .filter((x) => AGENT_QUESTIONS.some((q) => q.id === x))
                .slice(0, 2)
            : [],
          answers: Array.isArray(raw.answers)
            ? raw.answers
                .filter(
                  (x) =>
                    AGENT_QUESTIONS.some((q) => q.id === x.questionId) &&
                    ["yes", "no", "unknown", "skip"].includes(x.answer),
                )
                .slice(0, 2)
                .map((x) => ({ questionId: x.questionId, answer: x.answer }))
            : [],
          baseline,
          priority: riskMax(baseline, rulesPriority(facts)),
          state: "ended",
          gate: "EXPLAIN_ONLY",
          current: null,
          selection: null,
          termination: "SAVED_SNAPSHOT",
          revision: 0,
        };
      }

      function baseSafeRecord(r) {
        if (!validRecord(r))
          throw new Error(
            "Không đúng định dạng hồ sơ MFI prototype phiên bản 1.",
          );
        const string = (v, n = 5000) => String(v ?? "").slice(0, n),
          id = (v) => {
            const t = string(v, 100);
            if (!/^[\w.-]+$/.test(t))
              throw new Error("Mã đối tượng không hợp lệ.");
            return t;
          };
        const cleanItem = (e) => {
          if (!e || !KIND[e.kind]) throw new Error("Loại nguồn không hợp lệ.");
          let dataUrl = string(e.dataUrl, 140000000);
          if (
            dataUrl &&
            !/^data:(image\/(png|jpeg|webp)|audio\/[a-z0-9.+-]+|video\/[a-z0-9.+-]+)(;[^,]*)?,/i.test(
              dataUrl,
            )
          )
            throw new Error("Dữ liệu media không được hỗ trợ.");
          return {
            id: id(e.id),
            kind: e.kind,
            name: string(e.name, 160),
            version: Math.max(1, Math.min(100000, Number(e.version) || 1)),
            size: Math.max(0, Number(e.size) || 0),
            demo: !!e.demo,
            status: "ready",
            selected: true,
            origins: Array.isArray(e.origins)
              ? e.origins.slice(0, 20).map((x) => string(x, 200))
              : [],
            missing: !!e.missing,
            removed: !!e.removed,
            content: string(e.content, e.kind === "html" ? 250000 : 5000),
            dataUrl,
            extraction: e.extraction
              ? {
                  text: string(e.extraction.text),
                  applied: !!e.extraction.applied,
                  skipped: !!e.extraction.skipped,
                }
              : null,
          };
        };
        if (
          r.runs.length > 50 ||
          r.evidence.length > 100 ||
          r.messages.length > 1000
        )
          throw new Error("Hồ sơ vượt giới hạn nhập thử.");
        const evidence = r.evidence.map(cleanItem),
          runs = r.runs.map((run, i) => {
            if (
              !Array.isArray(run.items) ||
              !Array.isArray(run.jobs) ||
              run.items.length > 100 ||
              run.jobs.length > 30
            )
              throw new Error("Cấu trúc lần phân tích không hợp lệ.");
            const items = run.items.map(cleanItem),
              jobs = run.jobs.map((j) => ({
                id: id(j.id),
                kind: KIND[j.kind] ? j.kind : "text",
                label: string(j.label, 160),
                icon: KIND[j.kind]?.[0] || "file",
                sourceIds: Array.isArray(j.sourceIds)
                  ? j.sourceIds.filter((v) => items.some((e) => e.id === v))
                  : [],
                status: [
                  "done",
                  "degraded",
                  "abstained",
                  "error",
                  "unavailable",
                  "cancelled",
                  "expired",
                ].includes(j.status)
                  ? j.status
                  : "expired",
                reason: string(j.reason, 1000),
                finding: string(j.finding, 1000),
                level: ["high", "medium", "low"].includes(j.level)
                  ? j.level
                  : "",
                needle: string(j.needle, 200),
              }));
            return {
              id: id(run.id),
              number: i + 1,
              inputVersion: Number(run.inputVersion) || 1,
              items,
              jobs,
              status: ["completed", "cancelled", "expired"].includes(run.status)
                ? run.status
                : "expired",
              scenario: SCENARIOS[run.scenario] ? run.scenario : "normal",
              modelVersion: string(run.modelVersion, 160),
              snapshotOnly: true,
              agent: cleanSavedAgent(run.agent),
              initialRulePriority: ["high", "medium", "low"].includes(
                run.initialRulePriority,
              )
                ? run.initialRulePriority
                : "none",
            };
          });
        return {
          format: "MFI_DEMO_CASE",
          version: 1,
          id: id(r.id),
          title: string(r.title, 100),
          evidence,
          runs,
          messages: r.messages
            .filter((m) => m && ["user", "assistant"].includes(m.role))
            .map((m) => ({
              id: id(m.id),
              role: m.role,
              text: string(m.text),
              kind: m.kind === "knowledge" ? "knowledge" : "explanation",
              runId: runs.some((x) => x.id === m.runId) ? m.runId : undefined,
              refs: Array.isArray(m.refs)
                ? m.refs.filter((v) => evidence.some((e) => e.id === v))
                : [],
              knowledge: SOURCES[m.knowledge] ? m.knowledge : undefined,
              unverified: !!m.unverified,
            })),
          activeRun: runs.at(-1)?.id || "",
          savedSources: !!r.savedSources,
          questions: {},
          actions: {},
          prototype: true,
        };
      }
      async function importRecord(file) {
        if (!file) return;
        if (file.size > 150 * 1048576)
          return toast("Tệp JSON quá lớn (giới hạn nhập 150 MB).");
        try {
          const record = safeRecord(JSON.parse(await file.text()));
          dialog(
            "Nhập hồ sơ lên thiết bị này?",
            `<p><b>${esc(record.title)}</b></p><p>${record.runs.length} lần phân tích · ${record.evidence.length} nguồn. Dữ liệu sẽ được lưu vào trình duyệt khi bạn đồng ý. Không có mã HTML hoặc script nào trong tệp được thực thi.</p>`,
            {
              submitText: "Đồng ý nhập",
              onSubmit: () => {
                try {
                  record.id = "import-" + Date.now() + "-" + uid("case");
                  writeSaved([record, ...savedRecords]);
                  closeDialog();
                  activeSaved = record.id;
                  setView("case");
                  toast("Đã nhập bản hồ sơ riêng.");
                } catch (e) {
                  formError("Chưa nhập được: " + e.message);
                }
              },
            },
          );
        } catch (e) {
          toast("Không nhập được tệp: " + e.message);
        }
      }
      function renameDialog(id) {
        const saved = id
            ? savedRecords.find((x) => x.id === id)
            : view === "case"
              ? context()
              : null,
          s = saved || current();
        dialog(
          "Đổi tên " + (saved ? "hồ sơ đã lưu" : "phiên tạm"),
          `<div class="field"><label for="new-title">Tên</label><input id="new-title" maxlength="100" value="${esc(s.title)}"></div>`,
          {
            submitText: "Lưu tên",
            onSubmit: () => {
              const title = $("new-title").value.trim();
              if (!title) return formError("Nhập tên để nhận ra phiên này.");
              try {
                if (saved)
                  writeSaved(
                    savedRecords.map((x) =>
                      x.id === s.id ? { ...x, title } : x,
                    ),
                  );
                else s.title = title;
                closeDialog();
                render();
              } catch (e) {
                formError("Chưa đổi được tên: " + e.message);
              }
            },
          },
        );
      }
      function deleteSaved(id) {
        const r = savedRecords.find((x) => x.id === (id || activeSaved));
        if (!r) return;
        confirmAction(
          "Xóa hồ sơ đã lưu?",
          "Xóa “" +
            r.title +
            "” khỏi bộ nhớ ứng dụng trong trình duyệt này. Không xóa bản đã xuất, thiết bị khác hoặc phiên tạm đang mở.",
          "Xóa hồ sơ",
          () => {
            try {
              writeSaved(savedRecords.filter((x) => x.id !== r.id));
              activeSaved = null;
              setView("history");
              toast("Đã xóa hồ sơ đã lưu.");
            } catch (e) {
              toast("Chưa xóa được: " + e.message);
            }
          },
        );
      }
      function reopenSaved(id) {
        const r = savedRecords.find((x) => x.id === (id || activeSaved));
        if (!r) return;
        const s = createSession();
        s.title = r.title + " · kiểm tra mới";
        s.evidence = r.evidence.map((e) => ({
          ...snapshotItem(e),
          id: uid("source"),
          selected: !e.missing && !e.removed,
          status: e.missing || e.removed ? "invalid" : "ready",
          error:
            e.missing || e.removed
              ? "Bản này không có nội dung gốc. Bỏ nguồn và chọn lại tệp; không phân tích từ bản tóm tắt."
              : "",
        }));
        s.draftVersion = 1;
        addMessage(
          "assistant",
          "Đã mở bản nháp mới từ hồ sơ. Kết quả đã lưu không bị thay đổi; các nguồn không lưu nội dung gốc cần được chọn lại.",
        );
        activeSaved = null;
        setView("check");
        setPanel("evidence");
      }

      function basePrivacyDialog() {
        dialog(
          "Dữ liệu ở đâu?",
          `<div class="section-label">Phiên tạm</div><p>Tệp và hội thoại ở bộ nhớ trang đang mở. Prototype không gọi backend, OCR hoặc LLM; không tải URL nghi vấn. Đóng hoặc tải lại trang sẽ mất phiên tạm. Đây là phiên UI cục bộ; TTL backend trong Architecture là yêu cầu tích hợp riêng, chưa được kiểm chứng bằng giao diện này.</p><div class="section-label">Khi bạn chủ động lưu</div><p>Chỉ các mục bạn chọn được lưu bằng localStorage của trình duyệt này. Tệp gốc và hội thoại mặc định không được chọn. Không có đồng bộ hoặc cơ chế mã hóa riêng của ứng dụng.</p><div class="section-label">Nguồn tham khảo</div><p>Liên kết Norton / FTC chỉ mở khi bạn chọn. Khi mở, trình duyệt sẽ truy cập website đó theo cách thông thường.</p><div class="row-actions">${btn("Xem hồ sơ đã lưu", "nav", 'data-view="history"', "small")}${btn("Research Workspace riêng", "research", "", "small ghost")}</div>`,
        );
      }
      function urgentDialog() {
        dialog(
          "Ưu tiên điều bạn có thể làm ngay",
          `<p>Không cần chờ phân tích. Chọn điều đã xảy ra để xem hướng dẫn phù hợp; lựa chọn ở đây không tự gửi báo cáo hoặc liên hệ ai.</p><div class="field"><label for="incident-type">Tình huống</label><select id="incident-type"><option value="account">Đã cung cấp thông tin tài khoản / mã xác thực</option><option value="money">Đã làm theo yêu cầu tài chính</option><option value="device">Đã cài ứng dụng hoặc cấp quyền thiết bị</option></select></div><div id="incident-advice" class="note-card">Dùng một kênh chính thức độc lập để liên hệ đơn vị quản lý tài khoản, kiểm tra quyền truy cập và làm theo hướng dẫn của họ. Không dùng liên hệ nằm trong tin nhắn nghi vấn.</div><p>${refLink("ftc")}</p><p class="fine-print">Nguồn FTC có hướng dẫn cho Mỹ; không mặc định số liên hệ hoặc quy định đó áp dụng tại Việt Nam. Prototype không thực hiện giao dịch hay cam kết khôi phục thiệt hại.</p>`,
        );
      }


      function ratingBar(r,s){
        const value=s.ratings?.[r.id];
        return `<div class="result-rating" role="group" aria-label="Đánh giá mức hữu ích"><span>Kết quả này có hữu ích với bạn?</span>${[['useful','Hữu ích'],['not_useful','Chưa hữu ích']].map(([v,t])=>`<button class="btn small ${value===v?'rating-selected':'ghost'}" data-action="rate-result" data-run="${r.id}" data-value="${v}" aria-pressed="${value===v}">${t}</button>`).join('')}${value?'<small>Đã ghi trong phiên tạm; chỉ lưu nếu bạn chọn lưu kết quả.</small>':''}${value==='not_useful'?btn('Báo nhầm / bỏ sót hoặc góp ý','feedback','','small ghost'):''}</div>`;
      }
      function finishDialog(){
        const s=current();if(s.completed)return;
        const active=s.runs.find(isActive);
        if(active){dialog('Còn lượt đang xử lý','<p>Chờ kết quả hoặc yêu cầu dừng rồi nhận xác nhận trước khi hoàn tất phiên. Không tự coi tác vụ đã dừng.</p>',{submitText:'Xem tiến trình',onSubmit:()=>{closeDialog();setPanel('progress','',active.id);}});return;}
        if(!selectedRun())return toast('Chưa có kết quả để hoàn tất.');
        if(['ready','asking','evaluating','continue'].includes(selectedRun().agent?.state))return toast('Kết thúc kiểm chứng hoặc xem kết quả hiện tại trước khi hoàn tất phiên.');
        saveDialog(false,undefined,true);
      }
      function saveDialog(exportOnly=false,chosen,finishAfter=false){
        beforeCompletionSaveDialog(exportOnly,chosen);
        if(!exportOnly&&finishAfter&&$('modal').open){
          const session=current(),submit=modalSubmit;
          $('modal-title').textContent='Lưu và hoàn tất phiên';
          $('modal-submit').textContent='Lưu và hoàn tất';
          $('modal').querySelector('.modal-content').insertAdjacentHTML('afterbegin','<p>Chọn dữ liệu muốn lưu vào lịch sử trên thiết bị. Bạn cũng có thể kết thúc không lưu.</p>');
          $('modal').querySelector('.modal-footer').insertAdjacentHTML('afterbegin',btn('Kết thúc không lưu','finish-without-save','','ghost'));
          $('modal').querySelector('.modal-content').insertAdjacentHTML('beforeend','<p class="fine-print">Kết thúc không lưu: không tạo bản lịch sử mới. Bản tạm còn để xem trong trang này, tải lại hoặc đóng trang sẽ mất. Bản đã lưu trước đó, nếu có, vẫn được giữ.</p>');
          modalSubmit=async()=>{await submit();if(!$('modal').open&&session.savedId&&savedRecords.some(r=>r.id===session.savedId))completeSession(session,true);};
        }
      }
      function completeSession(s,saved){
        if(s.runs.some(isActive)||s.completed)return;
        clearTimeout(replyTimers.get(s.id));replyTimers.delete(s.id);s.assistantBusy=false;
        s.completed=true;s.completionSaved=!!saved;s.showCompletedResult=false;s.chatOpen=false;s.inputMode='result';
        closeDialog();closePanel();view='check';render();$('stage').scrollTop=0;say(saved?'Đã lưu và hoàn tất phiên.':'Đã hoàn tất, không lưu thêm vào lịch sử.');
      }
      function completedSessionView(s){
        const r=selectedRun(s),rating=s.ratings?.[r?.id],stored=s.savedId&&savedRecords.find(x=>x.id===s.savedId),ratingSaved=rating&&stored?.ratings?.[r?.id]===rating;
        return `<section class="session-complete"><div class="eyebrow">Phiên đã hoàn tất</div><h1>Đã xong lần kiểm tra này</h1><p>${s.completionSaved?'Đã lưu bản bạn chọn vào lịch sử trên thiết bị này.':stored?'Lần hoàn tất này không lưu thêm. Bản đã lưu trước đó vẫn ở lịch sử.':'Phiên này không được lưu vào lịch sử. Bản tạm chỉ còn trong trang đang mở.'}</p>${rating?`<p>Đánh giá của bạn: <b>${rating==='useful'?'Hữu ích':'Chưa hữu ích'}</b>${ratingSaved?' · có trong bản đã lưu.':' · chỉ trong phiên tạm.'}</p>`:''}<div class="row-actions">${btn('Kiểm tra nội dung khác','new','','primary')}${stored?btn('Mở hồ sơ đã lưu','open-saved',`data-id="${s.savedId}"`,'small'):''}${btn(s.showCompletedResult?'Thu gọn kết quả':'Xem lại kết quả','completion-review','','small ghost')}</div><p class="fine-print">Không gửi đánh giá hoặc dữ liệu cho dịch vụ; không tự dùng làm dữ liệu huấn luyện.</p></section>${s.showCompletedResult&&r?runCard(r,s):''}`;
      }
      function renderCheck(s){return s.completed?completedSessionView(s):beforeCompletionRenderCheck(s);}
      function renderSidebar(){beforeCompletionRenderSidebar();for(const el of $('sidebar').querySelectorAll('.recent [data-id]')){const s=sessions.find(s=>s.id===el.dataset.id);if(s?.completed&&el.querySelector('span'))el.querySelector('span').textContent=s.title+' · Đã hoàn tất';}if(sessions.some(s=>s.completed)){const heading=$('sidebar').querySelector('.recent .side-label');if(heading)heading.textContent='Phiên trong trang';}}
      function renderCase(){const s=context(),ratings=Object.entries(s.ratings||{});return beforeCompletionRenderCase()+(ratings.length?`<section class="saved-ratings"><h3>Đánh giá hữu ích đã lưu</h3>${ratings.map(([id,v])=>`<p>Lần ${s.runs.find(r=>r.id===id)?.number||'?'}: ${v==='useful'?'Hữu ích':'Chưa hữu ích'}</p>`).join('')}</section>`:'');}
      function renderComposer(){beforeCompletionRenderComposer();if(current().completed)$('composer-wrap').hidden=true;}
      function analyze(options={}){if(current().completed)return toast('Phiên đã hoàn tất. Chọn Kiểm tra nội dung khác để bắt đầu phiên mới.');return beforeCompletionAnalyze(options);}
      async function makeRecord(s,opts){const record=await beforeCompletionMakeRecord(s,opts);record.ratings=opts.results?Object.fromEntries(Object.entries(s.ratings||{}).filter(([id,value])=>s.runs.some(r=>r.id===id)&&['useful','not_useful'].includes(value))):{};return record;}
      function safeRecord(raw){const record=beforeCompletionSafeRecord(raw);record.ratings=Object.fromEntries(Object.entries(raw.ratings||{}).filter(([id,value])=>record.runs.some(r=>r.id===id)&&['useful','not_useful'].includes(value)));return record;}
      function updateRecordPreview(s=previewRecord||context()){beforeCompletionUpdateRecordPreview(s);if($('save-results')?.checked&&$('record-preview'))$('record-preview').textContent+='\nĐánh giá hữu ích sẽ lưu: '+Object.entries(s.ratings||{}).map(([id,value])=>'lần '+(s.runs.find(r=>r.id===id)?.number||'?')+': '+(value==='useful'?'Hữu ích':'Chưa hữu ích')).join('; ');}
      function renderInspector(){beforeCompletionRenderInspector();if(!current().completed||!panel)return;const node=$('inspector');if(panel.type==='evidence'){const r=selectedRun();node.querySelector('.inspector-body').innerHTML=`<p>Phiên đã hoàn tất · nguồn chỉ đọc.</p>${(r?.items||[]).map(e=>`<p>${sourceCitation(e,r.id)}</p>`).join('')}${btn('Đóng chi tiết','close-panel','','primary')}`;}for(const el of node.querySelectorAll('[data-action]'))if(['review','capture','edit-source','purge-source','remove-draft','apply-extraction','skip-extraction'].includes(el.dataset.action))el.remove();}
      document.addEventListener('click',event=>{
        const el=event.target.closest('[data-action]');if(!el||el.disabled)return;
        const action=el.dataset.action,s=current(),handled=['finish-session','finish-without-save','completion-review','rate-result'];
        const mutating=['analyze','draft-open','attach','chat-open','send','sample','samples','agent-example','agent-begin','agent-submit','review','capture','edit-source','purge-source','remove-draft','apply-extraction','skip-extraction','retry','retry-menu','retry-old'];
        if(s.completed&&mutating.includes(action)){event.preventDefault();event.stopImmediatePropagation();toast('Phiên đã hoàn tất. Chọn Kiểm tra nội dung khác để bắt đầu phiên mới.');return;}
        if(!handled.includes(action))return;event.preventDefault();event.stopImmediatePropagation();
        if(action==='finish-session')finishDialog();
        if(action==='finish-without-save')completeSession(s,false);
        if(action==='completion-review'){s.showCompletedResult=!s.showCompletedResult;render();}
        if(action==='rate-result'&&!s.completed){const r=runById(el.dataset.run);if(!r||isActive(r)||!['useful','not_useful'].includes(el.dataset.value))return;s.ratings||={};if(s.ratings[r.id]===el.dataset.value)delete s.ratings[r.id];else s.ratings[r.id]=el.dataset.value;render();say('Đánh giá chỉ được ghi trong phiên tạm.');}
      },true);

      // One delegated dispatcher keeps every control in this standalone file.
      document.addEventListener("click", async (event) => {
        const control = event.target.closest("[data-action]");
        if (!control || control.disabled) return;
        const a = control.dataset.action,
          id = control.dataset.id,
          runId = control.dataset.run,
          kind = control.dataset.kind;
        const s = current();
        try {
          switch (a) {
            case "nav":
              closeDialog();
              if (control.dataset.view === "check") activeSaved = null;
              setView(control.dataset.view);
              break;
            case "retry-menu":
              if (selectedRun(s)) retryRun(selectedRun(s).id);
              break;
            case "agent-examples":
              agentExamplesDialog();
              break;
            case "agent-example":
              await loadAgentExample(id);
              break;
            case "agent-begin":
              issueQuestion(runById(runId));
              break;
            case "agent-submit":
              submitAgentAnswer(runId);
              break;
            case "agent-end":
              endAgent(runId);
              break;
            case "toggle-details": {
              const r = runById(runId, context());
              if (r) {
                r.reveal = !r.reveal;
                render();
              }
              break;
            }
            case "chat-open":
              enterChat(runId);
              break;
            case "chat-close":
              leaveChat();
              break;
            case "draft-open":
              showDraft();
              attachDialog();
              break;
            case "draft-close":
              persistComposer();
              s.inputMode = "result";
              s.chatOpen = false;
              render();
              break;
            case "new":
              persistComposer();
              createSession();
              if ($("composer-input")) $("composer-input").value = "";
              activeSaved = null;
              setView("check");
              break;
            case "session":
              persistComposer();
              currentId = id;
              if ($("composer-input"))
                $("composer-input").value = current().composer;
              activeSaved = null;
              setView("check");
              break;
            case "open-nav":
              mobileNav = true;
              renderSidebar();
              break;
            case "close-nav":
              mobileNav = false;
              renderSidebar();
              break;
            case "menu":
              menuOpen = !menuOpen;
              renderMenu();
              break;
            case "close-modal":
              closeDialog();
              break;
            case "close-panel":
              closePanel();
              break;
            case "evidence":
              closeDialog();
              setPanel("evidence");
              break;
            case "attach":
              s.inputMode = "draft";
              s.chatOpen = false;
              attachDialog();
              break;
            case "input-kind":
              inputDialog(kind);
              break;
            case "starter-url":
              inputDialog("url");
              break;
            case "edit-source": {
              const e = itemById(id);
              if (e) inputDialog(e.kind, e);
              else
                toast("Nguồn cũ không còn trong bản nháp. Hãy thêm nguồn mới.");
              break;
            }
            case "choose-files":
              closeDialog();
              $("files").accept =
                ".txt,.html,.htm,.png,.jpg,.jpeg,.webp,.mp3,.wav,.m4a,.mp4,.mov,.webm";
              $("files").click();
              break;
            case "file-kind":
              $("files").accept =
                kind === "audio"
                  ? ".mp3,.wav,.m4a"
                  : ".png,.jpg,.jpeg,.webp,.mp4,.mov,.webm";
              $("files").click();
              break;
            case "demo":
              demoDialog();
              break;
            case "samples":
              samplesDialog();
              break;
            case "sample":
              await addSample(kind);
              break;
            case "source":
              setPanel("source", id, runId, control.dataset.task);
              break;
            case "source-draft":
              setPanel("source", id);
              break;
            case "review":
              closeDialog();
              setPanel("review", id);
              break;
            case "apply-extraction":
              applyExtraction(id);
              break;
            case "skip-extraction":
              applyExtraction(id, true);
              break;
            case "capture":
              captureSource(itemById(id) || itemById(id, runId, context()));
              break;
            case "remove-draft":
              removeSource(id);
              break;
            case "purge-source":
              removeSource(id, true);
              break;
            case "copy-source": {
              const e = itemById(id, runId, context());
              if (!e) break;
              try {
                await navigator.clipboard.writeText(e.content);
                toast("Đã sao chép URL.");
              } catch {
                dialog(
                  "Sao chép URL",
                  `<div class="field"><label for="copy-value">Chọn và sao chép</label><input id="copy-value" readonly value="${esc(e.content)}"></div>`,
                );
                $("copy-value").select();
              }
              break;
            }
            case "seek": {
              const media = $("inspector").querySelector("audio,video");
              if (media) {
                media.currentTime = Number(control.dataset.time) || 0;
                toast(
                  "Đã chuyển tới mốc thử " + control.dataset.time + " giây.",
                );
              }
              break;
            }
            case "heatmap": {
              const p = $("inspector").querySelector(".source-preview");
              if (p) {
                p.classList.toggle("mock-heatmap");
                toast("Lớp chú ý chỉ minh họa bố cục, không tính từ tệp.");
              }
              break;
            }
            case "analyze":
              analyze();
              break;
            case "retry":
              if (view === "case") {
                reopenSaved(activeSaved);
              } else retryRun(runId);
              break;
            case "retry-old": {
              const r = runById(runId);
              if (r?.items.some((e) => e.missing || e.removed)) {
                formError(
                  "Không còn đủ nguồn gốc. Hãy dùng bản nháp và bổ sung tệp.",
                );
                break;
              }
              const recover = $("retry-recover")?.checked;
              closeDialog();
              analyze({
                items: r?.items,
                inputVersion: r.inputVersion,
                ignoreReview: true,
                recover,
              });
              break;
            }
            case "cancel-run":
              cancelRun(runId);
              break;
            case "finish-long": {
              const r = runById(runId);
              if (!r) break;
              r.slow = false;
              r.jobs.forEach((j) => completeJob(r, j));
              finalizeRun(s, r);
              render();
              break;
            }
            case "reconnect": {
              const r = runById(runId);
              if (r) {
                r.reconnected = true;
                continueRun(s, r);
                render();
                toast("Đã nối lại cùng lần phân tích, không gửi yêu cầu mới.");
              }
              break;
            }
            case "reconcile": {
              const r = runById(runId);
              if (r?.status === "reconciling") {
                continueRun(s, r);
                render();
                toast("Đã đối soát: yêu cầu mẫu tồn tại, tiếp tục cùng mã.");
              }
              break;
            }
            case "unfollow":
              s.following = false;
              render();
              break;
            case "follow":
              s.following = true;
              render();
              break;
            case "progress":
              setPanel("progress", "", runId);
              break;
            case "actions":
              setPanel("actions", "", runId);
              break;
            case "answer":
              answerQuestion(
                runId,
                control.dataset.key,
                control.dataset.answer,
              );
              break;
            case "send":
              sendChat();
              break;
            case "stop-reply":
              clearTimeout(replyTimers.get(s.id));
              replyTimers.delete(s.id);
              s.assistantBusy = false;
              addMessage(
                "assistant",
                "Đã dừng soạn câu trả lời. Tác vụ phân tích, nếu có, không bị dừng.",
              );
              render();
              break;
            case "retry-reply": {
              const m = s.messages.find((x) => x.id === id);
              if (m) sendChat(m.retryText, true);
              break;
            }
            case "analyze-message": {
              const m = s.messages.find((x) => x.id === id);
              if (m) {
                addEvidence(
                  /^https?:\/\/\S+$/i.test(m.text) && canonicalURL(m.text)
                    ? "url"
                    : "text",
                  "Nội dung trong hội thoại",
                  m.text,
                );
                analyze();
              }
              break;
            }
            case "dismiss-intent": {
              const m = s.messages.find((x) => x.id === id);
              if (m) m.promptAnalysis = false;
              render();
              toast(
                "Đã giữ nội dung trong hội thoại, không đưa vào phân tích.",
              );
              break;
            }
            case "ask-guide":
              closeDialog();
              activeSaved = null;
              setView("check");
              sendChat("Hướng dẫn cách nhận biết một yêu cầu đáng ngờ");
              break;
            case "article":
              guideTopic = id;
              setView("article");
              break;
            case "article-chat":
              activeSaved = null;
              setView("check");
              sendChat(
                "Hướng dẫn: " + (GUIDES.find((g) => g.id === id)?.title || ""),
              );
              break;
            case "article-evidence":
              activeSaved = null;
              setView("check");
              attachDialog();
              break;
            case "reset-guides":
              guideQuery = "";
              render();
              break;
            case "urgent":
              urgentDialog();
              break;
            case "privacy":
              privacyDialog();
              break;
            case "save":
              saveDialog();
              break;
            case "export":
              saveDialog(true);
              break;
            case "export-saved": {
              const record = savedRecords.find((x) => x.id === id);
              if (record) saveDialog(true, record);
              break;
            }
            case "rename":
              renameDialog(view === "case" ? activeSaved : undefined);
              break;
            case "rename-saved":
              renameDialog(id);
              break;
            case "delete-saved":
              deleteSaved(id);
              break;
            case "open-saved":
              activeSaved = id;
              setView("case");
              break;
            case "reopen-saved":
              reopenSaved(id);
              break;
            case "reset-history":
              historyQuery = "";
              historyFilter = "all";
              render();
              break;
            case "import":
              $("import-file").click();
              break;
            case "compare":
              compareLeft = "";
              compareRight = "";
              setView("compare");
              break;
            case "back-case":
              setView("case");
              break;
            case "use-run":
              s.activeRun = runId;
              activeSaved = null;
              setView("check");
              $("composer-input")?.focus();
              break;
            case "feedback":
              feedbackDialog();
              break;
            case "reset":
              confirmAction(
                "Đặt lại phiên tạm?",
                "Xóa hội thoại, nguồn và kết quả của phiên này trong bộ nhớ trang. Tác vụ mô phỏng sẽ dừng. Bản đã lưu và tệp tải xuống không bị xóa.",
                "Đặt lại",
                () => {
                  s.runs.forEach(clearRunTimers);
                  clearTimeout(replyTimers.get(s.id));
                  for (const e of s.evidence)
                    if (e.previewUrl?.startsWith("blob:"))
                      URL.revokeObjectURL(e.previewUrl);
                  sessions = sessions.filter((x) => x.id !== s.id);
                  createSession();
                  if ($("composer-input")) $("composer-input").value = "";
                  setView("check");
                },
              );
              break;
            case "jump-new":
              $("stage").scrollTop = $("stage").scrollHeight;
              hasNewUpdate = false;
              $("jump-new").hidden = true;
              break;
            case "research":
              closeDialog();
              setView("research");
              break;
            case "research-start":
              research.condition = $("research-condition").value;
              research.stage = "decision";
              research.started = performance.now();
              render();
              break;
            case "research-decision":
              if (!$("research-choice").value) {
                toast("Chọn một quyết định trước khi nộp.");
                break;
              }
              research.choice = $("research-choice").value;
              research.duration = Math.round(
                performance.now() - research.started,
              );
              research.stage = "probe";
              render();
              break;
            case "research-finish": {
              const probe = $("research-probe").value.trim();
              if (!probe || !SAMPLE_TEXT.includes(probe)) {
                toast(
                  "Chọn một đoạn nguyên văn có trong nguồn để ghi vị trí bằng chứng.",
                );
                break;
              }
              research.probe = probe;
              research.records.push({
                prototype: true,
                condition: research.condition,
                choice: research.choice,
                response_ms: research.duration,
                evidence_quote: probe,
                evidence_start: SAMPLE_TEXT.indexOf(probe),
                graded: false,
              });
              research.stage = "done";
              render();
              break;
            }
            case "research-export":
              download(
                "mfi-h1-luot-thu.json",
                JSON.stringify(
                  {
                    format: "MFI_H1_PROTOCOL_DEMO",
                    not_research_results: true,
                    records: research.records,
                  },
                  null,
                  2,
                ),
              );
              break;
            case "research-reset":
              research.stage = "setup";
              research.choice = "";
              research.probe = "";
              render();
              break;
            default:
              toast("Chưa nhận ra thao tác này.");
              console.warn("Unhandled action", a);
          }
        } catch (error) {
          console.error(error);
          toast(
            "Không hoàn tất được thao tác. Dữ liệu phiên vẫn ở trang; hãy thử lại.",
          );
        }
      });
      document.addEventListener("submit", async (e) => {
        if (e.target.id !== "modal-form") return;
        e.preventDefault();
        try {
          await modalSubmit?.();
        } catch (error) {
          formError("Chưa thực hiện được: " + error.message);
        }
      });
      document.addEventListener("input", (e) => {
        const el = e.target;
        if (el.id === "composer-input") {
          current().composer = el.value;
          const b = $("analyze-button");
          if (b)
            b.disabled =
              !el.value.trim() &&
              !current().evidence.some(
                (x) =>
                  x.selected !== false && x.status !== "invalid" && !x.removed,
              );
          el.style.height = "auto";
          el.style.height = Math.min(132, el.scrollHeight) + "px";
        }
        if (el.id === "history-search" || el.id === "guide-search") {
          const p = el.selectionStart;
          if (el.id === "history-search") historyQuery = el.value;
          else guideQuery = el.value;
          render();
          const next = $(el.id);
          next.focus();
          next.setSelectionRange(p, p);
        }
        if (el.id.startsWith("save-")) {
          updateRecordPreview();
          const box = $("save-preview");
          if (box)
            box.textContent = $("save-sources").checked
              ? "Có nội dung nguồn / tệp gốc được chọn. Hội thoại: " +
                ($("save-conversation").checked ? "có" : "không") +
                "."
              : "Không lưu nội dung nguồn. Hội thoại: " +
                ($("save-conversation").checked
                  ? "có, có thể chứa trích dẫn nguồn"
                  : "không") +
                ".";
        }
      });
      document.addEventListener("change", async (e) => {
        const el = e.target;
        if (el.dataset.agentAnswer) {
          const r = runById(el.dataset.agentAnswer),
            a = r?.agent;
          if (
            a?.state === "asking" &&
            ["yes", "no", "unknown", "skip"].includes(el.value)
          ) {
            a.selection = el.value;
            const button = document.querySelector(
              '[data-action="agent-submit"][data-run="' + r.id + '"]',
            );
            if (button) button.disabled = false;
            document
              .querySelectorAll(".verification-options label")
              .forEach((l) =>
                l.classList.toggle(
                  "selected",
                  l.querySelector("input").checked,
                ),
              );
          }
          return;
        }
        if (el.id === "files") {
          await receiveFiles(el.files);
          el.value = "";
        } else if (el.id === "import-file") {
          await importRecord(el.files[0]);
          el.value = "";
        } else if (el.dataset.selectSource) {
          const x = itemById(el.dataset.selectSource);
          if (x) {
            x.selected = el.checked;
            current().draftVersion++;
            render();
          }
        } else if (el.dataset.checkAction) {
          context().actions[el.dataset.checkAction] = el.value;
          toast(
            el.value === "help"
              ? "Bạn có thể mở Hướng dẫn hoặc hỏi trợ lý để xem từng bước."
              : "Đã ghi trạng thái do bạn cung cấp.",
          );
        } else if (el.id === "run-switch") {
          persistComposer();
          current().activeRun = el.value;
          current().inputMode = "result";
          current().chatOpen = false;
          closePanel();
          panelSignature = "";
          render();
        } else if (el.id === "history-filter") {
          historyFilter = el.value;
          render();
        } else if (el.id === "compare-left" || el.id === "compare-right") {
          if (el.id === "compare-left") compareLeft = el.value;
          else compareRight = el.value;
          render();
        } else if (el.id === "incident-type") {
          const texts = {
            account:
              "Dùng kênh chính thức độc lập để liên hệ đơn vị quản lý tài khoản. Kiểm tra quyền truy cập và làm theo hướng dẫn của họ; không dùng liên hệ trong nội dung nghi vấn.",
            money:
              "Liên hệ ngay đơn vị xử lý giao dịch qua kênh chính thức bạn đã biết, nêu rõ điều đã xảy ra và giữ lại bằng chứng. Không chuyển thêm tiền theo lời hứa lấy lại khoản trước.",
            device:
              "Ngừng làm theo hướng dẫn từ bên gửi. Nhờ bộ phận hỗ trợ thiết bị hoặc đơn vị có chuyên môn bạn tin cậy kiểm tra quyền truy cập và ứng dụng; dùng kênh liên hệ độc lập.",
          };
          $("incident-advice").textContent = texts[el.value];
        }
      });
      document.addEventListener("keydown", (e) => {
        if (
          e.target.id === "composer-input" &&
          e.key === "Enter" &&
          !e.shiftKey &&
          !e.isComposing
        ) {
          e.preventDefault();
          if (current().inputMode === "chat") sendChat();
          else analyze();
        }
        if (e.key === "Escape" && !$("modal").open) {
          closePanel();
          mobileNav = false;
          menuOpen = false;
          renderSidebar();
          renderMenu();
        }
      });
      $("modal").addEventListener("close", () => {
        modalSubmit = null;
      });
      let dragDepth = 0;
      document.addEventListener("dragenter", (e) => {
        if (e.dataTransfer?.types.includes("Files")) {
          e.preventDefault();
          dragDepth++;
          if (view === "check") $("drop-overlay").hidden = false;
        }
      });
      document.addEventListener("dragover", (e) => {
        if (e.dataTransfer?.types.includes("Files")) e.preventDefault();
      });
      document.addEventListener("dragleave", (e) => {
        if (--dragDepth <= 0) {
          dragDepth = 0;
          $("drop-overlay").hidden = true;
        }
      });
      document.addEventListener("drop", (e) => {
        if (!e.dataTransfer?.files.length) return;
        e.preventDefault();
        dragDepth = 0;
        $("drop-overlay").hidden = true;
        if (view === "check") receiveFiles(e.dataTransfer.files);
        else toast("Mở Kiểm tra tình huống để thêm bằng chứng.");
      });
      document.addEventListener("paste", (e) => {
        if (
          view === "check" &&
          !$("modal").open &&
          e.clipboardData?.files.length
        ) {
          e.preventDefault();
          receiveFiles(e.clipboardData.files);
        }
      });
      document.addEventListener("click", (e) => {
        if (
          menuOpen &&
          !e.target.closest("#top-menu") &&
          !e.target.closest("[data-action=menu]")
        ) {
          menuOpen = false;
          renderMenu();
        }
      });
      readSaved();
      createSession();
      render();
    
      matchMedia('(max-width:760px)').addEventListener('change',()=>{if(panel)renderInspector();});
```
