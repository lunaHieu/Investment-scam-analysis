# Phụ lục dữ liệu nhúng — MFI_04_Architecture_v0.9

> Dữ liệu JSON, mã JavaScript và SVG trích nguyên từ tài liệu nguồn để tra cứu đầy đủ. Không được thực thi khi đọc/nhập tài liệu. Đây là mã prototype/hiển thị nguồn, không phải mã ứng dụng ENG01 đã triển khai.

[Nội dung Markdown](<MFI_04_Architecture_v0.9.md>)

## data (application/json)


```json
{
  "modules": {
    "actor_user": {
      "title": "Người dùng Phổ thông",
      "sub": "Đối tượng cần rà soát nghi vấn",
      "status": "actor",
      "role": "Người nhận được tin nhắn chào mời đầu tư, đường link lạ, bản sao trang web hoặc video nghi mạo danh và cần công cụ rà soát giải thích được lý do rủi ro.",
      "inputs": [
        "Thông tin nghi vấn nhận được trong thực tế (tin nhắn, URL, HTML tĩnh, ảnh chụp màn hình/poster, video ngắn)"
      ],
      "steps": [
        "Chủ động dán văn bản, nhập đường dẫn hoặc tải tệp hiện vật lên giao diện Forensic Workbench",
        "Xem mức ưu tiên rà soát, lý do trực quan ở XAI Tầng 1 và danh sách việc cần làm cụ thể",
        "Tự thực hiện xác minh độc lập qua kênh chính thức theo checklist khuyến nghị"
      ],
      "outputs": [
        "Hiện vật đầu vào phiên rà soát (User-provided artifacts)"
      ],
      "guards": [
        "Hệ thống không tự động thu thập tin nhắn từ ứng dụng cá nhân của người dùng",
        "Không lưu trữ dữ liệu nhạy cảm của người dùng sau khi kết thúc phiên"
      ],
      "links": [
        "sys_mfi",
        "client",
        "ext_verify"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "actor_user",
        "title": "Người dùng Phổ thông",
        "state": "EXTERNAL_ROLE",
        "label": "VAI TRÒ NGOÀI",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "VAI TRÒ NGOÀI"
    },
    "actor_council": {
      "title": "Hội đồng & Chuyên viên",
      "sub": "Đánh giá KLTN 1/2/3 & NCKH",
      "status": "actor",
      "role": "Thành viên Hội đồng bảo vệ Khóa luận tốt nghiệp và nhà nghiên cứu cần thẩm định ranh giới từng đề cương, thông số kỹ thuật và cơ chế xử lý biên.",
      "inputs": [
        "Chế độ phạm vi (Scope Mode: NCKH / KLTN 1 / KLTN 2 / KLTN 3) và góc nhìn Hội đồng (Council View)"
      ],
      "steps": [
        "Chuyển đổi Scope trên thanh công cụ để khóa/mở đúng phạm vi tính năng của từng KLTN",
        "Kiểm tra bảng hồ sơ đánh giá mô hình (Brier Score; ngưỡng τ, baseline B0, độ trễ Sync/Async) và JSON API Contract",
        "Kiểm thử các kịch bản biên (CASE-01 đến CASE-12) để xác minh cơ chế hạ cấp an toàn"
      ],
      "outputs": [
        "Quyết định nghiệm thu Gate 0–G5 và đánh giá tính trung thực khoa học của từng KLTN"
      ],
      "guards": [
        "Chế độ KLTN 1/2/3 bắt buộc ẩn hoàn toàn các adapter mở rộng của đề tài NCKH"
      ],
      "links": [
        "sys_mfi",
        "client",
        "eng_hieu",
        "eng_thao",
        "eng_hung"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "actor_council",
        "title": "Hội đồng & Chuyên viên",
        "state": "EXTERNAL_ROLE",
        "label": "VAI TRÒ NGOÀI",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "VAI TRÒ NGOÀI"
    },
    "sys_mfi": {
      "title": "Hệ thống MFI-01 Sandbox",
      "sub": "Nguyên mẫu cục bộ · phiên có TTL",
      "status": "kltn",
      "role": "Nguyên mẫu rà soát ba miền lõi theo phạm vi phiên bản. Tầm nhìn sản phẩm và năng lực mục tiêu được phân biệt với triển khai hiện có.",
      "inputs": [
        "Dữ liệu đa phương thức do người dùng nạp qua Workbench (Text, URL, HTML tĩnh, Ảnh OCR, Video ngắn)"
      ],
      "steps": [
        "Kiểm tra đầu vào theo Scope; từ chối trường ngoài phạm vi thay vì lặng lẽ lọc bỏ.",
        "Adapter chuẩn hóa dữ liệu; OCR phải cho người dùng rà soát, sửa và xác nhận trước phân tích.",
        "Điều phối các lõi theo contract và nhánh thực sự được bàn giao.",
        "Giữ kết quả từng kênh, tổng hợp ưu tiên và đối chiếu vị trí bằng chứng; chưa suy ra quan hệ ngữ nghĩa."
      ],
      "outputs": [
        "AnalysisSnapshot JSON & Hồ sơ đối chiếu bằng chứng trực quan trên Forensic Workbench"
      ],
      "guards": [
        "Hiện vật/snapshot trong RAM tối đa 10 phút; polling không gia hạn, hết hạn thu hồi và dừng xử lý. Không lưu bền vững mặc định.",
        "Giữ phạm vi từng đề cương. Khả năng mục tiêu không tự thành nhiệm vụ khóa luận hoặc dịch vụ đã nghiệm thu."
      ],
      "links": [
        "actor_user",
        "actor_council",
        "ext_lists",
        "ext_bench",
        "ext_verify",
        "ext_oos"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "sys_mfi",
        "title": "Hệ thống MFI-01 Sandbox",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "MỚI HỢP ĐỒNG"
    },
    "ext_lists": {
      "title": "Danh sách Cảnh báo Ngoài",
      "sub": "SEC Alert List · IAPD Registry",
      "status": "safe",
      "role": "Nguồn dữ liệu đối chiếu pháp nhân và cảnh báo đầu tư công khai phục vụ kiểm chứng bổ sung cho phân hệ ENG-01.",
      "inputs": [
        "Tên tổ chức, thực thể chào mời đầu tư hoặc đường dẫn trích xuất từ văn bản"
      ],
      "steps": [
        "Tra cứu đối chiếu ở chế độ chỉ đọc (read-only snapshot) với danh sách cảnh báo SEC và cơ sở dữ liệu IAPD",
        "Trả trạng thái đối chiếu (UNREGISTERED_ENTITY / MATCHED_ALERT / NOT_FOUND) vào ScamResult"
      ],
      "outputs": [
        "Bằng chứng đối chiếu tham chiếu (reference_check) hỗ trợ lập luận XAI Tầng 1"
      ],
      "guards": [
        "Không kết tội tuyệt đối chỉ dựa vào việc chưa tìm thấy tên trên danh sách quốc tế"
      ],
      "links": [
        "sys_mfi",
        "eng_hieu"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "ext_lists",
        "title": "Danh sách Cảnh báo Ngoài",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "MỚI HỢP ĐỒNG"
    },
    "ext_verify": {
      "title": "Kênh Xác minh Chính thức",
      "sub": "UBCKNN · Tổng đài Ngân hàng · Người thân",
      "status": "safe",
      "role": "Các kênh xác thực độc lập ngoài hệ thống mà người dùng được hướng dẫn chủ động liên hệ trước khi thực hiện giao dịch tài chính.",
      "inputs": [
        "Danh sách khuyến nghị kiểm chứng (verification_checklist) sinh ra từ phiên rà soát"
      ],
      "steps": [
        "Người dùng đối chiếu giấy phép công ty chứng khoán/quỹ đầu tư trên cổng thông tin UBCKNN",
        "Người dùng truy cập ứng dụng chính thức của ngân hàng thay vì bấm vào đường link lạ",
        "Người dùng gọi điện thoại qua số đã lưu trong danh bạ để xác minh khi nghi ngờ cuộc gọi video deepfake"
      ],
      "outputs": [
        "Quyết định an toàn cuối cùng do chính con người thực hiện (Human-in-the-Loop)"
      ],
      "guards": [
        "MFI-01 đóng vai trò hỗ trợ rà soát thông tin, không thay thế quyết định hay kết luận pháp lý"
      ],
      "links": [
        "actor_user",
        "sys_mfi",
        "out"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "ext_verify",
        "title": "Kênh Xác minh Chính thức",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "MỚI HỢP ĐỒNG"
    },
    "ext_bench": {
      "title": "3 Bộ Dữ liệu Benchmark",
      "sub": "Mendeley V2 · PhreshPhish · FakeAVCeleb",
      "status": "kltn",
      "role": "Nguồn dữ liệu học thuật tiêu chuẩn được sử dụng độc lập ở luồng ngoại tuyến (Offline) để huấn luyện và đánh giá 03 mô hình KLTN.",
      "inputs": [
        "Mendeley V2 (KLTN 1), PhreshPhish & PhiUSIIL (KLTN 2), FakeAVCeleb (KLTN 3)"
      ],
      "steps": [
        "Làm sạch và phân tách chống rò rỉ dữ liệu theo thực thể/tên miền/chủ thể",
        "Huấn luyện, hiệu chỉnh xác suất và đóng gói thành các tệp trọng số tĩnh nạp vào hệ thống"
      ],
      "outputs": [
        "Frozen Model Artifacts cho ENG-01, ENG-02 và ENG-03"
      ],
      "guards": [
        "Tách biệt 100% khỏi dữ liệu người dùng nhập trong các phiên sử dụng web"
      ],
      "links": [
        "sys_mfi",
        "mlops_data"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "ext_bench",
        "title": "3 Bộ Dữ liệu Benchmark",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "MỚI HỢP ĐỒNG"
    },
    "ext_oos": {
      "title": "Ngoài Phạm vi (Out-of-Scope)",
      "sub": "Chặn quét MXH · Chặn fetch URL sống",
      "status": "safe",
      "role": "Ranh giới bảo mật và pháp lý nghiêm ngặt của hệ thống: những hành vi tuyệt đối không thực hiện để tránh rủi ro mã độc và xâm phạm quyền riêng tư.",
      "inputs": [
        "Các yêu cầu vượt ngoài phạm vi sandbox học thuật"
      ],
      "steps": [
        "Chặn mọi kết nối mạng tự động truy cập URL sống ra Internet hoặc tải tài nguyên ngoài trong HTML",
        "Không thu thập dữ liệu tự động từ mạng xã hội (Zalo, Telegram, Facebook) và không thực thi JavaScript"
      ],
      "outputs": [
        "Đảm bảo có kiểm thử an toàn khi rà soát mã nguồn phishing độc hại (AT08–AT10)"
      ],
      "guards": [
        "Không lưu trữ thông tin cá nhân nhạy cảm; không huấn luyện lại mô hình từ phiên demo"
      ],
      "links": [
        "sys_mfi",
        "adp_web"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "ext_oos",
        "title": "Ngoài Phạm vi (Out-of-Scope)",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "MỚI HỢP ĐỒNG"
    },
    "client": {
      "title": "Prototype UI · Trợ lý kiểm chứng",
      "sub": "Hội thoại · bằng chứng · phiên cục bộ",
      "status": "kltn",
      "role": "Prototype giao diện dựa trên bản mfi_02_ui_ux_prototype.html do người dùng chỉ định. Trình diễn hành trình và các trạng thái, không gọi backend/API hoặc mô hình thật.",
      "inputs": [
        "Nội dung/tệp người dùng chủ động thêm và dữ liệu mẫu; không tự đọc clipboard hoặc mở URL nghi vấn."
      ],
      "steps": [
        "Giữ giao diện hội thoại, composer, sidebar và inspector của bản gốc.",
        "Rà soát bằng chứng/bản trích, tạo lượt phân tích và cập nhật các tác vụ giả lập.",
        "Trình diễn câu hỏi kiểm chứng, hoàn tất phiên và lưu cục bộ theo lựa chọn; không ghi đè kết quả mô hình mẫu.",
        "Các vai trò Research/Knowledge/Operations và cloud là luồng UI mục tiêu, không phải backend đã triển khai."
      ],
      "outputs": [
        "Giao diện kiểm chứng và hồ sơ mô phỏng theo lựa chọn trên thiết bị."
      ],
      "guards": [
        "Prototype này không phải client kết nối API. Endpoint, Scope, TTL và 18 CASE trong Architecture là đặc tả/fixture tích hợp riêng.",
        "Các giới hạn chọn tệp ở UI có thể rộng hơn contract phiên bản; không suy thành cam kết hỗ trợ phương thức hoặc phạm vi khóa luận."
      ],
      "links": [
        "api",
        "verdict_ui",
        "xai"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "client",
        "title": "Prototype UI · Trợ lý kiểm chứng",
        "state": "IMPLEMENTED_CLIENT",
        "label": "CLIENT CÓ MÃ",
        "proposed_owner": "Phụ trách ENG03",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_06_Prototype_v0.9.html",
            "scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
          }
        ],
        "as_of": "2026-12-08",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "CLIENT CÓ MÃ"
    },
    "api": {
      "title": "FastAPI Gateway & Router",
      "sub": "/scam · /phishing · /deepfake · /analyze",
      "status": "kltn",
      "role": "Cổng tiếp nhận API thống nhất, kiểm soát phân quyền theo Scope và điều phối thực thi bất đồng bộ giữa các phân hệ.",
      "inputs": [
        "HTTP POST tới /api/v1/scam/analyze, /api/v1/phishing/analyze, /api/v1/deepfake/analyze hoặc /api/v1/analyze"
      ],
      "steps": [
        "Xác thực lược đồ (Pydantic validation) và kiểm tra quyền truy cập của scope hiện tại",
        "Từ chối HTTP 422 khi có trường ngoài Scope; không lặng lẽ loại bỏ trường",
        "Định tuyến dữ liệu tới tầng Adapter tiền xử lý và kích hoạt đồng bộ/bất đồng bộ các Engine",
        "Đóng gói theo OpenAPI nhúng trong Architecture, mục Contract/API; không thêm endpoint cho năng lực mục tiêu."
      ],
      "outputs": [
        "AnalysisChannel cho endpoint KLTN; AnalysisSnapshot cho POST/GET hợp nhất"
      ],
      "guards": [
        "Hiện vật/snapshot trong RAM có TTL tối đa 10 phút từ tiếp nhận; polling không gia hạn, hết hạn dừng xử lý và thu hồi",
        "Cô lập lỗi từng phân hệ: một engine gặp sự cố không làm sập phiên rà soát"
      ],
      "links": [
        "client",
        "adp_ocr",
        "adp_text",
        "adp_web",
        "adp_av",
        "pat_scope"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "api",
        "title": "FastAPI Gateway & Router",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phụ trách ENG02",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "MỚI HỢP ĐỒNG"
    },
    "adp_ocr": {
      "title": "ADP-03 · Cầu nối PaddleOCR",
      "sub": "NCKH Only · Screenshot / Poster → Text & URL",
      "status": "nckh",
      "role": "Trích chữ/URL để người dùng xác nhận trước khi gửi vào miền phân tích phù hợp; không kiểm định tính xác thực của ảnh.",
      "inputs": [
        "Tệp ảnh chụp màn hình trang web hoặc poster quảng cáo đầu tư (PNG/JPG)"
      ],
      "steps": [
        "Trích văn bản/URL; độ tin cậy OCR chỉ nói về nhận dạng, không phải độ an toàn nội dung.",
        "Hiển thị bản trích và cho phép sửa, bỏ qua hoặc xác nhận; giữ provenance khi người dùng sửa.",
        "Chỉ sau xác nhận mới gửi text/URL phù hợp vào ENG-01/ENG-02. Không đọc được thì dừng, không suy diễn."
      ],
      "outputs": [
        "text/url theo contract lõi; source_provenance ở envelope NCKH và Source, không làm đặc trưng mô hình."
      ],
      "guards": [
        "Không đồng nhất OCR với hiểu hình ảnh hoặc phân tích tài liệu toàn diện.",
        "Ảnh là nguồn gốc của bản trích, không phải một xác nhận độc lập bổ sung.",
        "Chưa có adapter backend thật trong hồ sơ; trạng thái vẫn CHỈ FIXTURE."
      ],
      "links": [
        "api",
        "adp_text",
        "adp_web"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "adp_ocr",
        "title": "ADP-03 · Cầu nối PaddleOCR",
        "state": "FIXTURE_ONLY",
        "label": "CHỈ FIXTURE",
        "proposed_owner": "Phụ trách ENG01; phối hợp Phụ trách ENG02",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_03_Core_Features_v0.9.docx",
            "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "CHỈ FIXTURE"
    },
    "adp_text": {
      "title": "ADP-01 · Chuẩn hóa Văn bản",
      "sub": "Tách cụm cam kết · Hành vi NCKH",
      "status": "kltn",
      "role": "Tiền xử lý văn bản chào mời và trích xuất các mẫu ngôn ngữ cam kết lợi nhuận, bảo toàn vốn cho phân hệ ENG-01.",
      "inputs": [
        "Văn bản gốc người dùng nhập hoặc chuỗi văn bản từ PaddleOCR; cờ hành vi tùy chọn (khi ở Scope NCKH)"
      ],
      "steps": [
        "Chuẩn hóa Unicode tiếng Việt/Anh nhưng bảo toàn chỉ số ký tự gốc để tô sáng XAI Tầng 1",
        "Nhận diện các cụm cam kết phi thực tế (lãi suất cố định cao, bảo toàn vốn 100%, chuyển tiền cá nhân)",
        "Hợp nhất ngữ cảnh văn bản với các chỉ báo hành vi tùy chọn (ADP-04) nếu đang ở chế độ NCKH"
      ],
      "outputs": [
        "Văn bản chuẩn hóa, vị trí tô sáng (start_char, end_char) và đặc trưng đầu vào ENG-01"
      ],
      "guards": [
        "Không tự ý suy diễn cam kết tài chính khi văn bản chỉ chứa từ khóa đầu tư trung tính"
      ],
      "links": [
        "api",
        "adp_ocr",
        "eng_hieu"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "adp_text",
        "title": "ADP-01 · Chuẩn hóa Văn bản",
        "state": "FIXTURE_ONLY",
        "label": "CHỈ FIXTURE",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_03_Core_Features_v0.9.docx",
            "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "CHỈ FIXTURE"
    },
    "adp_web": {
      "title": "ADP-02 · Zero-Trust Sandbox DOM",
      "sub": "URL và HTML tĩnh; không tải tài nguyên",
      "status": "safe",
      "role": "Phân tích URL/DOM tĩnh ngoại tuyến; giữ Source chuẩn hóa LF để định vị.",
      "inputs": [
        "Chuỗi URL (từ người dùng nhập hoặc PaddleOCR) và bản sao mã nguồn HTML tĩnh (tùy chọn)"
      ],
      "steps": [
        "Kiểm tra URL, kích thước, Scope và định dạng; quá dung lượng HTTP trả 413.",
        "B0/B1 không dùng DOM để suy luận. B3 dùng parser HTML ngoại tuyến.",
        "Thiếu/lỗi HTML sau tiếp nhận: B3 → B1/DEGRADED khi URL hợp lệ.",
        "Trình xem tạo nút chữ bằng textContent từ Source, không dựng DOM hiện vật; không sanitizer rồi giữ locator cũ."
      ],
      "outputs": [
        "AnalysisChannel của ENG-02; Source HTML/URL và Evidence định vị trên cùng Source."
      ],
      "guards": [
        "Chặn egress của parser; không mở URL hiện vật.",
        "Kiểm thử script/img/iframe hiện vật không phát sinh request hoặc thực thi."
      ],
      "links": [
        "api",
        "adp_ocr",
        "eng_thao",
        "eng_hieu",
        "pat_sandbox"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "adp_web",
        "title": "ADP-02 · Zero-Trust Sandbox DOM",
        "state": "FIXTURE_ONLY",
        "label": "CHỈ FIXTURE",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_03_Core_Features_v0.9.docx",
            "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "CHỈ FIXTURE"
    },
    "adp_av": {
      "title": "ADP-05 · Tách rãnh Hình–Tiếng",
      "sub": "ROI khuôn mặt · Phổ 16kHz · Đo nén",
      "status": "kltn",
      "role": "Tiền xử lý tệp video ngắn (hoặc ảnh tĩnh/audio rời ở chế độ NCKH) và kiểm tra suy giảm chất lượng nén trước khi suy luận.",
      "inputs": [
        "Tệp video ngắn có khuôn mặt đang nói (KLTN 3), hoặc ảnh tĩnh / ghi âm rời (NCKH)"
      ],
      "steps": [
        "Kiểm tra tính toàn vẹn container/header tệp; phát hiện vùng khuôn mặt và khẩu hình (ROI) theo khung hình",
        "Tách rãnh âm thanh chuẩn hóa 16kHz; kiểm tra sự tồn tại của luồng audio (has_audio_stream)",
        "Đo độ phân giải và bitrate để gắn cờ cảnh báo nếu video bị nén giảm chất lượng mạnh (compression_degraded)"
      ],
      "outputs": [
        "Chuỗi khung hình ROI khuôn mặt, phổ âm thanh 16kHz và báo cáo quality_diagnostics"
      ],
      "guards": [
        "Tệp hỏng hoặc không tìm thấy khuôn mặt: dừng an toàn và trả trạng thái 'Không thể phân tích tệp phương tiện'"
      ],
      "links": [
        "api",
        "eng_hung",
        "pat_bulkhead"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "adp_av",
        "title": "ADP-05 · Tách rãnh Hình–Tiếng",
        "state": "FIXTURE_ONLY",
        "label": "CHỈ FIXTURE",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_03_Core_Features_v0.9.docx",
            "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "CHỈ FIXTURE"
    },
    "eng_hieu": {
      "title": "ENG-01 · Investment Scam",
      "sub": "KLTN 1 · ENG01 · Brier & Abstention",
      "badge": "CHƯA CÓ MINH CHỨNG",
      "status": "kltn",
      "role": "Rà soát dấu hiệu chào mời đầu tư trong miền lõi được duyệt. Đầu tư rủi ro cao chưa đồng nghĩa có căn cứ kết luận lừa đảo.",
      "inputs": [
        "Văn bản chuẩn hóa, đặc trưng URL đi kèm, kết quả đối chiếu danh sách cảnh báo SEC / IAPD"
      ],
      "steps": [
        "Phương án kế thừa: đặc trưng văn bản, cụm cam kết và mô hình đã hiệu chỉnh; cấu hình phải đối chiếu đề cương.",
        "Trả kết quả đúng score_type, bằng chứng định vị và trạng thái thiếu căn cứ theo quy tắc đã duyệt.",
        "NOT_FOUND trong danh sách không xác minh an toàn, cấp phép hoặc người gửi là đại diện hợp lệ.",
        "Ngữ nghĩa/ngữ cảnh, trích tuyên bố và quan hệ nguồn là hướng nâng chiều sâu; phải có baseline/đối chứng, chưa mặc định đã thực hiện."
      ],
      "outputs": [
        "ENG-01 · AnalysisChannel: status, score_type, score, priority, evidence[], attributions[]"
      ],
      "guards": [
        "Đề cương, phương pháp hiệu chỉnh, dữ liệu và chia tập cần duyệt tại G0/G1.",
        "ABSTAINED: score_type/score/priority/threshold=null; evidence/attributions=[]."
      ],
      "links": [
        "adp_text",
        "adp_web",
        "deg_hieu",
        "orch",
        "mlops_eval"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "eng_hieu",
        "title": "ENG-01 · Investment Scam",
        "state": "UNVERIFIED",
        "label": "CHƯA CÓ MINH CHỨNG",
        "proposed_owner": "Phụ trách ENG01",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      }
    },
    "eng_thao": {
      "title": "ENG-02 · Phishing Web Tĩnh",
      "sub": "KLTN 2 · ENG02 · B0/B1/B3 · SHAP",
      "badge": "CHƯA CÓ MINH CHỨNG",
      "status": "kltn",
      "role": "Phân hệ phát hiện website phishing thông qua đối chứng B0 (quy tắc), B1 (Chỉ URL) và B3 (URL + HTML tĩnh).",
      "inputs": [
        "Đặc trưng từ vựng URL, thống kê cấu trúc HTML tĩnh từ Sandbox DOM (ADP-02) và chế độ B0/B1/B3"
      ],
      "steps": [
        "B0/B1 chỉ phân tích URL; B3 dùng URL và HTML tĩnh được cung cấp, hạ cấp B1 khi HTML thiếu/lỗi theo contract.",
        "Trả suspicion_score và ngưỡng của phiên bản; bằng chứng/attribution có định vị khi lõi cung cấp.",
        "Không mở URL sống, follow redirect hoặc thực thi form/script. Tham chiếu tĩnh không chứng minh hành vi website động.",
        "Phân tích ngữ cảnh/thương hiệu và quan hệ endpoint là hướng nghiên cứu; phải chứng minh đóng góp và generalization trên domain chưa thấy."
      ],
      "outputs": [
        "ENG-02 · AnalysisChannel: mode (B0/B1/B3), status, score, threshold, evidence[], attributions[]"
      ],
      "guards": [
        "Tuyệt đối tách biệt 'Điểm nghi vấn' với 'Xác suất đã hiệu chỉnh'",
        "Hạ cấp B3 → B1 không bao giờ được tự động gán nhãn 'website an toàn'"
      ],
      "links": [
        "adp_web",
        "deg_thao",
        "orch",
        "mlops_eval"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "eng_thao",
        "title": "ENG-02 · Phishing Web Tĩnh",
        "state": "UNVERIFIED",
        "label": "CHƯA CÓ MINH CHỨNG",
        "proposed_owner": "Phụ trách ENG02",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      }
    },
    "eng_hung": {
      "title": "ENG-03 · Deepfake Hình–Tiếng",
      "sub": "KLTN 3 · ENG03 · 4 nhóm · Grad-CAM",
      "badge": "CHƯA CÓ MINH CHỨNG",
      "status": "kltn",
      "role": "Rà soát video ngắn trong phạm vi lõi được bàn giao. Timeline/vùng chú ý không tự chứng minh mô hình hiểu thời gian hoặc đồng bộ hình–tiếng.",
      "inputs": [
        "Chuỗi khung hình ROI khuôn mặt, phổ âm thanh 16kHz và báo cáo chất lượng nén từ ADP-05"
      ],
      "steps": [
        "Chỉ chạy nhánh AUDIO_VISUAL/VISUAL_ONLY/AUDIO_ONLY khi lõi bàn giao hỗ trợ và luồng tương ứng hợp lệ.",
        "Chỉ xuất nhãn tổ hợp bốn nhóm khi đã đánh giá đủ hình và tiếng; thiếu modality không phải kết quả âm tính.",
        "Trả mốc bằng chứng và giải thích khi có; giữ cảnh báo chất lượng và giới hạn của Grad-CAM.",
        "Temporal consistency, lip-sync và fusion theo chất lượng là hướng cần thực nghiệm so với baseline; chưa xác nhận từ sơ đồ hoặc fixture."
      ],
      "outputs": [
        "ENG-03 · AnalysisChannel: mode, audio, forgery_category, score, evidence[], warnings[]"
      ],
      "guards": [
        "Bắt buộc kèm lưu ý: 'Grad-CAM chỉ thể hiện vùng mô hình tập trung chú ý, không phải bằng chứng khẳng định chỉnh sửa'",
        "Video bị nén mờ bắt buộc hiển thị cảnh báo suy giảm độ tin cậy"
      ],
      "links": [
        "adp_av",
        "deg_hung",
        "orch",
        "mlops_eval",
        "pat_bulkhead"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "eng_hung",
        "title": "ENG-03 · Deepfake Hình–Tiếng",
        "state": "UNVERIFIED",
        "label": "CHƯA CÓ MINH CHỨNG",
        "proposed_owner": "Phụ trách ENG03",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      }
    },
    "deg_hieu": {
      "title": "Kiểm soát Bất định (Abstention)",
      "sub": "Thiếu cam kết → Chưa đủ căn cứ",
      "status": "safe",
      "role": "Cơ chế từ chối suy diễn của ENG-01 khi văn bản đầu vào chỉ chứa từ khóa đầu tư chung chung mà thiếu cam kết tài chính cụ thể.",
      "inputs": [
        "Đầu ra thô và độ tin cậy bối cảnh từ ENG-01"
      ],
      "steps": [
        "Kiểm tra sự hiện diện của cụm cam kết lợi nhuận/bảo toàn vốn hoặc tín hiệu đối chiếu SEC/IAPD",
        "Nếu thiếu căn cứ hoặc tín hiệu mâu thuẫn → đặt status = ABSTAINED và score_type = null, score = null"
      ],
      "outputs": [
        "Trạng thái 'Chưa đủ căn cứ kết luận' kèm hướng dẫn người dùng cung cấp thêm thông tin hoặc tự xác minh"
      ],
      "guards": [
        "Không ép mô hình xuất xác suất cao hoặc kết luận an toàn khi thiếu ngữ cảnh"
      ],
      "links": [
        "eng_hieu",
        "xai"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "deg_hieu",
        "title": "Kiểm soát Bất định (Abstention)",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "MỚI HỢP ĐỒNG"
    },
    "deg_thao": {
      "title": "Hạ cấp An toàn (B3 → B1)",
      "sub": "HTML lỗi/trống → DEGRADED",
      "status": "safe",
      "role": "Cơ chế hạ cấp tự động của ENG-02 khi thiếu bản sao HTML hoặc tệp HTML bị lỗi mã hóa / vượt dung lượng.",
      "inputs": [
        "Cờ degraded từ Sandbox DOM (ADP-02) và kết quả nhánh B1 (Chỉ URL)"
      ],
      "steps": [
        "Chuyển active_mode từ B3 về B1 (Chỉ URL) và gắn cờ degraded = true",
        "Hiển thị biểu ngữ cảnh báo rõ ràng: 'Chưa phân tích nội dung HTML'"
      ],
      "outputs": [
        "PhishingResult ở chế độ B1 kèm thông báo giới hạn phạm vi đánh giá"
      ],
      "guards": [
        "Tuyệt đối tuân thủ nguyên tắc missing ≠ false (thiếu HTML không đồng nghĩa website an toàn)"
      ],
      "links": [
        "eng_thao",
        "xai"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "deg_thao",
        "title": "Hạ cấp An toàn (B3 → B1)",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "MỚI HỢP ĐỒNG"
    },
    "deg_hung": {
      "title": "Đơn mô thức & Cảnh báo Nén",
      "sub": "Mất tiếng → VISUAL_ONLY · Nén mờ",
      "status": "safe",
      "role": "Cơ chế thích ứng của ENG-03 khi video cuộc gọi thực tế bị mất luồng âm thanh hoặc suy giảm chất lượng do nén.",
      "inputs": [
        "Báo cáo quality_diagnostics từ ADP-05 (has_audio_stream, compression_degraded)"
      ],
      "steps": [
        "Thiếu tiếng → DEGRADED/VISUAL_ONLY, audio=NOT_EVALUATED.",
        "Hỏng hình nhưng còn tiếng dùng được → DEGRADED/AUDIO_ONLY, audio=EVALUATED.",
        "Cả hai chế độ đơn mô thức có forgery_category=null; không có luồng dùng được → ERROR/UNAVAILABLE, không điểm."
      ],
      "outputs": [
        "DeepfakeResult ở trạng thái DEGRADED kèm danh sách cảnh báo thận trọng"
      ],
      "guards": [
        "Không sinh điểm giả khi tệp video hỏng header hoặc không phát hiện được khuôn mặt"
      ],
      "links": [
        "eng_hung",
        "xai"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "deg_hung",
        "title": "Đơn mô thức & Cảnh báo Nén",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "MỚI HỢP ĐỒNG"
    },
    "orch": {
      "title": "ORC-01 · Điều phối & ưu tiên",
      "sub": "Kết quả theo kênh · không cộng điểm",
      "status": "nckh",
      "role": "Điều phối và tổng hợp ưu tiên theo contract hiện có. Khử trùng nguồn không đồng nghĩa hiểu quan hệ bằng chứng.",
      "inputs": [
        "ScamResult (ENG-01), PhishingResult (ENG-02), DeepfakeResult (ENG-03)"
      ],
      "steps": [
        "Định tuyến URL đến ENG-01/02 khi Scope cho phép, chung source_id.",
        "Chỉ COMPLETED/DEGRADED sinh score/priority; kênh đang chạy không có bằng chứng.",
        "Lấy mức cao nhất HIGH > MEDIUM > LOW, không cộng điểm. Không có kết quả: PENDING nếu còn chạy; INSUFFICIENT_EVIDENCE nếu đã xong."
      ],
      "outputs": [
        "AnalysisSnapshot: analysis_id, scope, revision, done, expires_at, channels[3], sources, triage, verification_actions."
      ],
      "guards": [
        "Tuyệt đối không cộng trung bình hay lấy max trên xác suất (ENG-01) và điểm nghi vấn (ENG-02/03)",
        "Dedup theo source_id giữa OCR và chat; hợp provenance, không cộng trùng URL.",
        "Các phần Adaptive/LLM/Feedback là P2, không sửa score hoặc triage gốc.",
        "Không gộp thực thể hoặc khẳng định quan hệ chỉ vì nguồn ở cùng lượt.",
        "Liên kết ngữ nghĩa/xử lý mâu thuẫn là mục tiêu chưa cam kết, tách khỏi quy tắc triage hiện tại."
      ],
      "links": [
        "eng_hieu",
        "eng_thao",
        "eng_hung",
        "xai",
        "pat_scatter",
        "pat_triage"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "orch",
        "title": "ORC-01 · Điều phối & ưu tiên",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phụ trách ENG02",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "MỚI HỢP ĐỒNG"
    },
    "xai": {
      "title": "ORC-02 · Chuẩn hóa XAI 2 Tầng",
      "sub": "Tầng 1 Bằng chứng thô ↔ Tầng 2 Mô hình",
      "status": "safe",
      "role": "Hiển thị dấu hiệu và đóng góp mô hình khi được cung cấp; liên kết theo neo dữ liệu hợp lệ. Liên kết XAI–nguồn chưa phải suy luận quan hệ giữa các nguồn.",
      "inputs": [
        "Source, Evidence có source_id/loc; Attribution có evidence_ids theo contract."
      ],
      "steps": [
        "Tầng 1: dấu hiệu quan sát được, gắn vị trí trong nguồn.",
        "Tầng 2: đóng góp hoặc vùng chú ý do lõi cung cấp, luôn nêu giới hạn.",
        "P0 có liên kết tối thiểu; P1 hai chiều khi có neo. Không tạo liên kết khi nguồn/locator không hợp lệ."
      ],
      "outputs": [
        "Cấu trúc XAI 2 tầng đồng bộ cho cả góc nhìn Người dùng phổ thông và Hội đồng khoa học"
      ],
      "guards": [
        "H1 diễn tập dùng cùng snapshot; giao thức chính thức tại Core Features, Phụ lục A.3.",
        "Không coi XAI, danh sách cảnh báo hoặc bản trích là kết luận pháp lý."
      ],
      "links": [
        "orch",
        "deg_hieu",
        "deg_thao",
        "deg_hung",
        "out",
        "client"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "xai",
        "title": "ORC-02 · Chuẩn hóa XAI 2 Tầng",
        "state": "IMPLEMENTED_CLIENT",
        "label": "CLIENT CÓ MÃ",
        "proposed_owner": "Phụ trách ENG03",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_06_Prototype_v0.9.html",
            "scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "CLIENT CÓ MÃ"
    },
    "out": {
      "title": "ORC-03 · Đầu ra & vòng đời",
      "sub": "Thuật ngữ đúng · snapshot có TTL",
      "status": "safe",
      "role": "Lớp kiểm soát cuối trước khi trả JSON response: khóa chuẩn thuật ngữ, sinh checklist xác minh và bảo đảm quyền riêng tư.",
      "inputs": [
        "Kết quả điều phối từ ORC-01 và hồ sơ bằng chứng XAI 2 tầng từ ORC-02"
      ],
      "steps": [
        "Kiểm tra kỷ luật thuật ngữ: bảo đảm chỉ ENG-01 dùng 'Xác suất đã hiệu chỉnh', ENG-02/03 dùng 'Điểm nghi vấn'",
        "Cung cấp verification_actions theo schema và dữ kiện; không tạo nguồn hoặc lời khẳng định mới.",
        "Giữ dữ liệu lượt tối đa 10 phút để trả snapshot, sau đó thu hồi. Không ghi hiện vật vào log."
      ],
      "outputs": [
        "AnalysisSnapshot với channels, triage và verification_actions"
      ],
      "guards": [
        "HIGH là ưu tiên rà soát, không xác nhận lừa đảo; LOW không bảo đảm an toàn.",
        "Giữ RAM tối đa 10 phút, không kéo dài bằng polling và không ghi hiện vật vào log.",
        "Model confidence, chất lượng bằng chứng và mức nghiêm trọng là ba khái niệm riêng; không tạo điểm chung chưa đánh giá."
      ],
      "links": [
        "xai",
        "verdict_ui",
        "ext_verify"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "out",
        "title": "ORC-03 · Đầu ra & vòng đời",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "MỚI HỢP ĐỒNG"
    },
    "verdict_ui": {
      "title": "Progressive UI & JSON Response",
      "sub": "Cập nhật từng thẻ độc lập · Liên kết 2 chiều",
      "status": "kltn",
      "role": "Hiển thị các kết quả/tác vụ mô phỏng trong hội thoại và bảng bằng chứng của prototype gốc; kết quả tích hợp backend còn cần nghiệm thu riêng.",
      "inputs": [
        "POST trả 202 và snapshot ban đầu. GET theo mã lượt trả kết quả mới theo revision."
      ],
      "steps": [
        "Giữ ngữ cảnh phiên và kết quả từng tác vụ; trình bày phần thiếu/lỗi theo tình huống mẫu.",
        "Người dùng xem căn cứ trong inspector, hỏi thêm khi hữu ích và chọn bước xác minh.",
        "Phân biệt dấu hiệu, dữ kiện người dùng cung cấp và kết quả mô hình; chỉ hiển thị chi tiết căn cứ khi người dùng cần."
      ],
      "outputs": [
        "Giao diện rà soát và checklist xác minh; chưa xác nhận hiệu quả mô hình hoặc nghiên cứu."
      ],
      "guards": [
        "Mọi cảnh báo đều gắn kèm hành động kiểm chứng cụ thể ở kênh chính thức"
      ],
      "links": [
        "out",
        "client",
        "pat_prog"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "verdict_ui",
        "title": "Progressive UI & JSON Response",
        "state": "IMPLEMENTED_CLIENT",
        "label": "CLIENT CÓ MÃ",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_06_Prototype_v0.9.html",
            "scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "CLIENT CÓ MÃ"
    },
    "pat_scope": {
      "title": "Pattern 01 · Scope-Driven Strategy",
      "sub": "Pydantic Middleware · Khóa ranh giới KLTN",
      "badge": "MỚI HỢP ĐỒNG",
      "status": "safe",
      "role": "Mẫu thiết kế kiểm soát phạm vi ngay tại tầng tiếp nhận API để bảo đảm tính độc lập tuyệt đối của 03 Khóa luận tốt nghiệp.",
      "inputs": [
        "AnalysisRequest kèm tham số scope ∈ {nckh, eng01, eng02, eng03}"
      ],
      "steps": [
        "Kiểm tra scope tại Pydantic Validator trước khi khởi tạo bất kỳ pipeline xử lý nào",
        "Nếu scope thuộc {eng01, eng02, eng03}: từ chối các trường mở rộng NCKH (ocr_image, behavior_flags)",
        "Định tuyến thẳng tới đúng 1 Engine mục tiêu với tham số τ và calibrator đã khóa cứng của KLTN đó"
      ],
      "outputs": [
        "ScopedExecutionContext cô lập hoàn toàn giữa bảo vệ KLTN và demo hợp nhất NCKH"
      ],
      "guards": [
        "Không bao giờ kích hoạt chéo các phân hệ khác khi người dùng đang ở chế độ bảo vệ KLTN đơn lẻ"
      ],
      "links": [
        "api",
        "pat_scatter"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "pat_scope",
        "title": "Pattern 01 · Scope-Driven Strategy",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      }
    },
    "pat_bulkhead": {
      "title": "Pattern 02 · Bulkhead & giới hạn hàng đợi (circuit breaker là phương án nâng cao)",
      "sub": "Cô lập Worker Video/OCR · Mục tiêu p95 video 5s",
      "badge": "MỚI HỢP ĐỒNG",
      "status": "safe",
      "role": "Mẫu thiết kế vách ngăn tài nguyên tách biệt luồng xử lý đa phương tiện nặng (Video/OCR) khỏi luồng văn bản/URL nhẹ.",
      "inputs": [
        "Tác vụ nặng từ ADP-03 (PaddleOCR) và ADP-05 / ENG-03 (Video Deepfake)"
      ],
      "steps": [
        "Cấp phát ProcessPool/Worker riêng biệt cho tác vụ giải mã video, trích xuất ROI khuôn mặt và tính Grad-CAM",
        "Đo p95 video theo mục tiêu 5 giây. Thời hạn xử lý worker được cấu hình riêng.",
        "Nếu tệp video hỏng codec gây treo worker: ngắt riêng worker đó và trả trạng thái lỗi an toàn cho thẻ ENG-03"
      ],
      "outputs": [
        "Cô lập lỗi tài nguyên; đo p95 kênh nhẹ ≤1,5 giây và video ≤5 giây trên cấu hình chốt. Đây là mục tiêu, không phải số đã đạt."
      ],
      "guards": [
        "Giới hạn hàng đợi; hết năng lực trước tiếp nhận trả 503.",
        "Kênh lỗi sau tiếp nhận dùng ERROR/UNAVAILABLE; các kênh khác tiếp tục."
      ],
      "links": [
        "adp_av",
        "eng_hung",
        "pat_prog"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "pat_bulkhead",
        "title": "Pattern 02 · Bulkhead & giới hạn hàng đợi (circuit breaker là phương án nâng cao)",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      }
    },
    "pat_sandbox": {
      "title": "Pattern 03 · Parser tĩnh không egress",
      "sub": "Parser ngoại tuyến và trình xem textContent",
      "badge": "MỚI HỢP ĐỒNG",
      "status": "safe",
      "role": "Thiết kế phân tích tĩnh; kiểm chứng an toàn bằng AT08 và kiểm thử backend riêng.",
      "inputs": [
        "Chuỗi URL và bản sao mã nguồn HTML tĩnh do người dùng cung cấp"
      ],
      "steps": [
        "Parse HTML ngoại tuyến trong môi trường không có egress.",
        "Giữ nguyên Source chuẩn hóa LF và định vị số dòng từ 1.",
        "Hiển thị bằng nút chữ; sanitizer nếu có chỉ dùng trên bản dẫn xuất có ánh xạ vị trí."
      ],
      "outputs": [
        "Source và bằng chứng định vị được, không tải tài nguyên của hiện vật."
      ],
      "guards": [
        "Tuân thủ tuyệt đối ranh giới Out-of-Scope (không kết nối mạng ngoài)"
      ],
      "links": [
        "adp_web",
        "eng_thao"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "pat_sandbox",
        "title": "Pattern 03 · Parser tĩnh không egress",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      }
    },
    "pat_scatter": {
      "title": "Pattern 04 · Scatter-Gather Router",
      "sub": "asyncio.gather · Nhân bản URL song song",
      "badge": "MỚI HỢP ĐỒNG",
      "status": "nckh",
      "role": "Mẫu điều phối phát tán đồng thời tác vụ tới các phân hệ phù hợp và thu thập kết quả không đồng đều về mặt thời gian.",
      "inputs": [
        "Gói dữ liệu đã qua tầng Adapter (Text, URL, DOM stats, ROI/Audio)"
      ],
      "steps": [
        "Kiểm tra sự hiện diện của từng loại dữ liệu để xác định tập channels",
        "Nếu có URL: nhân bản tham chiếu gửi song song tới ENG-01 (đánh giá ngữ cảnh đầu tư) và ENG-02 (đánh giá hạ tầng phishing)",
        "Phát tán tác vụ qua asyncio.gather() và đánh dấu trạng thái MISSING cho các kênh không có dữ liệu"
      ],
      "outputs": [
        "Tập kết quả thô không đồng nhất từ các Engine đã kích hoạt"
      ],
      "guards": [
        "Không phạt điểm khi người dùng chỉ cung cấp 1 hoặc 2 kênh dữ liệu (Missing Modality)"
      ],
      "links": [
        "pat_scope",
        "orch",
        "pat_triage"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "pat_scatter",
        "title": "Pattern 04 · Scatter-Gather Router",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      }
    },
    "pat_triage": {
      "title": "Pattern 05 · Non-Intrusive Triage Matrix",
      "sub": "Envelope Pattern · Không cộng gộp điểm",
      "badge": "MỚI HỢP ĐỒNG",
      "status": "nckh",
      "role": "Mẫu tổng hợp quyết định bảo toàn nguyên vẹn thang đo toán học khác nhau của 03 Khóa luận tốt nghiệp.",
      "inputs": [
        "ScamResult (Xác suất P), PhishingResult (Điểm S + τ), DeepfakeResult (4 nhóm + Mức nghi vấn)"
      ],
      "steps": [
        "Giữ nguyên từng AnalysisChannel trong channels[3].",
        "Triage lấy mức cao nhất HIGH > MEDIUM > LOW từ kênh có kết quả.",
        "triage.evidence_ids dẫn một lần cho mỗi source_id; tham chiếu phải tồn tại."
      ],
      "outputs": [
        "triage.priority, triage.summary và triage.evidence_ids."
      ],
      "guards": [
        "Cấm cộng trung bình (P + S1 + S2)/3 vì sai bản chất thống kê giữa xác suất hiệu chỉnh và điểm nghi vấn"
      ],
      "links": [
        "pat_scatter",
        "orch",
        "xai"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "pat_triage",
        "title": "Pattern 05 · Non-Intrusive Triage Matrix",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      }
    },
    "pat_prog": {
      "title": "Pattern 06 · Hybrid Sync/Async & Progressive UI",
      "sub": "Kết quả sớm và polling snapshot",
      "badge": "MỚI HỢP ĐỒNG",
      "status": "safe",
      "role": "Mẫu tối ưu trải nghiệm người dùng khi kết hợp các mô hình có độ trễ chênh lệch khác nhau, cần đo trên cùng một giao diện.",
      "inputs": [
        "Snapshot từng kênh; mỗi snapshot có analysis_id, revision, done và expires_at"
      ],
      "steps": [
        "POST /analyze trả 202 cùng snapshot đầy đủ, có thể done=true nếu đã hoàn tất.",
        "Kết quả kênh nhẹ xuất hiện ngay khi có; video QUEUED/RUNNING không sinh điểm/bằng chứng.",
        "GET mỗi giây; chỉ nhận revision mới hơn và cùng mã/Scope; dừng khi done, hết hạn, hủy hoặc đổi Scope."
      ],
      "outputs": [
        "Giao diện phản hồi tức thì, không bị treo cứng toàn trang khi xử lý video"
      ],
      "guards": [
        "Không tuyên bố độ trễ cố định từ fixture.",
        "Đổi Scope abort request client và bỏ phản hồi cũ."
      ],
      "links": [
        "pat_bulkhead",
        "out",
        "verdict_ui"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "pat_prog",
        "title": "Pattern 06 · Hybrid Sync/Async & Progressive UI",
        "state": "CONTRACT_ONLY",
        "label": "MỚI HỢP ĐỒNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_04_Architecture_v0.9.html#openapi",
            "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      }
    },
    "mlops_data": {
      "title": "3 Bộ Dữ liệu Benchmark Chuẩn",
      "sub": "Mendeley V2 · PhreshPhish · FakeAVCeleb",
      "status": "kltn",
      "role": "Nguồn dữ liệu chuẩn hóa độc lập cho 03 Khóa luận tốt nghiệp, tách biệt hoàn toàn khỏi luồng sử dụng của người dùng cuối.",
      "inputs": [
        "KLTN 1: Mendeley V2; KLTN 2: PhreshPhish & PhiUSIIL; KLTN 3: FakeAVCeleb"
      ],
      "steps": [
        "Làm sạch dữ liệu, loại bỏ bản ghi trùng lặp và chuẩn hóa nhãn gốc theo đúng đề cương từng KLTN",
        "Kiểm tra tính hợp lệ bản quyền và lưu trữ phiên bản dữ liệu cố định phục vụ tái lập",
        "Feedback chỉ nhận sau opt-in, cách ly và human review; không tự đưa vào train/test."
      ],
      "outputs": [
        "Tập dữ liệu sạch sẵn sàng cho bước phân tách chống rò rỉ"
      ],
      "guards": [
        "Không trộn lẫn dữ liệu người dùng nhập trên web sandbox vào tập huấn luyện"
      ],
      "links": [
        "mlops_split",
        "ext_bench"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "mlops_data",
        "title": "3 Bộ Dữ liệu Benchmark Chuẩn",
        "state": "UNVERIFIED",
        "label": "CHƯA CÓ MINH CHỨNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "CHƯA CÓ MINH CHỨNG"
    },
    "mlops_split": {
      "title": "Phân tách Chống Rò rỉ Dữ liệu",
      "sub": "GroupKFold · Unseen Domains · Subject-Disjoint",
      "status": "safe",
      "role": "Bảo đảm đánh giá trung thực khả năng tổng quát hóa của mô hình trên các thực thể, tên miền và chủ thể chưa từng xuất hiện khi huấn luyện.",
      "inputs": [
        "Dữ liệu đã làm sạch từ 03 bộ benchmark"
      ],
      "steps": [
        "KLTN 1: Chia GroupKFold theo thực thể/chiến dịch chào mời để tránh trùng mẫu",
        "KLTN 2: Tách tập kiểm thử tên miền chưa từng thấy (unseen domains) độc lập với tập train",
        "KLTN 3: Chia tập không trùng người nói (subject-disjoint) và tạo tập kiểm thử nén video"
      ],
      "outputs": [
        "Các phân vùng Train / Validation / Frozen Test Set cố định"
      ],
      "guards": [
        "Tuyệt đối không dùng tập Test để tinh chỉnh siêu tham số hay chọn ngưỡng cảnh báo τ"
      ],
      "links": [
        "mlops_data",
        "mlops_train",
        "mlops_eval"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "mlops_split",
        "title": "Phân tách Chống Rò rỉ Dữ liệu",
        "state": "UNVERIFIED",
        "label": "CHƯA CÓ MINH CHỨNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "CHƯA CÓ MINH CHỨNG"
    },
    "mlops_train": {
      "title": "Huấn luyện & Hiệu chỉnh (Validation)",
      "sub": "B0→B3 · Đánh giá Brier · Khóa ngưỡng τ",
      "status": "kltn",
      "role": "Thực nghiệm đối chứng lũy tiến từ baseline đơn giản đến mô hình hoàn chỉnh và hiệu chỉnh độ tin cậy trên tập Validation.",
      "inputs": [
        "Tập Train và Validation từ bước phân tách chống rò rỉ"
      ],
      "steps": [
        "Huấn luyện chuỗi đối chứng: B0 (luật cơ bản) → B1 (mô hình đơn kênh) → B3 (đa đặc trưng HTML / đa mô thức AV)",
        "Hiệu chỉnh xác suất mô hình đầu tư (ENG-01) và tối ưu Brier Score trên tập Validation",
        "Khóa ngưỡng quyết định τ (ENG-02) tại mức FPR mục tiêu trên Validation"
      ],
      "outputs": [
        "Mô hình ứng viên, bộ hiệu chỉnh (Calibrator) và tham số ngưỡng τ đã khóa"
      ],
      "guards": [
        "Bảo toàn 100% kiến trúc mô hình và tham số đã phê duyệt trong 03 đề cương KLTN"
      ],
      "links": [
        "mlops_split",
        "mlops_eval"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "mlops_train",
        "title": "Huấn luyện & Hiệu chỉnh (Validation)",
        "state": "UNVERIFIED",
        "label": "CHƯA CÓ MINH CHỨNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "CHƯA CÓ MINH CHỨNG"
    },
    "mlops_eval": {
      "title": "Đánh giá Test & Frozen Model Registry",
      "sub": "Brier · PR-AUC · Grad-CAM Sanity · Artifacts",
      "status": "safe",
      "role": "Kiểm định toàn diện trên tập Test khóa cứng và xuất bộ trọng số tĩnh nạp đồng bộ vào cả 03 Core Engines.",
      "inputs": [
        "Mô hình đã khóa ngưỡng τ và Frozen Test Set độc lập"
      ],
      "steps": [
        "Đo Brier Score (ENG-01), PR-AUC & Recall@FPR trên unseen domains (ENG-02), hiệu năng 4 nhóm & độ bền nén (ENG-03)",
        "Thực hiện Grad-CAM sanity checks và kiểm thử tiêm lỗi biên AT01–AT24",
        "Đóng gói 3 gói artifact tĩnh (scam_cal_v1.pkl, phish_b3_v1.pkl, av_sync_v1.pt) nạp vào Runtime ở chế độ chỉ đọc"
      ],
      "outputs": [
        "Báo cáo thực nghiệm có khoảng tin cậy và 03 gói trọng số tĩnh cho ENG-01, ENG-02, ENG-03"
      ],
      "guards": [
        "Phân phối artifact cho cả 3 lõi KLTN; tuyệt đối không tự cập nhật trọng số từ phiên sử dụng web",
        "Candidate/reference release cần reviewer, manifest/checksum, test khóa độc lập và rollback."
      ],
      "links": [
        "mlops_train",
        "mlops_split",
        "eng_hieu",
        "eng_thao",
        "eng_hung"
      ],
      "ref": "MFI_03_Core_Features_v0.9.docx; MFI_04_Architecture_v0.9.html#openapi; MFI_03_Core_Features_v0.9.docx (v0.9)",
      "implementation": {
        "module_id": "mlops_eval",
        "title": "Đánh giá Test & Frozen Model Registry",
        "state": "UNVERIFIED",
        "label": "CHƯA CÓ MINH CHỨNG",
        "proposed_owner": "Phân công G0 cần xác nhận",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [],
        "as_of": "2026-12-05",
        "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
      },
      "badge": "CHƯA CÓ MINH CHỨNG"
    },
    "adaptive": {
      "title": "CF11 · Adaptive Verification [P2]",
      "sub": "KN-First + LLM 0–1 lần thử [COMMITTED_V09]",
      "status": "nckh",
      "role": "Agent V2 tập trung v0.9: tối đa 3 câu hỏi đã duyệt, khử trùng theo fact và map riêng từng Engine.",
      "inputs": [
        "Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt."
      ],
      "steps": [
        "POST /api/v1/verify/start chọn tối đa 3 câu từ question_bank; FactObservation user_reported/UNVERIFIED.",
        "POST /api/v1/verify/answer kiểm tra phiên, source, revision và idempotency; đáp án lặp không cộng điểm lại.",
        "P2 Shadow giữ riêng theo từng Engine, không sửa P1 hoặc triage lõi. Contract cam kết; prototype chỉ mô phỏng."
      ],
      "outputs": [
        "Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi."
      ],
      "guards": [
        "Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành."
      ],
      "links": [
        "client",
        "orch"
      ],
      "ref": "Core Features §3 CF11; Phụ lục A/B. PID quản lý phê duyệt phạm vi.",
      "badge": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
      "implementation": {
        "module_id": "adaptive",
        "title": "CF11 · Adaptive Verification [P2]",
        "state": "COMMITTED_V09",
        "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
        "proposed_owner": "ENG01; ENG03 (đề xuất)",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_06_Prototype_v0.9.html",
            "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
      }
    },
    "advice": {
      "title": "CF12 · LLM 0–1 lần thử [P2]",
      "sub": "KN-First + LLM 0–1 lần thử [COMMITTED_V09]",
      "status": "nckh",
      "role": "KN-First v0.9: HIT dùng mẫu duyệt; MISS tối đa 1 lần thử LLM/analysis_id; lỗi dùng fallback.",
      "inputs": [
        "Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt."
      ],
      "steps": [
        "POST /api/v1/explanations kiểm tra revision và bằng chứng hiện có.",
        "Engine include_explanation=false; ngân sách nguyên tử, idempotency, không retry; whitelist template/evidence IDs.",
        "Candidate đã khử PII ở PENDING_REVIEW; không tự publish; prototype không gọi LLM thật."
      ],
      "outputs": [
        "Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi."
      ],
      "guards": [
        "Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành."
      ],
      "links": [
        "client",
        "orch"
      ],
      "ref": "Core Features §3 CF12; Phụ lục A/B. PID quản lý phê duyệt phạm vi.",
      "badge": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
      "implementation": {
        "module_id": "advice",
        "title": "CF12 · LLM 0–1 lần thử [P2]",
        "state": "COMMITTED_V09",
        "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
        "proposed_owner": "ENG02; ENG03 (đề xuất)",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_06_Prototype_v0.9.html",
            "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
      }
    },
    "feedback": {
      "title": "CF13 · Feedback tự nguyện [P2]",
      "sub": "Opt-in metadata-only · QUARANTINED_UNREVIEWED",
      "status": "nckh",
      "role": "Mở rộng P2, tách TTL hiện vật và cách ly chờ duyệt.",
      "inputs": [
        "Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt."
      ],
      "steps": [
        "Opt-in metadata → kho cách ly riêng, chưa phải nhãn ground truth.",
        "Không đưa phản hồi thẳng vào benchmark hoặc test khóa.",
        "Người rà soát và release manifest được quản lý riêng."
      ],
      "outputs": [
        "Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi."
      ],
      "guards": [
        "Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành."
      ],
      "links": [
        "client",
        "feedback_quarantine"
      ],
      "ref": "Core Features §3 CF13; Phụ lục A/B. PID quản lý phê duyệt phạm vi.",
      "badge": "ĐỀ XUẤT P2",
      "implementation": {
        "module_id": "feedback",
        "title": "CF13 · Feedback tự nguyện [P2]",
        "state": "PROPOSED_P2",
        "label": "ĐỀ XUẤT P2",
        "proposed_owner": "ENG01; giảng viên duyệt (đề xuất)",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_06_Prototype_v0.9.html",
            "scope": "Chỉ diễn tập chính sách cục bộ, không có dịch vụ P2 thật."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Phê duyệt P2, triển khai server, kiểm thử, quyền dữ liệu và bản ghi bàn giao."
      }
    },
    "feedback_quarantine": {
      "title": "Kho cách ly phản hồi [P2]",
      "sub": "KN-First + LLM 0–1 lần thử [COMMITTED_V09]",
      "status": "nckh",
      "role": "Kho kb_candidates v0.9 cách ly ứng viên tri thức; feedback opt-in là nguồn P2 riêng.",
      "inputs": [
        "Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt."
      ],
      "steps": [
        "Tiếp nhận candidate đã khử PII từ KN-First; không lưu raw data mặc định.",
        "Ứng viên chưa review không phải ground truth; không tự vào KN hoặc train/validation/test."
      ],
      "outputs": [
        "Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi."
      ],
      "guards": [
        "Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành."
      ],
      "links": [
        "feedback",
        "release_review"
      ],
      "ref": "Core Features §3 CF13/Phụ lục B; Architecture, Feedback/Release; PID §9.",
      "badge": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
      "implementation": {
        "module_id": "feedback_quarantine",
        "title": "Kho cách ly phản hồi [P2]",
        "state": "COMMITTED_V09",
        "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
        "proposed_owner": "ENG01; người rà soát (đề xuất)",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_06_Prototype_v0.9.html",
            "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
      }
    },
    "release_review": {
      "title": "Human review candidate [P2]",
      "sub": "KN-First + LLM 0–1 lần thử [COMMITTED_V09]",
      "status": "nckh",
      "role": "Đã chốt vào phạm vi v0.9 (COMMITTED_V09): KN-First + tối đa 1 lần LLM khi MISS, lưu kb_candidates.",
      "inputs": [
        "Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt."
      ],
      "steps": [
        "Xác minh nhãn, quyền dữ liệu và nguồn danh sách chính thức.",
        "Dedup theo thực thể/miền/chủ thể, đối chiếu test khóa để loại nhiễm bẩn.",
        "Người duyệt khác người chuẩn bị; không dùng test khóa chọn candidate."
      ],
      "outputs": [
        "Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi."
      ],
      "guards": [
        "Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành."
      ],
      "links": [
        "feedback_quarantine",
        "release_control"
      ],
      "ref": "Core Features §3 CF13/Phụ lục B; Architecture, Feedback/Release; PID §9.",
      "badge": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
      "implementation": {
        "module_id": "release_review",
        "title": "Human review candidate [P2]",
        "state": "COMMITTED_V09",
        "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
        "proposed_owner": "Người rà soát độc lập (đề xuất)",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_06_Prototype_v0.9.html",
            "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
      }
    },
    "release_control": {
      "title": "Reference release / rollback [P2]",
      "sub": "KN-First + LLM 0–1 lần thử [COMMITTED_V09]",
      "status": "nckh",
      "role": "Đã chốt vào phạm vi v0.9 (COMMITTED_V09): KN-First + tối đa 1 lần LLM khi MISS, lưu kb_candidates.",
      "inputs": [
        "Snapshot hiện có; dữ liệu bổ sung theo đồng ý và phạm vi được duyệt."
      ],
      "steps": [
        "Manifest, checksum, schema, diff, reviewer và version trước phải đầy đủ.",
        "Activate nguyên tử sau human approval; sự cố rollback bản đã biết tốt.",
        "Không sửa snapshot cũ theo release mới; không tự cập nhật SEC/IAPD từ lời khai."
      ],
      "outputs": [
        "Kết quả kiểm chứng/chính sách riêng; không thay điểm ba lõi."
      ],
      "guards": [
        "Không khẳng định đã triển khai server, provider LLM hoặc pipeline phát hành."
      ],
      "links": [
        "release_review",
        "feedback"
      ],
      "ref": "Core Features §3 CF13/Phụ lục B; Architecture, Feedback/Release; PID §9.",
      "badge": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
      "implementation": {
        "module_id": "release_control",
        "title": "Reference release / rollback [P2]",
        "state": "COMMITTED_V09",
        "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
        "proposed_owner": "ENG02; giảng viên duyệt (đề xuất)",
        "verified_contributors": [],
        "contribution_evidence": [],
        "evidence": [
          {
            "artifact": "MFI_06_Prototype_v0.9.html",
            "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
          }
        ],
        "as_of": "2026-12-05",
        "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
      }
    },
    "target_scope": {
      "title": "Nhu cầu và phạm vi",
      "sub": "MỤC TIÊU · chưa cam kết triển khai",
      "status": "nckh",
      "badge": "MỤC TIÊU CHƯA CAM KẾT",
      "role": "Tầm nhìn T-shaped độc lập với giới hạn phiên bản.",
      "inputs": [
        "Use case được duyệt; bằng chứng có quyền sử dụng."
      ],
      "steps": [
        "Xác định tác vụ theo đầu vào × tình huống × hành trình.",
        "Chọn capability theo giá trị và nguồn lực, không tự tăng đề cương."
      ],
      "outputs": [
        "Đầu ra thiết kế, chưa có endpoint hoặc kết quả suy luận."
      ],
      "guards": [
        "Không đổi schema/điểm lõi hoặc tự tăng phạm vi khóa luận."
      ],
      "links": [
        "orch",
        "xai"
      ],
      "ref": "PRD §1.1/§4.1; Core Features §4.1/Phụ lục A.6; PID §3.1.",
      "implementation": {
        "state": "TARGET_NOT_COMMITTED",
        "label": "MỤC TIÊU CHƯA CAM KẾT",
        "proposed_owner": "Chưa xác nhận — theo PID",
        "verified_contributors": [],
        "evidence": [],
        "next_evidence_required": "Phê duyệt phạm vi, contract và đánh giá đóng góp trước triển khai."
      }
    },
    "target_relation": {
      "title": "Quan hệ bằng chứng",
      "sub": "MỤC TIÊU · chưa cam kết triển khai",
      "status": "nckh",
      "badge": "MỤC TIÊU CHƯA CAM KẾT",
      "role": "Mục tiêu liên kết theo nguồn, tuyên bố và căn cứ, chưa có schema/runtime tổng quát.",
      "inputs": [
        "Use case được duyệt; bằng chứng có quyền sử dụng."
      ],
      "steps": [
        "Giữ provenance và vị trí; tránh coi bản dẫn xuất là nguồn độc lập.",
        "Chỉ gán hỗ trợ/đối lập khi cùng đối tượng, tuyên bố và phạm vi; còn lại chưa xác định."
      ],
      "outputs": [
        "Đầu ra thiết kế, chưa có endpoint hoặc kết quả suy luận."
      ],
      "guards": [
        "Không đổi schema/điểm lõi hoặc tự tăng phạm vi khóa luận."
      ],
      "links": [
        "orch",
        "xai"
      ],
      "ref": "PRD §1.1/§4.1; Core Features §4.1/Phụ lục A.6; PID §3.1.",
      "implementation": {
        "state": "TARGET_NOT_COMMITTED",
        "label": "MỤC TIÊU CHƯA CAM KẾT",
        "proposed_owner": "Chưa xác nhận — theo PID",
        "verified_contributors": [],
        "evidence": [],
        "next_evidence_required": "Phê duyệt phạm vi, contract và đánh giá đóng góp trước triển khai."
      }
    },
    "target_guidance": {
      "title": "Hỗ trợ xác minh",
      "sub": "MỤC TIÊU · chưa cam kết triển khai",
      "status": "nckh",
      "badge": "MỤC TIÊU CHƯA CAM KẾT",
      "role": "Mục tiêu hướng dẫn dựa trên quan hệ đã có căn cứ; chưa phải kết luận lừa đảo.",
      "inputs": [
        "Use case được duyệt; bằng chứng có quyền sử dụng."
      ],
      "steps": [
        "Chỉ rõ điều đã biết, chưa xác minh và dữ kiện cần thêm.",
        "Giữ kết quả gốc; so sánh với hiển thị độc lập để đo giá trị tích hợp."
      ],
      "outputs": [
        "Đầu ra thiết kế, chưa có endpoint hoặc kết quả suy luận."
      ],
      "guards": [
        "Không đổi schema/điểm lõi hoặc tự tăng phạm vi khóa luận."
      ],
      "links": [
        "orch",
        "xai"
      ],
      "ref": "PRD §1.1/§4.1; Core Features §4.1/Phụ lục A.6; PID §3.1.",
      "implementation": {
        "state": "TARGET_NOT_COMMITTED",
        "label": "MỤC TIÊU CHƯA CAM KẾT",
        "proposed_owner": "Chưa xác nhận — theo PID",
        "verified_contributors": [],
        "evidence": [],
        "next_evidence_required": "Phê duyệt phạm vi, contract và đánh giá đóng góp trước triển khai."
      }
    }
  },
  "views": {
    "c4_context": {
      "title": "00 · Ngữ cảnh Hệ thống (C4 Level 1 — System Context)",
      "desc": "Toàn cảnh ranh giới hệ thống MFI-01, hai nhóm người dùng mục tiêu và các hệ thống/nguồn dữ liệu bên ngoài (tối giản 7 khối chuẩn C4).",
      "w": 1060,
      "h": 635,
      "lanes": [
        [
          12,
          12,
          1036,
          155,
          "01  ·  TÁC NHÂN SỬ DỤNG (ACTORS / PERSONAS)",
          "actor"
        ],
        [
          12,
          185,
          1036,
          175,
          "02  ·  RANH GIỚI HỆ THỐNG MỤC TIÊU (MFI-01 SYSTEM BOUNDARY)",
          "kltn"
        ],
        [
          12,
          378,
          1036,
          245,
          "03  ·  HỆ THỐNG NGOÀI, DỮ LIỆU ĐỐI CHIẾU & GIỚI HẠN PHẠM VI",
          "safe"
        ]
      ],
      "nodes": [
        [
          "actor_user",
          160,
          56,
          310,
          82
        ],
        [
          "actor_council",
          590,
          56,
          310,
          82
        ],
        [
          "sys_mfi",
          320,
          232,
          420,
          96
        ],
        [
          "ext_lists",
          45,
          425,
          290,
          80
        ],
        [
          "ext_bench",
          385,
          425,
          290,
          80
        ],
        [
          "ext_verify",
          725,
          425,
          290,
          80
        ],
        [
          "ext_oos",
          260,
          525,
          540,
          76
        ]
      ],
      "edges": [
        {
          "a": "actor_user",
          "b": "sys_mfi",
          "label": "nạp hiện vật nghi vấn",
          "pts": [
            [
              315,
              138
            ],
            [
              315,
              198
            ],
            [
              450,
              198
            ],
            [
              450,
              232
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "actor_council",
          "b": "sys_mfi",
          "label": "chọn Scope & kiểm thử",
          "pts": [
            [
              745,
              138
            ],
            [
              745,
              198
            ],
            [
              610,
              198
            ],
            [
              610,
              232
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "sys_mfi",
          "b": "ext_lists",
          "label": "đối chiếu pháp nhân",
          "pts": [
            [
              420,
              328
            ],
            [
              420,
              395
            ],
            [
              190,
              395
            ],
            [
              190,
              425
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "ext_bench",
          "b": "sys_mfi",
          "label": "huấn luyện offline",
          "pts": [
            [
              530,
              425
            ],
            [
              530,
              328
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "sys_mfi",
          "b": "ext_verify",
          "label": "khuyến nghị xác minh",
          "pts": [
            [
              640,
              328
            ],
            [
              640,
              395
            ],
            [
              870,
              395
            ],
            [
              870,
              425
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "ext_oos",
          "b": "sys_mfi",
          "label": "chặn truy cập ngoài",
          "pts": [
            [
              260,
              563
            ],
            [
              32,
              563
            ],
            [
              32,
              280
            ],
            [
              320,
              280
            ]
          ],
          "kind": "safe"
        }
      ],
      "default": "sys_mfi"
    },
    "c4_runtime": {
      "title": "01 · Kiến trúc Runtime & Điều phối NCKH (C4 Level 2 — Container & Flow)",
      "desc": "Đặc tả phiên bản: Scope → adapter có xác nhận → lõi được bàn giao → snapshot/ưu tiên/bằng chứng. Không suy trạng thái triển khai từ nhãn Sync/Async.",
      "w": 1120,
      "h": 895,
      "lanes": [
        [
          12,
          12,
          1096,
          155,
          "LỚP 1  ·  GIAO DIỆN WORKBENCH & CỔNG API ĐIỀU PHỐI (ENTRY & GATEWAY)",
          "kltn"
        ],
        [
          12,
          185,
          1096,
          165,
          "LỚP 2  ·  TẦNG TIỀN XỬ LÝ NHẸ & CÁCH LY AN TOÀN (PREPROCESSING ADAPTERS)",
          "nckh"
        ],
        [
          12,
          368,
          1096,
          215,
          "LỚP 3  ·  THỰC THI BA LÕI KLTN (SYNC NHANH VS. ASYNC WORKER NẶNG)",
          "kltn"
        ],
        [
          12,
          601,
          1096,
          280,
          "LỚP 4  ·  ĐIỀU PHỐI NCKH, GIẢI THÍCH XAI 2 TẦNG & ĐẦU RA AN TOÀN",
          "safe"
        ]
      ],
      "nodes": [
        [
          "client",
          45,
          56,
          285,
          84
        ],
        [
          "api",
          390,
          56,
          320,
          84
        ],
        [
          "adp_ocr",
          770,
          56,
          305,
          84
        ],
        [
          "adp_text",
          45,
          232,
          310,
          86
        ],
        [
          "adp_web",
          405,
          232,
          310,
          86
        ],
        [
          "adp_av",
          765,
          232,
          310,
          86
        ],
        [
          "eng_hieu",
          45,
          420,
          310,
          128
        ],
        [
          "eng_thao",
          405,
          420,
          310,
          128
        ],
        [
          "eng_hung",
          765,
          420,
          310,
          128
        ],
        [
          "orch",
          45,
          648,
          310,
          86
        ],
        [
          "xai",
          405,
          648,
          310,
          86
        ],
        [
          "out",
          765,
          648,
          310,
          86
        ],
        [
          "verdict_ui",
          240,
          768,
          640,
          84
        ]
      ],
      "edges": [
        {
          "a": "client",
          "b": "api",
          "label": "AnalysisRequest",
          "pts": [
            [
              330,
              98
            ],
            [
              390,
              98
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "api",
          "b": "adp_ocr",
          "label": "ảnh (NCKH)",
          "pts": [
            [
              710,
              98
            ],
            [
              770,
              98
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "api",
          "b": "adp_text",
          "label": "raw_text + flags",
          "pts": [
            [
              440,
              140
            ],
            [
              440,
              168
            ],
            [
              200,
              168
            ],
            [
              200,
              232
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "api",
          "b": "adp_web",
          "label": "url + static_html",
          "pts": [
            [
              550,
              140
            ],
            [
              550,
              232
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "api",
          "b": "adp_av",
          "label": "video / audio",
          "pts": [
            [
              660,
              140
            ],
            [
              660,
              168
            ],
            [
              860,
              168
            ],
            [
              860,
              232
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "adp_ocr",
          "b": "adp_text",
          "label": "text OCR",
          "pts": [
            [
              900,
              140
            ],
            [
              900,
              198
            ],
            [
              285,
              198
            ],
            [
              285,
              232
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "adp_ocr",
          "b": "adp_web",
          "label": "URL OCR",
          "pts": [
            [
              945,
              140
            ],
            [
              945,
              212
            ],
            [
              635,
              212
            ],
            [
              635,
              232
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "adp_text",
          "b": "eng_hieu",
          "label": "TF-IDF + spans",
          "pts": [
            [
              200,
              318
            ],
            [
              200,
              420
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "adp_web",
          "b": "eng_thao",
          "label": "URL + DOM stats",
          "pts": [
            [
              560,
              318
            ],
            [
              560,
              420
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "adp_web",
          "b": "eng_hieu",
          "label": "URL song song",
          "pts": [
            [
              450,
              318
            ],
            [
              450,
              388
            ],
            [
              295,
              388
            ],
            [
              295,
              420
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "adp_av",
          "b": "eng_hung",
          "label": "ROI + 16kHz",
          "pts": [
            [
              920,
              318
            ],
            [
              920,
              420
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "eng_hieu",
          "b": "orch",
          "label": "ScamResult",
          "pts": [
            [
              200,
              548
            ],
            [
              200,
              648
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "eng_thao",
          "b": "orch",
          "label": "PhishingResult",
          "pts": [
            [
              510,
              548
            ],
            [
              510,
              618
            ],
            [
              275,
              618
            ],
            [
              275,
              648
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "eng_hung",
          "b": "orch",
          "label": "DeepfakeResult",
          "pts": [
            [
              920,
              548
            ],
            [
              920,
              632
            ],
            [
              325,
              632
            ],
            [
              325,
              648
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "orch",
          "b": "xai",
          "label": "triage matrix",
          "pts": [
            [
              355,
              691
            ],
            [
              405,
              691
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "xai",
          "b": "out",
          "label": "2-layer XAI",
          "pts": [
            [
              715,
              691
            ],
            [
              765,
              691
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "out",
          "b": "verdict_ui",
          "label": "AnalysisSnapshot JSON",
          "pts": [
            [
              920,
              734
            ],
            [
              920,
              809
            ],
            [
              880,
              809
            ]
          ],
          "kind": "safe"
        }
      ],
      "default": "orch"
    },
    "c4_patterns": {
      "title": "02 · Orchestrator & 6 Mẫu Thiết kế Hệ thống (System Design Patterns)",
      "desc": "Kiến trúc kỹ thuật giúp hợp nhất 03 Khóa luận tốt nghiệp mà không làm biến dạng thang đo: Scope Strategy, Bulkhead, Zero-Trust AST, Scatter-Gather, Non-Intrusive Triage & Progressive UI.",
      "w": 1120,
      "h": 765,
      "lanes": [
        [
          12,
          12,
          1096,
          215,
          "01  ·  INGRESS GUARD, CÁCH LY TÀI NGUYÊN & SANDBOX BẢO MẬT",
          "safe"
        ],
        [
          12,
          245,
          1096,
          250,
          "02  ·  CORE ORCHESTRATION PIPELINE (PIPES & FILTERS · KHÔNG CỘNG GỘP ĐIỂM)",
          "nckh"
        ],
        [
          12,
          513,
          1096,
          235,
          "03  ·  EGRESS SANITIZER, RAM TTL, KHÔNG LƯU BỀN VỮNG & PROGRESSIVE RENDERING",
          "kltn"
        ]
      ],
      "nodes": [
        [
          "pat_scope",
          45,
          62,
          315,
          132
        ],
        [
          "pat_bulkhead",
          402,
          62,
          315,
          132
        ],
        [
          "pat_sandbox",
          760,
          62,
          315,
          132
        ],
        [
          "pat_scatter",
          45,
          315,
          315,
          138
        ],
        [
          "pat_triage",
          402,
          315,
          315,
          138
        ],
        [
          "xai",
          760,
          315,
          315,
          138
        ],
        [
          "out",
          140,
          575,
          380,
          128
        ],
        [
          "pat_prog",
          600,
          575,
          380,
          128
        ]
      ],
      "edges": [
        {
          "a": "pat_scope",
          "b": "pat_scatter",
          "label": "ScopedContext",
          "pts": [
            [
              202,
              194
            ],
            [
              202,
              315
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "pat_bulkhead",
          "b": "pat_scatter",
          "label": "Worker Pool",
          "pts": [
            [
              559,
              194
            ],
            [
              559,
              278
            ],
            [
              260,
              278
            ],
            [
              260,
              315
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "pat_sandbox",
          "b": "pat_scatter",
          "label": "DOM AST sạch",
          "pts": [
            [
              917,
              194
            ],
            [
              917,
              295
            ],
            [
              315,
              295
            ],
            [
              315,
              315
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "pat_scatter",
          "b": "pat_triage",
          "label": "Scam + Phish + AV",
          "pts": [
            [
              360,
              384
            ],
            [
              402,
              384
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "pat_triage",
          "b": "xai",
          "label": "Envelope & Dải ưu tiên",
          "pts": [
            [
              717,
              384
            ],
            [
              760,
              384
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "xai",
          "b": "out",
          "label": "evidence_id ↔ attribution_id",
          "pts": [
            [
              917,
              453
            ],
            [
              917,
              542
            ],
            [
              330,
              542
            ],
            [
              330,
              575
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "out",
          "b": "pat_prog",
          "label": "POST 202 + GET",
          "pts": [
            [
              520,
              639
            ],
            [
              600,
              639
            ]
          ],
          "kind": "normal"
        }
      ],
      "default": "pat_triage"
    },
    "c4_engines": {
      "title": "03 · Ba Lõi KLTN & Cơ chế Hạ cấp An toàn (C4 Level 3 — Components)",
      "desc": "Chi tiết thành phần bên trong 03 Khóa luận tốt nghiệp: kỷ luật thuật ngữ đầu ra, cơ chế hạ cấp khi thiếu/lỗi dữ liệu và XAI 2 tầng.",
      "w": 1120,
      "h": 785,
      "lanes": [
        [
          12,
          12,
          355,
          575,
          "KLTN 1 · NGUYỄN VĂN HIẾU (INVESTMENT SCAM)",
          "kltn"
        ],
        [
          382,
          12,
          355,
          575,
          "KLTN 2 · TRẦN PHƯƠNG THẢO (PHISHING WEB)",
          "kltn"
        ],
        [
          752,
          12,
          355,
          575,
          "KLTN 3 · LÊ GIA HƯNG (DEEPFAKE AV)",
          "kltn"
        ],
        [
          12,
          602,
          1095,
          168,
          "ĐẦU RA GIẢI THÍCH XAI 2 TẦNG & KỶ LUẬT THUẬT NGỮ",
          "safe"
        ]
      ],
      "nodes": [
        [
          "adp_text",
          37,
          62,
          305,
          82
        ],
        [
          "eng_hieu",
          37,
          215,
          305,
          122
        ],
        [
          "deg_hieu",
          37,
          405,
          305,
          84
        ],
        [
          "adp_web",
          407,
          62,
          305,
          82
        ],
        [
          "eng_thao",
          407,
          215,
          305,
          122
        ],
        [
          "deg_thao",
          407,
          405,
          305,
          84
        ],
        [
          "adp_av",
          777,
          62,
          305,
          82
        ],
        [
          "eng_hung",
          777,
          215,
          305,
          122
        ],
        [
          "deg_hung",
          777,
          405,
          305,
          84
        ],
        [
          "xai",
          45,
          650,
          580,
          92
        ],
        [
          "out",
          665,
          650,
          415,
          92
        ]
      ],
      "edges": [
        {
          "a": "adp_text",
          "b": "eng_hieu",
          "label": "text + SEC/IAPD",
          "pts": [
            [
              189,
              144
            ],
            [
              189,
              215
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "eng_hieu",
          "b": "deg_hieu",
          "label": "kiểm tra đủ căn cứ",
          "pts": [
            [
              189,
              337
            ],
            [
              189,
              405
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "deg_hieu",
          "b": "xai",
          "label": "AnalysisChannel · ENG-01",
          "pts": [
            [
              189,
              489
            ],
            [
              189,
              650
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "adp_web",
          "b": "eng_thao",
          "label": "URL + DOM stats",
          "pts": [
            [
              559,
              144
            ],
            [
              559,
              215
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "eng_thao",
          "b": "deg_thao",
          "label": "kiểm tra HTML lỗi",
          "pts": [
            [
              559,
              337
            ],
            [
              559,
              405
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "deg_thao",
          "b": "xai",
          "label": "AnalysisChannel · ENG-02",
          "pts": [
            [
              559,
              489
            ],
            [
              559,
              618
            ],
            [
              335,
              618
            ],
            [
              335,
              650
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "adp_av",
          "b": "eng_hung",
          "label": "ROI + 16kHz",
          "pts": [
            [
              929,
              144
            ],
            [
              929,
              215
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "eng_hung",
          "b": "deg_hung",
          "label": "kiểm tra audio & nén",
          "pts": [
            [
              929,
              337
            ],
            [
              929,
              405
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "deg_hung",
          "b": "xai",
          "label": "AnalysisChannel · ENG-03",
          "pts": [
            [
              929,
              489
            ],
            [
              929,
              632
            ],
            [
              480,
              632
            ],
            [
              480,
              650
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "xai",
          "b": "out",
          "label": "khóa chuẩn thuật ngữ",
          "pts": [
            [
              625,
              696
            ],
            [
              665,
              696
            ]
          ],
          "kind": "safe"
        }
      ],
      "default": "eng_thao"
    },
    "c4_offline": {
      "title": "04 · Dữ liệu Benchmark & Model Registry (Offline → Inference-Only)",
      "desc": "Kế hoạch nghiên cứu ngoại tuyến; cần artifact/log, baseline và bằng chứng đóng góp. Chưa có minh chứng huấn luyện hoặc phân phối ba gói mô hình trong hồ sơ.",
      "w": 1120,
      "h": 665,
      "lanes": [
        [
          12,
          12,
          1096,
          185,
          "01  ·  DỮ LIỆU BENCHMARK & PHÂN TÁCH CHỐNG RÒ RỈ (LEAKAGE-FREE SPLITS)",
          "kltn"
        ],
        [
          12,
          215,
          1096,
          185,
          "02  ·  HUẤN LUYỆN ĐỐI CHỨNG, HIỆU CHỈNH & ĐÓNG GÓI ARTIFACT",
          "nckh"
        ],
        [
          12,
          418,
          1096,
          232,
          "03  ·  PHÂN PHỐI TRỌNG SỐ TĨNH VÀO 3 LÕI RUNTIME (INFERENCE-ONLY)",
          "safe"
        ]
      ],
      "nodes": [
        [
          "mlops_data",
          55,
          65,
          450,
          92
        ],
        [
          "mlops_split",
          615,
          65,
          450,
          92
        ],
        [
          "mlops_train",
          55,
          268,
          450,
          92
        ],
        [
          "mlops_eval",
          615,
          268,
          450,
          92
        ],
        [
          "eng_hieu",
          45,
          482,
          310,
          128
        ],
        [
          "eng_thao",
          405,
          482,
          310,
          128
        ],
        [
          "eng_hung",
          765,
          482,
          310,
          128
        ]
      ],
      "edges": [
        {
          "a": "mlops_data",
          "b": "mlops_split",
          "label": "dữ liệu đã làm sạch",
          "pts": [
            [
              505,
              111
            ],
            [
              615,
              111
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "mlops_split",
          "b": "mlops_train",
          "label": "Train / Validation",
          "pts": [
            [
              840,
              157
            ],
            [
              840,
              198
            ],
            [
              280,
              198
            ],
            [
              280,
              268
            ]
          ],
          "kind": "normal"
        },
        {
          "a": "mlops_split",
          "b": "mlops_eval",
          "label": "Frozen Test Set",
          "pts": [
            [
              890,
              157
            ],
            [
              890,
              268
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "mlops_train",
          "b": "mlops_eval",
          "label": "mô hình & ngưỡng τ",
          "pts": [
            [
              505,
              314
            ],
            [
              615,
              314
            ]
          ],
          "kind": "nckh"
        },
        {
          "a": "mlops_eval",
          "b": "eng_hieu",
          "label": "scam_cal_v1.pkl",
          "pts": [
            [
              780,
              360
            ],
            [
              780,
              434
            ],
            [
              200,
              434
            ],
            [
              200,
              482
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "mlops_eval",
          "b": "eng_thao",
          "label": "phish_b3_v1.pkl",
          "pts": [
            [
              840,
              360
            ],
            [
              840,
              448
            ],
            [
              560,
              448
            ],
            [
              560,
              482
            ]
          ],
          "kind": "safe"
        },
        {
          "a": "mlops_eval",
          "b": "eng_hung",
          "label": "av_sync_v1.pt",
          "pts": [
            [
              920,
              360
            ],
            [
              920,
              482
            ]
          ],
          "kind": "safe"
        }
      ],
      "default": "mlops_eval"
    },
    "c4_p2": {
      "title": "05 · Đề xuất P2 và vòng đời có kiểm duyệt",
      "desc": "Các khối dưới đây là thiết kế đề xuất; có diễn tập UI/chính sách, chưa có dịch vụ P2 hoặc MLOps thực tế.",
      "w": 1120,
      "h": 820,
      "lanes": [
        [
          15,
          15,
          1090,
          200,
          "CLIENT CÓ MÃ; KHÔNG CHỨNG MINH BACKEND",
          "safe"
        ],
        [
          15,
          230,
          1090,
          320,
          "THIẾT KẾ P2 — KHÔNG ĐỔI ĐIỂM BA LÕI",
          "nckh"
        ],
        [
          15,
          565,
          1090,
          235,
          "KHO PHẢN HỒI / PHÁT HÀNH THAM CHIẾU RIÊNG — KHÔNG TỰ VÀO TRAIN/TEST",
          "safe"
        ]
      ],
      "nodes": [
        [
          "client",
          385,
          75,
          350,
          100
        ],
        [
          "adaptive",
          35,
          310,
          310,
          130
        ],
        [
          "advice",
          405,
          310,
          310,
          130
        ],
        [
          "feedback",
          775,
          310,
          310,
          130
        ],
        [
          "feedback_quarantine",
          60,
          650,
          310,
          110
        ],
        [
          "release_review",
          430,
          650,
          310,
          110
        ],
        [
          "release_control",
          800,
          650,
          270,
          110
        ]
      ],
      "edges": [
        {
          "a": "client",
          "b": "adaptive",
          "label": "ngữ cảnh thiếu → tối đa 2 câu hỏi",
          "kind": "nckh"
        },
        {
          "a": "client",
          "b": "advice",
          "label": "tùy chọn; 0–1 lần thử",
          "kind": "nckh"
        },
        {
          "a": "client",
          "b": "feedback",
          "label": "opt-in riêng",
          "kind": "nckh"
        },
        {
          "a": "feedback",
          "b": "feedback_quarantine",
          "label": "opt-in; kho riêng, chưa là nhãn",
          "kind": "safe"
        },
        {
          "a": "feedback_quarantine",
          "b": "release_review",
          "label": "review; không tự vào train/test",
          "kind": "safe"
        },
        {
          "a": "release_review",
          "b": "release_control",
          "label": "human approval + rollback",
          "kind": "safe"
        }
      ],
      "default": "adaptive"
    },
    "c4_evidence": {
      "title": "06 · T-shaped và quan hệ bằng chứng mục tiêu",
      "desc": "Nét đứt: hướng thiết kế chưa cam kết; quy tắc điều phối hiện tại không tự tạo quan hệ. IR01–IR08 tại Core Features §4.1.",
      "w": 1120,
      "h": 570,
      "lanes": [
        [
          12,
          12,
          1096,
          215,
          "ĐẶC TẢ PHIÊN BẢN HIỆN TẠI — MỨC TRIỂN KHAI THEO HỒ SƠ",
          "safe"
        ],
        [
          12,
          245,
          1096,
          310,
          "MỤC TIÊU CHƯA CAM KẾT — KHÔNG ĐỔI CONTRACT HOẶC ĐỀ CƯƠNG",
          "nckh"
        ]
      ],
      "nodes": [
        [
          "orch",
          45,
          65,
          310,
          120
        ],
        [
          "xai",
          405,
          65,
          310,
          120
        ],
        [
          "out",
          765,
          65,
          310,
          120
        ],
        [
          "target_scope",
          45,
          335,
          310,
          140
        ],
        [
          "target_relation",
          405,
          335,
          310,
          140
        ],
        [
          "target_guidance",
          765,
          335,
          310,
          140
        ]
      ],
      "edges": [
        {
          "a": "orch",
          "b": "xai",
          "kind": "normal",
          "label": "kết quả và neo dữ liệu"
        },
        {
          "a": "xai",
          "b": "out",
          "kind": "normal",
          "label": "hiển thị có giới hạn"
        },
        {
          "a": "target_scope",
          "b": "target_relation",
          "kind": "nckh",
          "label": "use case được duyệt"
        },
        {
          "a": "target_relation",
          "b": "target_guidance",
          "kind": "nckh",
          "label": "quan hệ có căn cứ"
        }
      ],
      "default": "target_relation"
    }
  }
}
```

## script-2 (text/javascript)


```javascript

// Application invariants supplement the OpenAPI JSON Schema.
const Contract = (() => {
  const engines = ['ENG-01','ENG-02','ENG-03'];
  const states = ['NOT_SUBMITTED','QUEUED','RUNNING','COMPLETED','DEGRADED','ABSTAINED','UNAVAILABLE','ERROR','OUT_OF_SCOPE'];
  const success = c => ['COMPLETED','DEGRADED'].includes(c.status);
  const fail = text => { throw new Error('Snapshot v0.9 không hợp lệ: '+text); };
  const require = (condition,text) => { if (!condition) fail(text); };
  function assertSnapshot(s,scope,id) {
    require(s && /^[A-Za-z0-9_-]{1,80}$/.test(s.analysis_id || ''),'analysis_id');
    require(['nckh','eng01','eng02','eng03'].includes(s.scope) && (!scope || s.scope===scope) && (!id || s.analysis_id===id),'Scope/mã lượt');
    require(Number.isInteger(s.revision) && s.revision>=0 && typeof s.done==='boolean' && Number.isFinite(Date.parse(s.expires_at)),'revision/done/expires_at');
    require(Array.isArray(s.channels) && s.channels.length===3 && engines.every(e=>s.channels.filter(c=>c.engine===e).length===1),'ba engine duy nhất');
    require(Array.isArray(s.sources) && Array.isArray(s.verification_actions) && s.verification_actions.every(x=>typeof x==='string'),'nguồn/hành động');
    const sourceIds=new Set(), evidenceIds=new Set(), attributionIds=new Set(), evidenceMap=new Map();
    for(const src of s.sources) {
      require(typeof src.source_id==='string' && !sourceIds.has(src.source_id),'source_id duy nhất');
      sourceIds.add(src.source_id);
      require(['TEXT','URL','HTML','MEDIA','OCR_TEXT'].includes(src.kind) && typeof src.label==='string','loại nguồn');
      require(typeof src.content==='string' || src.content===null,'nội dung nguồn');
    }
    const own={'ENG-01':'eng01','ENG-02':'eng02','ENG-03':'eng03'};
    for(const c of s.channels) {
      require(states.includes(c.status) && Array.isArray(c.evidence) && Array.isArray(c.attributions) && Array.isArray(c.warnings),'trạng thái/mảng kênh');
      if(s.scope!=='nckh' && own[c.engine]!==s.scope) require(c.status==='OUT_OF_SCOPE','engine ngoài Scope');
      else require(c.status!=='OUT_OF_SCOPE','engine trong Scope');
      if(success(c)) {
        require(Number.isFinite(c.score) && c.score>=0 && c.score<=1 && ['LOW','MEDIUM','HIGH'].includes(c.priority),'điểm/ưu tiên');
        require(c.score_type===(c.engine==='ENG-01'?'calibrated_probability':'suspicion_score'),'loại điểm');
        const modes=c.engine==='ENG-01'?['TEXT','URL_CONTEXT']:c.engine==='ENG-02'?['B0','B1','B3']:['AUDIO_VISUAL','VISUAL_ONLY','AUDIO_ONLY'];
        require(modes.includes(c.mode),'chế độ');
      } else {
        require(['score','score_type','priority','threshold','audio','forgery_category'].every(k=>c[k]===null) && !c.evidence.length && !c.attributions.length,'kênh không có kết quả phải bỏ điểm/bằng chứng');
      }
      if(c.mode==='VISUAL_ONLY') require(c.engine==='ENG-03' && c.audio==='NOT_EVALUATED' && c.forgery_category===null,'VISUAL_ONLY');
      if(c.mode==='AUDIO_ONLY') require(c.engine==='ENG-03' && c.audio==='EVALUATED' && c.forgery_category===null,'AUDIO_ONLY');
      if(c.mode==='AUDIO_VISUAL') require(c.audio==='EVALUATED','AUDIO_VISUAL');
      if(c.engine!=='ENG-03') require(c.audio===null && c.forgery_category===null,'metadata video ở engine khác');
      if(c.forgery_category!==null) require(c.mode==='AUDIO_VISUAL' && ['REAL_VIDEO_REAL_AUDIO','FAKE_VIDEO_REAL_AUDIO','REAL_VIDEO_FAKE_AUDIO','FAKE_VIDEO_FAKE_AUDIO'].includes(c.forgery_category),'nhãn tổ hợp');
      for(const ev of c.evidence) {
        require(typeof ev.evidence_id==='string' && !evidenceIds.has(ev.evidence_id) && sourceIds.has(ev.source_id),'ID/tham chiếu evidence');
        evidenceIds.add(ev.evidence_id);evidenceMap.set(ev.evidence_id,ev);
        require(typeof ev.label==='string' && typeof ev.detail==='string' && ev.loc && typeof ev.loc==='object','nội dung evidence');
        const src=s.sources.find(x=>x.source_id===ev.source_id), loc=ev.loc;
        if(loc.line!==undefined) require(src.kind==='HTML' && Number.isInteger(loc.line) && loc.line>=1 && loc.line<=(src.content||'').split('\n').length,'dòng HTML');
        if(loc.start_char!==undefined || loc.end_char!==undefined) require(['TEXT','OCR_TEXT','URL'].includes(src.kind) && Number.isInteger(loc.start_char) && Number.isInteger(loc.end_char) && loc.start_char>=0 && loc.end_char>loc.start_char && loc.end_char<=(src.content||'').length,'vị trí UTF-16');
        if(loc.start_sec!==undefined || loc.end_sec!==undefined) require(src.kind==='MEDIA' && Number.isFinite(loc.start_sec) && Number.isFinite(loc.end_sec) && loc.start_sec>=0 && loc.end_sec>loc.start_sec && loc.end_sec<=30 && ['VISUAL','AUDIO'].includes(loc.stream),'vị trí media');
        if(loc.stream==='VISUAL')require(c.mode!=='AUDIO_ONLY','AUDIO_ONLY không có bằng chứng hình');
        if(loc.stream==='AUDIO')require(c.audio==='EVALUATED','bằng chứng tiếng chưa đánh giá');
      }
      for(const attr of c.attributions) {
        require(typeof attr.attribution_id==='string' && !attributionIds.has(attr.attribution_id) && Array.isArray(attr.evidence_ids),'ID attribution');
        attributionIds.add(attr.attribution_id);
        require(attr.evidence_ids.every(id=>c.evidence.some(e=>e.evidence_id===id)),'attribution trỏ evidence trong cùng kênh');
        require(['method','label','value_label','limitation'].every(k=>typeof attr[k]==='string'),'nội dung attribution');
      }
    }
    const pending=s.channels.some(c=>['QUEUED','RUNNING'].includes(c.status));
    require(s.done===!pending,'done không khớp trạng thái');
    const priorities=s.channels.filter(success).map(c=>c.priority);
    const priority=['HIGH','MEDIUM','LOW'].find(p=>priorities.includes(p)) || (pending?'PENDING':'INSUFFICIENT_EVIDENCE');
    require(s.triage && s.triage.priority===priority && typeof s.triage.summary==='string' && Array.isArray(s.triage.evidence_ids),'triage');
    const used=new Set();
    for(const id of s.triage.evidence_ids) {
      const ev=evidenceMap.get(id);
      require(ev && !used.has(ev.source_id),'triage trùng nguồn hoặc evidence không tồn tại');
      used.add(ev.source_id);
    }
    return s;
  }
  return {assertSnapshot};
})();
if(typeof module!=='undefined') module.exports=Contract;

const CATALOG={"version":"0.9.0","openapi_ref":"MFI_04_Architecture_v0.9.html#openapi","note":"30 AT, 18 CASE. Điểm/snapshot là fixture. CF11–CF13 và CASE-14/15/17 là thiết kế P2 với diễn tập chính sách, không phải dịch vụ đã tích hợp. CASE-13/16/18 là kiểm tra registry/adapter/giao thức; không giả thành snapshot phân tích. Xem sổ bằng chứng và Validation Report để biết mức thực thi.","checks":[{"at":"AT01","feature":"CF01","case_id":"CASE-02","scope":"eng01","expected":"Scope eng01 chỉ mở văn bản và URL (ADP-01 độc lập). ENG-02 và ENG-03 trả OUT_OF_SCOPE.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT02","feature":"CF01","case_id":"CASE-04","scope":"eng02","expected":"Scope eng02 chỉ mở URL và HTML tĩnh. API từ chối payload chứa trường video hoặc text bằng HTTP 422 (SCOPE_VIOLATION).","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT03","feature":"CF01","case_id":"CASE-05","scope":"eng03","expected":"Scope eng03 chỉ mở video. Khi đổi Scope, Workbench dừng polling lượt cũ và xóa sạch kết quả cũ khỏi giao diện.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT04","feature":"CF02","case_id":"CASE-01","scope":"nckh","expected":"Bản ghi ENG-01 chỉ hiển thị xác suất khi COMPLETED và score_type là calibrated_probability.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT05","feature":"CF02","case_id":"CASE-02","scope":"eng01","expected":"ENG-01 ABSTAINED: score_type, score, priority và threshold đều null; evidence/attributions rỗng. Tổng hợp INSUFFICIENT_EVIDENCE khi mọi kênh đã xong và không có kết quả hợp lệ.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT06","feature":"CF02","case_id":"CASE-01","scope":"nckh","expected":"Tín hiệu văn bản định vị đúng cụm gốc (start_char/end_char). Góc Hội đồng ghi phương pháp đóng góp, phiên bản mô hình và giới hạn (limitation).","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT07","feature":"CF03","case_id":"CASE-04","scope":"eng02","expected":"Ca HTML có biểu mẫu hiển thị đúng số dòng (loc.line). Điểm gọi là suspicion_score (điểm nghi vấn) kèm ngưỡng B3.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT08","feature":"CF03","case_id":"CASE-04","scope":"eng02","expected":"Mở ca HTML tĩnh có thẻ tài nguyên ngoài vô hại. Zero-Trust Sandbox DOM (BeautifulSoup/lxml + nh3) hiển thị dạng văn bản thoát mã chỉ đọc và không phát sinh request mạng.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT09","feature":"CF03","case_id":"CASE-06","scope":"eng02","expected":"HTML bảo trì lành tính không sinh bằng chứng giả về biểu mẫu, mật khẩu hoặc chuyển dữ liệu sang miền lạ.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT10","feature":"CF03","case_id":"CASE-08","scope":"eng02","expected":"Yêu cầu phishing_mode=B0 trả mode=B0. Yêu cầu B1 cùng URL trả mode=B1 và không sử dụng DOM.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT11","feature":"CF04","case_id":"CASE-03","scope":"eng02","expected":"Yêu cầu B3 với static_html rỗng/thiếu và URL hợp lệ → tự động hạ cấp an toàn status=DEGRADED, mode=B1, có cảnh báo chưa phân tích HTML và giữ suspicion_score B1.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT12","feature":"CF04","case_id":"CASE-03","scope":"eng02","expected":"Kiểm tra bổ sung ở API với URL B3 và HTML lỗi giải mã sau tiếp nhận → hạ cấp B1 (DEGRADED). Payload vượt giới hạn HTTP → 413 (PAYLOAD_TOO_LARGE).","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT13","feature":"CF05","case_id":"CASE-01","scope":"nckh","expected":"Pha 1 Sync Fast-Path trả 202 với early_snapshot (done=false): khi ENG-03 đang RUNNING trên Bulkhead Worker Pool, snapshot chỉ chứa kết quả kênh đã xong; video chưa sinh tín hiệu hay ảnh hưởng triage.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT14","feature":"CF05","case_id":"CASE-01","scope":"nckh","expected":"Pha 2 khi ENG-03 hoàn thành (done=true), hiển thị đủ hai luồng VISUAL và AUDIO đã đánh giá cùng mốc giây (start_sec/end_sec) khớp bằng chứng.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT15","feature":"CF05","case_id":"CASE-01","scope":"nckh","expected":"Khi có đóng góp Grad-CAM, bắt buộc hiển thị giới hạn vùng chú ý (limitation). Nhãn tổ hợp 4 nhóm FakeAVCeleb (forgery_category) chỉ dùng khi mode=AUDIO_VISUAL.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT16","feature":"CF06","case_id":"CASE-05","scope":"eng03","expected":"Video thiếu tiếng → status=DEGRADED, mode=VISUAL_ONLY, audio=NOT_EVALUATED, forgery_category=null. Nén mờ có cảnh báo riêng trong warnings.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT17","feature":"CF06","case_id":"CASE-09","scope":"eng03","expected":"Video hỏng sau tiếp nhận → status=ERROR hoặc UNAVAILABLE theo nguyên nhân, score=null, không làm gián đoạn các kênh khác.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT18","feature":"CF07","case_id":"CASE-04","scope":"eng02","expected":"P0: B hiển thị bằng chứng, đóng góp sẵn có và liên kết tối thiểu; A ẩn phần giải thích nhưng giữ điểm, trạng thái, cảnh báo chất lượng, lựa chọn xác minh và cách trả lời tương đương. P1: liên kết hai chiều cùng evidence_id. Giao thức thu H1 được duyệt riêng.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT19","feature":"CF08","case_id":"CASE-07","scope":"nckh","expected":"OCR (ADP-03) chỉ mở trong Scope nckh, trả bản trích (OcrResult) để người dùng rà soát. Sau xác nhận, lượt phân tích chỉ sử dụng nội dung đã xác nhận.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT20","feature":"CF09","case_id":"CASE-01","scope":"nckh","expected":"URL dùng chung một source_id ở ENG-01 và ENG-02. Non-Intrusive Triage Matrix lấy mức ưu tiên cao nhất trong các kênh hợp lệ, không cộng gộp điểm số và không lặp evidence_ids.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT21","feature":"CF08","case_id":"CASE-10","scope":"nckh","expected":"Ảnh mờ không đọc được chữ gửi tới POST /api/v1/ocr trả status=UNAVAILABLE, text=\"\", urls=[], ocr_confidence=null và không tự suy diễn nội dung.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT22","feature":"CF06","case_id":"CASE-11","scope":"eng03","expected":"Video hỏng khung hình nhưng còn âm thanh hợp lệ → ENG-03 hạ cấp status=DEGRADED, mode=AUDIO_ONLY, audio=EVALUATED, forgery_category=null kèm cảnh báo luồng hình.","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT23","feature":"CF01","case_id":"CASE-12","scope":"eng02","expected":"Cổng xác thực hợp đồng từ chối payload vi phạm Scope bằng HTTP 422 (Problem.code=SCOPE_VIOLATION) và từ chối payload quá dung lượng bằng HTTP 413 (PAYLOAD_TOO_LARGE).","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT24","feature":"CF09","case_id":"CASE-12","scope":"nckh","expected":"No Persistent Storage: mọi phản hồi có header Cache-Control: no-store; polling GET /api/v1/analyze/{analysis_id} sau mốc expires_at (≤ 10 phút trên PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô)) trả HTTP 404 (ANALYSIS_NOT_FOUND_OR_EXPIRED); Bulkhead quá tải trả HTTP 503 (SERVICE_BUSY).","verification_status":"not-executed-against-model-backend","required_evidence":"Bản ghi kiểm thử theo phạm vi: fixture/schema/UI hoặc backend/mô hình thật. Ghi cấu hình, phiên bản, kết quả và giới hạn; không lấy kỳ vọng làm kết quả."},{"at":"AT25","feature":"CF01","case_id":"CASE-13","expected":"Mỗi module có mức bằng chứng và đầu mối đề xuất; không gán hoàn thành mô hình/đóng góp thành viên khi thiếu minh chứng. G1–G5 dùng NOT_ASSESSED cho báo cáo chưa có.","verification_status":"DESIGN_OR_LOCAL_POLICY_ONLY_NOT_REAL_BACKEND","required_evidence":"Xem Validation Report cho mức kiểm tra đã chạy; G1–G5 cần minh chứng riêng."},{"at":"AT26","feature":"CF11","case_id":"CASE-14","expected":"Chỉ ở NCKH/P2: tối đa hai câu hỏi; YES/NO/UNKNOWN/SKIPPED thành FactObservation user_reported/UNVERIFIED. Chỉ xếp lại việc cần xác minh; channels, score và triage gốc không đổi. Lượt mới xóa lời khai cũ.","verification_status":"DESIGN_OR_LOCAL_POLICY_ONLY_NOT_REAL_BACKEND","required_evidence":"Xem Validation Report cho mức kiểm tra đã chạy; G1–G5 cần minh chứng riêng."},{"at":"AT27","feature":"CF12","case_id":"CASE-15","expected":"Mặc định 0 call; khi bật tối đa một lần thử mỗi analysis_id, kể cả timeout/lỗi. Idempotency, không retry ngầm; chỉ template/evidence ID hợp lệ. Fallback khi lỗi, đổi revision, circuit open hoặc hết ngân sách. Không gọi LLM thật trong prototype.","verification_status":"DESIGN_OR_LOCAL_POLICY_ONLY_NOT_REAL_BACKEND","required_evidence":"Xem Validation Report cho mức kiểm tra đã chạy; G1–G5 cần minh chứng riêng."},{"at":"AT28","feature":"CF08","case_id":"CASE-16","expected":"Adapter chuẩn hóa đúng text/url/static_html của core; source_provenance ở NCKH envelope/Source, không thành đặc trưng lõi. URL trùng từ chat/OCR cùng source_id, hợp origin và triage không tính trùng; không gộp query/path/fragment khác nhau.","verification_status":"DESIGN_OR_LOCAL_POLICY_ONLY_NOT_REAL_BACKEND","required_evidence":"Xem Validation Report cho mức kiểm tra đã chạy; G1–G5 cần minh chứng riêng."},{"at":"AT29","feature":"CF13","case_id":"CASE-17","expected":"Feedback phải opt-in, metadata-only và QUARANTINED_UNREVIEWED. Không tự huấn luyện hoặc tự sửa danh sách. Human-approved release có manifest/checksum, reviewer khác người chuẩn bị, candidate tách test khóa và rollback về bản đã biết tốt.","verification_status":"DESIGN_OR_LOCAL_POLICY_ONLY_NOT_REAL_BACKEND","required_evidence":"Xem Validation Report cho mức kiểm tra đã chạy; G1–G5 cần minh chứng riêng."},{"at":"AT30","feature":"CF07","case_id":"CASE-18","expected":"H1 giữ chỉ số chính chọn đúng xác minh đầu tiên; thêm ELA qua cùng neutral viewer sau khi khóa quyết định; benign specificity, scam sensitivity và balanced accuracy báo cáo riêng. Ca bất định không bị ép vào benign/scam; CI bootstrap theo người và kế hoạch đa kiểm định chốt G2.","verification_status":"DESIGN_OR_LOCAL_POLICY_ONLY_NOT_REAL_BACKEND","required_evidence":"Xem Validation Report cho mức kiểm tra đã chạy; G1–G5 cần minh chứng riêng."}],"cases":[{"case_id":"CASE-01","title":"Đa kênh phối hợp","snapshot":{"analysis_id":"CASE-01","scope":"nckh","revision":2,"done":true,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"COMPLETED","reason":"Mẫu có cam kết tài chính cụ thể.","mode":"TEXT","priority":"HIGH","score_type":"calibrated_probability","score":0.82,"threshold":null,"model_version":"fixture-scam-06","audio":null,"forgery_category":null,"latency_ms":42,"warnings":[],"evidence":[{"evidence_id":"ev-text","source_id":"src-text","label":"Cam kết lợi nhuận cố định","detail":"Đối chiếu với câu nằm trong hiện vật.","loc":{"start_char":0,"end_char":39}},{"evidence_id":"ev-invest-url","source_id":"src-url","label":"URL đi kèm lời mời","detail":"URL được xem trong ngữ cảnh chào mời.","loc":{}}],"attributions":[{"attribution_id":"attr-invest","evidence_ids":["ev-text"],"method":"TF-IDF và mô hình tuyến tính","label":"Cụm từ cam kết","value_label":"Ví dụ +0,28","limitation":"Trọng số minh họa phụ thuộc mô hình."}]},{"engine":"ENG-02","status":"COMPLETED","reason":"URL và HTML tĩnh có dấu hiệu cần xác minh.","mode":"B3","priority":"HIGH","score_type":"suspicion_score","score":0.87,"threshold":0.65,"model_version":"fixture-web-06","audio":null,"forgery_category":null,"latency_ms":68,"warnings":[],"evidence":[{"evidence_id":"ev-web-form","source_id":"src-html","label":"Dòng HTML có trường mật khẩu","detail":"Trường mật khẩu thuộc biểu mẫu gửi sang miền khác.","loc":{"line":4}},{"evidence_id":"ev-web-url","source_id":"src-url","label":"URL trong lượt rà soát","detail":"Cùng nguồn URL với ngữ cảnh được xem ở ENG-01.","loc":{}}],"attributions":[{"attribution_id":"attr-web","evidence_ids":["ev-web-form"],"method":"SHAP","label":"Đặc trưng biểu mẫu","value_label":"Ví dụ +0,31","limitation":"Đóng góp minh họa phụ thuộc mô hình và đầu vào."}]},{"engine":"ENG-03","status":"COMPLETED","reason":"Ca mẫu có mốc cần xem lại ở hình và tiếng.","mode":"AUDIO_VISUAL","priority":"MEDIUM","score_type":"suspicion_score","score":0.71,"threshold":null,"model_version":"fixture-av-06","audio":"EVALUATED","forgery_category":"FAKE_VIDEO_REAL_AUDIO","latency_ms":1840,"warnings":[],"evidence":[{"evidence_id":"ev-av","source_id":"src-media","label":"Mốc hình 2,4–5,1 giây","detail":"Rà soát khoảng thời gian được đánh dấu.","loc":{"start_sec":2.4,"end_sec":5.1,"stream":"VISUAL"}},{"evidence_id":"ev-av-audio","source_id":"src-media","label":"Mốc tiếng 2,4–4,3 giây","detail":"Đối chiếu âm thanh quanh mốc đối với ca phối hợp.","loc":{"start_sec":2.4,"end_sec":4.3,"stream":"AUDIO"}}],"attributions":[{"attribution_id":"attr-av","evidence_ids":["ev-av"],"method":"Grad-CAM","label":"Vùng quanh khẩu hình","value_label":"Vùng chú ý mô phỏng","limitation":"Grad-CAM thể hiện vùng mô hình chú ý. Xác minh giả mạo cần thêm căn cứ."}]}],"sources":[{"source_id":"src-text","kind":"TEXT","label":"Lời mời đầu tư","content":"Cam kết lợi nhuận cố định 18% mỗi tháng. Vui lòng chuyển tiền vào tài khoản cá nhân để giữ suất."},{"source_id":"src-url","kind":"URL","label":"URL hiện vật","content":"https://kiem-tra-tai-khoan.example/xac-minh"},{"source_id":"src-html","kind":"HTML","label":"Mã nguồn HTML tĩnh","content":"\u003c!doctype html>\n\u003chtml>\u003cbody>\n\u003cform action=\"https://tiep-nhan.example/gui\" method=\"post\">\n  \u003cinput type=\"password\" name=\"demo\">\n\u003c/form>\n\u003cimg src=\"https://tai-nguyen.example/anh.png\" alt=\"Mẫu\">\n\u003c/body>\u003c/html>"},{"source_id":"src-media","kind":"MEDIA","label":"Video mẫu · 8 giây","content":null}],"triage":{"priority":"HIGH","summary":"Tín hiệu từ lời mời và HTML cần xác minh trước. URL dùng chung một nguồn.","evidence_ids":["ev-text","ev-invest-url","ev-web-form"]},"verification_actions":["Đối chiếu thông tin tổ chức qua kênh chính thức trước khi chuyển tiền.","Mở ứng dụng hoặc trang chính thức đã biết để kiểm tra thông báo.","Liên hệ lại qua số đã lưu để xác minh yêu cầu."]},"fixture_media":"video mẫu có tiếng","early_snapshot":{"analysis_id":"CASE-01","scope":"nckh","revision":1,"done":false,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"COMPLETED","reason":"Mẫu có cam kết tài chính cụ thể.","mode":"TEXT","priority":"HIGH","score_type":"calibrated_probability","score":0.82,"threshold":null,"model_version":"fixture-scam-06","audio":null,"forgery_category":null,"latency_ms":42,"warnings":[],"evidence":[{"evidence_id":"ev-text","source_id":"src-text","label":"Cam kết lợi nhuận cố định","detail":"Đối chiếu với câu nằm trong hiện vật.","loc":{"start_char":0,"end_char":39}},{"evidence_id":"ev-invest-url","source_id":"src-url","label":"URL đi kèm lời mời","detail":"URL được xem trong ngữ cảnh chào mời.","loc":{}}],"attributions":[{"attribution_id":"attr-invest","evidence_ids":["ev-text"],"method":"TF-IDF và mô hình tuyến tính","label":"Cụm từ cam kết","value_label":"Ví dụ +0,28","limitation":"Trọng số minh họa phụ thuộc mô hình."}]},{"engine":"ENG-02","status":"COMPLETED","reason":"URL và HTML tĩnh có dấu hiệu cần xác minh.","mode":"B3","priority":"HIGH","score_type":"suspicion_score","score":0.87,"threshold":0.65,"model_version":"fixture-web-06","audio":null,"forgery_category":null,"latency_ms":68,"warnings":[],"evidence":[{"evidence_id":"ev-web-form","source_id":"src-html","label":"Dòng HTML có trường mật khẩu","detail":"Trường mật khẩu thuộc biểu mẫu gửi sang miền khác.","loc":{"line":4}},{"evidence_id":"ev-web-url","source_id":"src-url","label":"URL trong lượt rà soát","detail":"Cùng nguồn URL với ngữ cảnh được xem ở ENG-01.","loc":{}}],"attributions":[{"attribution_id":"attr-web","evidence_ids":["ev-web-form"],"method":"SHAP","label":"Đặc trưng biểu mẫu","value_label":"Ví dụ +0,31","limitation":"Đóng góp minh họa phụ thuộc mô hình và đầu vào."}]},{"engine":"ENG-03","status":"RUNNING","reason":"Đang xử lý hiện vật mẫu.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[{"source_id":"src-text","kind":"TEXT","label":"Lời mời đầu tư","content":"Cam kết lợi nhuận cố định 18% mỗi tháng. Vui lòng chuyển tiền vào tài khoản cá nhân để giữ suất."},{"source_id":"src-url","kind":"URL","label":"URL hiện vật","content":"https://kiem-tra-tai-khoan.example/xac-minh"},{"source_id":"src-html","kind":"HTML","label":"Mã nguồn HTML tĩnh","content":"\u003c!doctype html>\n\u003chtml>\u003cbody>\n\u003cform action=\"https://tiep-nhan.example/gui\" method=\"post\">\n  \u003cinput type=\"password\" name=\"demo\">\n\u003c/form>\n\u003cimg src=\"https://tai-nguyen.example/anh.png\" alt=\"Mẫu\">\n\u003c/body>\u003c/html>"}],"triage":{"priority":"HIGH","summary":"Kết quả tạm thời từ các kênh đã hoàn thành.","evidence_ids":["ev-text","ev-invest-url","ev-web-form"]},"verification_actions":["Đối chiếu thông tin tổ chức qua kênh chính thức trước khi chuyển tiền.","Mở ứng dụng hoặc trang chính thức đã biết để kiểm tra thông báo."]},"evidence_level":"synthetic-ui-contract-fixture","requires_external_fixture":true,"request_template":{"scope":"nckh","text":"Cam kết lợi nhuận cố định 18% mỗi tháng. Vui lòng chuyển tiền vào tài khoản cá nhân để giữ suất.","url":"https://kiem-tra-tai-khoan.example/xac-minh","static_html":"\u003c!doctype html>\n\u003chtml>\u003cbody>\n\u003cform action=\"https://tiep-nhan.example/gui\" method=\"post\">\n  \u003cinput type=\"password\" name=\"demo\">\n\u003c/form>\n\u003cimg src=\"https://tai-nguyen.example/anh.png\" alt=\"Mẫu\">\n\u003c/body>\u003c/html>","phishing_mode":"B3"},"fixture_instruction":"Gắn tệp ảnh/video được cấp phép, có manifest và đúng tình huống; không dùng snapshot dựng sẵn làm kết quả mô hình."},{"case_id":"CASE-02","title":"Lời mời thiếu căn cứ","request":{"scope":"eng01","text":"Mời tham dự hội thảo về kiến thức quản trị danh mục."},"snapshot":{"analysis_id":"CASE-02","scope":"eng01","revision":2,"done":true,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"ABSTAINED","reason":"Văn bản thiếu bối cảnh để áp dụng mô hình.","mode":"TEXT","priority":null,"score_type":null,"score":null,"threshold":null,"model_version":"fixture-scam-06","audio":null,"forgery_category":null,"latency_ms":18,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-03","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[{"source_id":"src-text","kind":"TEXT","label":"Lời mời","content":"Mời tham dự hội thảo về kiến thức quản trị danh mục."}],"triage":{"priority":"INSUFFICIENT_EVIDENCE","summary":"Chưa đủ căn cứ để đưa ra đánh giá.","evidence_ids":[]},"verification_actions":["Cung cấp thêm hiện vật liên quan trước khi diễn giải kết quả."]},"evidence_level":"synthetic-ui-contract-fixture"},{"case_id":"CASE-03","title":"HTML lỗi hoặc trống, hạ cấp B3 → B1","request":{"scope":"eng02","url":"https://thong-bao.example/doi-chieu","phishing_mode":"B3","static_html":""},"snapshot":{"analysis_id":"CASE-03","scope":"eng02","revision":2,"done":true,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"DEGRADED","reason":"Chưa phân tích nội dung HTML. Đang dùng kết quả B1.","mode":"B1","priority":"MEDIUM","score_type":"suspicion_score","score":0.52,"threshold":0.65,"model_version":"fixture-web-06","audio":null,"forgery_category":null,"latency_ms":24,"warnings":[],"evidence":[{"evidence_id":"ev-b1","source_id":"src-url","label":"URL cần đối chiếu","detail":"Ca mẫu chỉ cung cấp URL.","loc":{}}],"attributions":[]},{"engine":"ENG-03","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[{"source_id":"src-url","kind":"URL","label":"URL hiện vật","content":"https://thong-bao.example/doi-chieu"}],"triage":{"priority":"MEDIUM","summary":"Kết quả chỉ áp dụng cho URL đã cung cấp.","evidence_ids":["ev-b1"]},"verification_actions":["Mở ứng dụng hoặc trang chính thức đã biết để kiểm tra thông báo."]},"evidence_level":"synthetic-ui-contract-fixture"},{"case_id":"CASE-04","title":"B3 có biểu mẫu trên tên miền chưa từng thấy","request":{"scope":"eng02","url":"https://kiem-tra-tai-khoan.example/xac-minh","static_html":"\u003c!doctype html>\n\u003chtml>\u003cbody>\n\u003cform action=\"https://tiep-nhan.example/gui\" method=\"post\">\n  \u003cinput type=\"password\" name=\"demo\">\n\u003c/form>\n\u003cimg src=\"https://tai-nguyen.example/anh.png\" alt=\"Mẫu\">\n\u003c/body>\u003c/html>","phishing_mode":"B3"},"snapshot":{"analysis_id":"CASE-04","scope":"eng02","revision":2,"done":true,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"COMPLETED","reason":"URL và HTML tĩnh có dấu hiệu cần xác minh.","mode":"B3","priority":"HIGH","score_type":"suspicion_score","score":0.87,"threshold":0.65,"model_version":"fixture-web-06","audio":null,"forgery_category":null,"latency_ms":68,"warnings":[],"evidence":[{"evidence_id":"ev-web-form","source_id":"src-html","label":"Dòng HTML có trường mật khẩu","detail":"Trường mật khẩu thuộc biểu mẫu gửi sang miền khác.","loc":{"line":4}},{"evidence_id":"ev-web-url","source_id":"src-url","label":"URL trong lượt rà soát","detail":"URL được dùng làm ngữ cảnh cho HTML tĩnh trong ENG-02.","loc":{}}],"attributions":[{"attribution_id":"attr-web","evidence_ids":["ev-web-form"],"method":"SHAP","label":"Đặc trưng biểu mẫu","value_label":"Ví dụ +0,31","limitation":"Đóng góp minh họa phụ thuộc mô hình và đầu vào."}]},{"engine":"ENG-03","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[{"source_id":"src-url","kind":"URL","label":"URL hiện vật","content":"https://kiem-tra-tai-khoan.example/xac-minh"},{"source_id":"src-html","kind":"HTML","label":"Mã nguồn HTML tĩnh","content":"\u003c!doctype html>\n\u003chtml>\u003cbody>\n\u003cform action=\"https://tiep-nhan.example/gui\" method=\"post\">\n  \u003cinput type=\"password\" name=\"demo\">\n\u003c/form>\n\u003cimg src=\"https://tai-nguyen.example/anh.png\" alt=\"Mẫu\">\n\u003c/body>\u003c/html>"}],"triage":{"priority":"HIGH","summary":"Cần xác minh thông báo qua kênh chính thức.","evidence_ids":["ev-web-form","ev-web-url"]},"verification_actions":["Mở ứng dụng hoặc trang chính thức đã biết để kiểm tra thông báo."]},"evidence_level":"synthetic-ui-contract-fixture"},{"case_id":"CASE-05","title":"Video mất tiếng và nén mờ","snapshot":{"analysis_id":"CASE-05","scope":"eng03","revision":2,"done":true,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-03","status":"DEGRADED","reason":"Chỉ đánh giá phần hình.","mode":"VISUAL_ONLY","priority":"MEDIUM","score_type":"suspicion_score","score":0.62,"threshold":null,"model_version":"fixture-av-06","audio":"NOT_EVALUATED","forgery_category":null,"latency_ms":1120,"warnings":["Nén mờ làm giảm độ tin cậy của dấu hiệu thị giác."],"evidence":[{"evidence_id":"ev-silent","source_id":"src-media","label":"Mốc hình cần xem lại","detail":"Âm thanh chưa được đánh giá.","loc":{"start_sec":2.4,"end_sec":5.1,"stream":"VISUAL"}}],"attributions":[]}],"sources":[{"source_id":"src-media","kind":"MEDIA","label":"Video mẫu thiếu tiếng · 8 giây","content":null}],"triage":{"priority":"MEDIUM","summary":"Cần xem lại phần hình và xác minh bằng kênh độc lập.","evidence_ids":["ev-silent"]},"verification_actions":["Liên hệ lại qua số đã lưu để xác minh yêu cầu."]},"fixture_media":"video mẫu mất tiếng","early_snapshot":{"analysis_id":"CASE-05","scope":"eng03","revision":1,"done":false,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-03","status":"RUNNING","reason":"Đang xử lý hiện vật mẫu.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[],"triage":{"priority":"PENDING","summary":"Đang chờ kênh có kết quả hợp lệ.","evidence_ids":[]},"verification_actions":[]},"evidence_level":"synthetic-ui-contract-fixture","requires_external_fixture":true,"request_template":{"scope":"eng03"},"fixture_instruction":"Gắn tệp ảnh/video được cấp phép, có manifest và đúng tình huống; không dùng snapshot dựng sẵn làm kết quả mô hình."},{"case_id":"CASE-06","title":"Thông báo bảo trì lành tính","request":{"scope":"eng02","url":"https://ngan-hang-mau.example/bao-tri","static_html":"\u003chtml>\n\u003cbody>Thông báo bảo trì hệ thống.\u003c/body>\n\u003c/html>","phishing_mode":"B3"},"snapshot":{"analysis_id":"CASE-06","scope":"eng02","revision":2,"done":true,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"COMPLETED","reason":"HTML mẫu chứa thông báo bảo trì.","mode":"B3","priority":"LOW","score_type":"suspicion_score","score":0.16,"threshold":0.65,"model_version":"fixture-web-06","audio":null,"forgery_category":null,"latency_ms":68,"warnings":[],"evidence":[{"evidence_id":"ev-maintenance","source_id":"src-html","label":"Thông báo bảo trì","detail":"Văn bản bảo trì nằm ở dòng 2.","loc":{"line":2}}],"attributions":[]},{"engine":"ENG-03","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[{"source_id":"src-url","kind":"URL","label":"URL hiện vật","content":"https://ngan-hang-mau.example/bao-tri"},{"source_id":"src-html","kind":"HTML","label":"Mã nguồn HTML tĩnh","content":"\u003chtml>\n\u003cbody>Thông báo bảo trì hệ thống.\u003c/body>\n\u003c/html>"}],"triage":{"priority":"LOW","summary":"Ca đối chứng có mức ưu tiên thấp trên dữ liệu đã nạp.","evidence_ids":["ev-maintenance"]},"verification_actions":["Mở ứng dụng hoặc trang chính thức đã biết để kiểm tra thông báo."]},"evidence_level":"synthetic-ui-contract-fixture"},{"case_id":"CASE-07","title":"OCR đọc poster (ca bổ sung)","snapshot":{"analysis_id":"CASE-07","scope":"nckh","revision":2,"done":true,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"COMPLETED","reason":"Minh họa phân tích văn bản OCR đã xác nhận.","mode":"TEXT","priority":"HIGH","score_type":"calibrated_probability","score":0.81,"threshold":null,"model_version":"fixture-scam-06","audio":null,"forgery_category":null,"latency_ms":42,"warnings":[],"evidence":[{"evidence_id":"ev-ocr","source_id":"src-ocr","label":"Cam kết trong bản trích","detail":"Đối chiếu nội dung trích với poster gốc.","loc":{"start_char":0,"end_char":39}}],"attributions":[{"attribution_id":"attr-ocr","evidence_ids":["ev-ocr"],"method":"TF-IDF và mô hình tuyến tính","label":"Cụm cam kết trong bản trích","value_label":"Ví dụ +0,27","limitation":"Trích xuất và điểm số của ca này là dữ liệu mẫu."}]},{"engine":"ENG-02","status":"NOT_SUBMITTED","reason":"Chưa cung cấp hiện vật cho kênh này.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-03","status":"NOT_SUBMITTED","reason":"Chưa cung cấp hiện vật cho kênh này.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[{"source_id":"src-ocr","kind":"OCR_TEXT","label":"Bản trích poster đã rà soát","content":"Cam kết lợi nhuận cố định 18% mỗi tháng. Vui lòng chuyển tiền vào tài khoản cá nhân để giữ suất."}],"triage":{"priority":"HIGH","summary":"Bản trích đã rà soát có dấu hiệu cần đối chiếu.","evidence_ids":["ev-ocr"]},"verification_actions":["Đối chiếu thông tin tổ chức qua kênh chính thức trước khi chuyển tiền."]},"ocr_preview":"Cam kết lợi nhuận cố định 18% mỗi tháng. Vui lòng chuyển tiền vào tài khoản cá nhân để giữ suất.","ocr_result":{"status":"COMPLETED","text":"Cam kết lợi nhuận cố định 18% mỗi tháng. Vui lòng chuyển tiền vào tài khoản cá nhân để giữ suất.","urls":[],"ocr_confidence":0.93,"message":"Đã trích xuất văn bản từ ảnh poster qua PaddleOCR (ADP-03). Vui lòng rà soát trước khi gửi phân tích."},"evidence_level":"synthetic-ui-contract-fixture","requires_external_fixture":true,"request_template":{"scope":"nckh","text":"Cam kết lợi nhuận cố định 18% mỗi tháng. Vui lòng chuyển tiền vào tài khoản cá nhân để giữ suất."},"fixture_instruction":"Gắn tệp ảnh/video được cấp phép, có manifest và đúng tình huống; không dùng snapshot dựng sẵn làm kết quả mô hình."},{"case_id":"CASE-08","title":"Chạy baseline B0","request":{"scope":"eng02","url":"https://do-chieu.example/","phishing_mode":"B0"},"snapshot":{"analysis_id":"CASE-08","scope":"eng02","revision":2,"done":true,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"COMPLETED","reason":"Kết quả minh họa cho baseline B0.","mode":"B0","priority":"LOW","score_type":"suspicion_score","score":0.12,"threshold":0.65,"model_version":"fixture-web-b0-06","audio":null,"forgery_category":null,"latency_ms":9,"warnings":[],"evidence":[{"evidence_id":"ev-b0","source_id":"src-url","label":"URL baseline","detail":"Đầu vào của baseline B0.","loc":{}}],"attributions":[]},{"engine":"ENG-03","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[{"source_id":"src-url","kind":"URL","label":"URL hiện vật","content":"https://do-chieu.example/"}],"triage":{"priority":"LOW","summary":"Baseline mẫu dùng quy tắc trên URL.","evidence_ids":["ev-b0"]},"verification_actions":["Mở ứng dụng hoặc trang chính thức đã biết để kiểm tra thông báo."]},"evidence_level":"synthetic-ui-contract-fixture"},{"case_id":"CASE-09","title":"Video lỗi sau tiếp nhận","snapshot":{"analysis_id":"CASE-09","scope":"eng03","revision":2,"done":true,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-03","status":"ERROR","reason":"Không giải mã được hiện vật mẫu.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[{"source_id":"src-media","kind":"MEDIA","label":"Video mẫu lỗi","content":null}],"triage":{"priority":"INSUFFICIENT_EVIDENCE","summary":"Chưa có kênh đưa ra được đánh giá.","evidence_ids":[]},"verification_actions":["Cung cấp thêm hiện vật liên quan trước khi diễn giải kết quả."]},"fixture_media":"video mẫu lỗi","early_snapshot":{"analysis_id":"CASE-09","scope":"eng03","revision":1,"done":false,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-03","status":"RUNNING","reason":"Đang xử lý hiện vật mẫu.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[],"triage":{"priority":"PENDING","summary":"Đang chờ kênh có kết quả hợp lệ.","evidence_ids":[]},"verification_actions":["Cung cấp thêm hiện vật liên quan trước khi diễn giải kết quả."]},"evidence_level":"synthetic-ui-contract-fixture","requires_external_fixture":true,"request_template":{"scope":"eng03"},"fixture_instruction":"Gắn tệp ảnh/video được cấp phép, có manifest và đúng tình huống; không dùng snapshot dựng sẵn làm kết quả mô hình."},{"case_id":"CASE-10","title":"OCR ảnh mờ không đọc được chữ (UNAVAILABLE)","fixture_media":"ảnh chụp màn hình độ phân giải thấp / mờ nhòe không nhận diện được ký tự","ocr_result":{"status":"UNAVAILABLE","text":"","urls":[],"ocr_confidence":null,"message":"Không thể trích xuất văn bản rõ ràng từ ảnh do ảnh mờ hoặc thiếu độ tương phản. Hệ thống không tự suy diễn; vui lòng nhập văn bản thủ công hoặc tải ảnh rõ hơn."},"expected_behavior":"Giao diện hiển thị cảnh báo không trích xuất được chữ, giữ ô văn bản trống để người dùng tự nhập và không tự động gọi POST /api/v1/analyze.","evidence_level":"synthetic-ui-contract-fixture","requires_external_fixture":true,"request_template":{"scope":"nckh"},"fixture_instruction":"Gắn tệp ảnh/video được cấp phép, có manifest và đúng tình huống; không dùng snapshot dựng sẵn làm kết quả mô hình."},{"case_id":"CASE-11","title":"Video hỏng luồng hình, hạ cấp AUDIO_ONLY (ENG-03)","fixture_media":"video mẫu khung hình đen/hỏng giải mã nhưng còn luồng âm thanh 16kHz hợp lệ","early_snapshot":{"analysis_id":"CASE-11","scope":"eng03","revision":1,"done":false,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-03","status":"RUNNING","reason":"Đang tách luồng hình–tiếng và đánh giá trên Bulkhead Worker Pool.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[{"source_id":"src-media","kind":"MEDIA","label":"Video mẫu hỏng hình · 6 giây","content":null}],"triage":{"priority":"PENDING","summary":"Đang chờ ENG-03 hoàn thành phân tích video.","evidence_ids":[]},"verification_actions":[]},"snapshot":{"analysis_id":"CASE-11","scope":"eng03","revision":2,"done":true,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"OUT_OF_SCOPE","reason":"Kênh nằm ngoài phạm vi đã chọn.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-03","status":"DEGRADED","reason":"Không tách được khuôn mặt/khung hình hợp lệ; hệ thống hạ cấp chỉ đánh giá luồng âm thanh (AUDIO_ONLY).","mode":"AUDIO_ONLY","priority":"MEDIUM","score_type":"suspicion_score","score":0.64,"threshold":0.55,"model_version":"fixture-av-06","audio":"EVALUATED","forgery_category":null,"latency_ms":940,"warnings":["Không có luồng hình hợp lệ để đối chiếu đồng bộ khẩu hình; nhãn tổ hợp 4 nhóm (forgery_category) được đặt null."],"evidence":[{"evidence_id":"ev-audio-only","source_id":"src-media","label":"Mốc tiếng bất thường 1,2–3,8 giây","detail":"Phát hiện đoạn phổ âm thanh có dấu hiệu tổng hợp giọng nói cần đối chiếu độc lập.","loc":{"start_sec":1.2,"end_sec":3.8,"stream":"AUDIO"}}],"attributions":[{"attribution_id":"attr-audio-only","evidence_ids":["ev-audio-only"],"method":"Audio Spectrogram Saliency","label":"Vùng tần số cao 1,2–3,8 giây","value_label":"Mức chú ý mô phỏng +0,24","limitation":"Chỉ phản ánh vùng phổ âm thanh mô hình chú ý trong chế độ AUDIO_ONLY; không đánh giá được luồng hình."}]}],"sources":[{"source_id":"src-media","kind":"MEDIA","label":"Video mẫu hỏng hình · 6 giây","content":null}],"triage":{"priority":"MEDIUM","summary":"Đánh giá hạ cấp chỉ trên luồng âm thanh; cần xác minh người nói qua kênh liên lạc độc lập.","evidence_ids":["ev-audio-only"]},"verification_actions":["Gọi lại trực tiếp qua số điện thoại chính thức đã lưu trong danh bạ để xác nhận giọng nói.","Không thực hiện chuyển tiền hoặc cung cấp mã OTP chỉ dựa trên đoạn ghi âm/video."]},"evidence_level":"synthetic-ui-contract-fixture","requires_external_fixture":true,"request_template":{"scope":"eng03"},"fixture_instruction":"Gắn tệp ảnh/video được cấp phép, có manifest và đúng tình huống; không dùng snapshot dựng sẵn làm kết quả mô hình."},{"case_id":"CASE-12","title":"Kiểm thử âm tính hợp đồng API, ranh giới Scope & PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô) (422/413/404/503)","negative_api_checks":[{"subcase_id":"NEG-422-SCOPE-THAO-VIDEO","endpoint":"POST /api/v1/analyze","request":{"scope":"eng02","url":"https://kiem-tra-tai-khoan.example/xac-minh","video":{"mime_type":"video/mp4","data_base64":"AAAA"}},"expected_http_status":422,"expected_headers":{"Cache-Control":"no-store"},"expected_problem":{"code":"SCOPE_VIOLATION","message":"Scope eng02 chỉ chấp nhận url, static_html và phishing_mode; không cho phép gửi trường video.","detail":"Vi phạm ranh giới độc lập KLTN 2 (ENG-02)."}},{"subcase_id":"NEG-422-SCOPE-HIEU-HTML","endpoint":"POST /api/v1/analyze","request":{"scope":"eng01","text":"Cam kết lợi nhuận 20% mỗi tháng.","url":"https://kiem-tra.example","static_html":"\u003chtml>\u003cbody>Demo\u003c/body>\u003c/html>"},"expected_http_status":422,"expected_headers":{"Cache-Control":"no-store"},"expected_problem":{"code":"SCOPE_VIOLATION","message":"Scope eng01 chỉ chấp nhận text và url; không cho phép gửi static_html hoặc phishing_mode.","detail":"Vi phạm ranh giới độc lập KLTN 1 (ENG-01)."}},{"subcase_id":"NEG-413-VIDEO-OR-BODY","endpoint":"POST /api/v1/analyze","description":"POST /analyze: video sau giải mã >30 MiB hoặc HTTP body >48 MiB. Dùng fixture tạo trong môi trường kiểm thử, không nhúng dữ liệu quá lớn vào bộ hồ sơ.","expected_http_status":413,"expected_headers":{"Cache-Control":"no-store"},"expected_problem":{"code":"PAYLOAD_TOO_LARGE","message":"Dung lượng hiện vật vượt quá giới hạn cho phép (ảnh tối đa 5 MiB, video tối đa 30 MiB).","detail":null}},{"subcase_id":"NEG-404-EXPIRED-TTL","endpoint":"GET /api/v1/analyze/CASE-EXPIRED-01","description":"Polling mã lượt sau mốc expires_at (tối đa 10 phút trên PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô)) hoặc mã lượt không tồn tại.","expected_http_status":404,"expected_headers":{"Cache-Control":"no-store"},"expected_problem":{"code":"ANALYSIS_NOT_FOUND_OR_EXPIRED","message":"Mã lượt phân tích không tồn tại hoặc đã hết hạn lưu tạm (TTL ≤ 10 phút trên PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô)).","detail":null}},{"subcase_id":"NEG-503-BULKHEAD-BUSY","endpoint":"POST /api/v1/analyze","description":"Bulkhead Worker Pool cho kênh video nặng (ENG-03) đạt giới hạn hàng đợi đồng thời.","expected_http_status":503,"expected_headers":{"Cache-Control":"no-store"},"expected_problem":{"code":"SERVICE_BUSY","message":"Hàng đợi xử lý video (Bulkhead Worker Pool) đang quá tải; vui lòng thử lại sau.","detail":null}},{"subcase_id":"NEG-413-OCR-IMAGE","endpoint":"POST /api/v1/ocr","description":"Ảnh PNG/JPEG sau giải mã vượt 5 MiB; Scope nckh.","expected_http_status":413,"expected_headers":{"Cache-Control":"no-store"},"expected_problem":{"code":"PAYLOAD_TOO_LARGE","message":"Ảnh vượt quá 5 MiB.","detail":null}},{"subcase_id":"NEG-400-MALFORMED-JSON","endpoint":"POST /api/v1/analyze","raw_body":"{","description":"Body JSON không đóng ngoặc; Content-Type: application/json. Không có request JSON hợp lệ.","expected_http_status":400,"expected_headers":{"Cache-Control":"no-store"},"expected_problem":{"code":"INVALID_REQUEST","message":"Không đọc được JSON.","detail":null}}],"evidence_level":"synthetic-ui-contract-fixture"},{"case_id":"CASE-13","title":"Sổ bằng chứng triển khai và mẫu báo cáo G1–G5","registry_ref":"MFI_04_Architecture_v0.9.html#trang-thai","gate_ref":"MFI_02_PID_v0.9.docx","expected_behavior":"Phân biệt mã client, fixture, hợp đồng, P2 và chưa có minh chứng; không tự suy ra hoàn thành Gate."},{"case_id":"CASE-14","title":"Agent v0.9 kiểm chứng thích ứng khi chưa đủ ngữ cảnh","request":{"scope":"nckh","text":"Mời bạn tham gia buổi chia sẻ đầu tư."},"snapshot":{"analysis_id":"CASE-14","scope":"nckh","revision":2,"done":true,"expires_at":"2099-01-01T00:00:00Z","channels":[{"engine":"ENG-01","status":"ABSTAINED","reason":"Văn bản thiếu bối cảnh để áp dụng mô hình.","mode":"TEXT","priority":null,"score_type":null,"score":null,"threshold":null,"model_version":"fixture-scam-06","audio":null,"forgery_category":null,"latency_ms":18,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-02","status":"NOT_SUBMITTED","reason":"Chưa nạp hiện vật cho kênh NCKH.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]},{"engine":"ENG-03","status":"NOT_SUBMITTED","reason":"Chưa nạp hiện vật cho kênh NCKH.","mode":null,"priority":null,"score_type":null,"score":null,"threshold":null,"model_version":null,"audio":null,"forgery_category":null,"latency_ms":null,"warnings":[],"evidence":[],"attributions":[]}],"sources":[{"source_id":"src-text","kind":"TEXT","label":"Lời mời","content":"Mời tham dự hội thảo về kiến thức quản trị danh mục."}],"triage":{"priority":"INSUFFICIENT_EVIDENCE","summary":"Chưa đủ căn cứ để đưa ra đánh giá.","evidence_ids":[]},"verification_actions":["Cung cấp thêm hiện vật liên quan trước khi diễn giải kết quả."]},"context_review_example":{"analysis_id":"CASE-14","policy_version":"context-actions-0.7","observations":[{"observation_id":"obs-1","source_id":"src-text","question_id":"Q_PRIVATE_GUARANTEE","answer":"YES","provenance":"user_reported","verification_status":"UNVERIFIED","observed_at":"2026-12-05T00:00:00Z"}],"ranked_action_ids":["VERIFY_SENDER","GET_CONTEXT"],"core_scores_unchanged":true,"ranked_context_alert_ids":["Q_PRIVATE_GUARANTEE"]},"expected_behavior":"Hai câu hỏi tối đa; không sửa điểm hoặc nâng lời khai thành bằng chứng."},{"case_id":"CASE-15","title":"KN-First v0.9 ngân sách LLM, idempotency và fallback","policy_ref":"MFI_04_Architecture_v0.9.html#danh-muc-loi","expected_behavior":"Diễn tập tối đa một lần thử theo phiên; thực tế 0 provider call trong prototype. Draft ID lạ/timeout/call trùng -> template tĩnh."},{"case_id":"CASE-16","title":"Provenance và URL trùng giữa chat, OCR","request":{"scope":"nckh","text":"Nội dung đã rà soát.","url":"https://example.test/path?a=1#section","source_provenance":{"text":["raw_text","ocr_extracted"],"url":["pasted_url","ocr_extracted"]}},"expected_behavior":"Một Source URL với hợp origin; core chỉ nhận text/url. https khác http, query/path/fragment khác nhau không tự gộp."},{"case_id":"CASE-17","title":"Feedback được cách ly, duyệt release và rollback","feedback_example":{"schema_version":"0.9.0","analysis_id":"CASE-14","feedback_type":"SUSPECTED_FALSE_POSITIVE","model_versions":[],"reference_release_id":null,"consent_to_export":true,"review_status":"QUARANTINED_UNREVIEWED"},"expected_behavior":"Chưa có sự đồng ý thì không xuất. Có đồng ý chỉ xuất metadata; chưa phải nhãn huấn luyện. Release thật cần người duyệt và checksum."},{"case_id":"CASE-18","title":"Giao thức H1: định vị bằng chứng và chống báo nhầm","expected_behavior":"Sau quyết định chính mới mở neutral viewer giống nhau cho A/B; không chấm khả năng click vào UI mà điều kiện A không có. Phân tầng benign/scam/bất định và preregister chỉ số phụ."}],"release_status":"draft-for-G0-review","features":[{"id":"CF01","title":"Scope và góc nhìn","priority":"P0","owner":"ENG02 (API), ENG03 (UI)","acceptance":["AT01","AT02","AT03","AT23","AT25"]},{"id":"CF02","title":"Phân tích đầu tư và đánh giá hiệu chỉnh","priority":"P0","owner":"ENG01","acceptance":["AT04","AT05","AT06"]},{"id":"CF03","title":"URL/HTML tĩnh B0/B1/B3","priority":"P0","owner":"ENG02","acceptance":["AT07","AT08","AT09","AT10"]},{"id":"CF04","title":"Hạ cấp B3 → B1","priority":"P0","owner":"ENG02","acceptance":["AT11","AT12"]},{"id":"CF05","title":"Video hình–tiếng và giới hạn Grad-CAM","priority":"P0","owner":"ENG03","acceptance":["AT13","AT14","AT15"]},{"id":"CF06","title":"Video thiếu tiếng, hỏng hình, nén và tệp hỏng","priority":"P0","owner":"ENG03","acceptance":["AT16","AT17","AT22"]},{"id":"CF07","title":"Giải thích và liên kết bằng chứng cho H1","priority":"P0/P1","owner":"ENG03; ENG01 duyệt H1","acceptance":["AT18","AT30"]},{"id":"CF08","title":"OCR được rà soát trước phân tích","priority":"P1","owner":"ENG01; ENG02 phối hợp URL","acceptance":["AT19","AT21","AT28"]},{"id":"CF09","title":"Snapshot, ưu tiên tổng hợp và vòng đời lượt","priority":"P0/P1","owner":"ENG02","acceptance":["AT20","AT24"]},{"id":"CF10","title":"Chỉ báo hành vi và xuất hồ sơ mở rộng","priority":"P2","owner":"Chưa triển khai trong bản hợp nhất","acceptance":[]},{"id":"CF11","title":"Kiểm chứng thích ứng: FactObservation và ưu tiên việc xác minh","priority":"P2","owner":"ENG01; ENG03 (đề xuất)","acceptance":["AT26"]},{"id":"CF12","title":"Lời khuyên theo template và ngân sách LLM","priority":"P2","owner":"ENG02; ENG03 (đề xuất)","acceptance":["AT27"]},{"id":"CF13","title":"Feedback opt-in và release tham chiếu được duyệt","priority":"P2","owner":"ENG01; giảng viên duyệt (đề xuất)","acceptance":["AT29"]}],"requirements":{"CF07_P0":"Xem thử A/B với cùng kết quả, trạng thái và lựa chọn xác minh; B có bằng chứng hai tầng và liên kết tối thiểu. P1 hoàn thiện đối chiếu hai chiều khi có neo hợp lệ.","CF09_P0":"Snapshot/polling, revision, TTL, tổng hợp đúng và không tính trùng nguồn cho các Scope được triển khai. P1 hoàn thiện tích hợp đồng thời đủ ba lõi; không trì hoãn an toàn dữ liệu sang P1.","H1":"Bộ chọn A/B chỉ để diễn tập. Thu dữ liệu thật theo giao thức đã được duyệt, khóa điều kiện bằng quy trình nghiên cứu ngoài Workbench; không coi thao tác đổi A/B là kết quả nghiên cứu.","implementation_status":"Mỗi module có mức bằng chứng, proposed_owner tách verified_contributors; không khẳng định hoàn thành mô hình hoặc Gate khi thiếu chứng cứ.","provenance":"Metadata source_provenance ở envelope NCKH và Source; DirectScam/Phishing/Deepfake contracts giữ nguyên. Dedup theo source_id bảo thủ.","H1_secondary":"ELA dùng neutral viewer giống nhau sau quyết định chính; specificity benign và sensitivity scam báo cáo riêng cùng balanced accuracy. Không thay chỉ số chính hoặc gộp ca bất định vào benign."}};
    'use strict';

    const { modules: M, views: V } = JSON.parse(document.querySelector('#data').textContent);
    const $ = id => document.getElementById(id);
    let current = 'c4_context';
    let selected = 'sys_mfi';
    let zoom = 1;
    const ns = 'http://www.w3.org/2000/svg';

    const tabNames = {
      c4_context: '00 · Ngữ cảnh (C4 Level 1)',
      c4_runtime: '01 · Runtime & Điều phối NCKH (C4-L2)',
      c4_patterns: '02 · Orchestrator & Design Patterns',
      c4_engines: '03 · 3 Lõi KLTN & Hạ cấp (C4-L3)',
      c4_offline: '04 · Dữ liệu & Model Registry (Offline)',
      c4_p2: '05 · P2 và Feedback/Release'
    };

    const esc = s => String(s).replace(/[&<>"']/g, c => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    }[c]));

    const elem = (tag, attrs = {}, text) => {
      const a = document.createElementNS(ns, tag);
      Object.entries(attrs).forEach(([k, v]) => a.setAttribute(k, v));
      if (text != null) a.textContent = text;
      return a;
    };

    function wrap(str, max) {
      const rows = [''];
      for (const w of str.split(' ')) {
        const i = rows.length - 1;
        if (rows[i] && (rows[i] + ' ' + w).length > max) rows.push(w);
        else rows[i] += (rows[i] ? ' ' : '') + w;
      }
      return rows;
    }

    function autoPoints(a, b) {
      const [_, x, y, w, h] = a;
      const [__, xx, yy, ww, hh] = b;
      const ac = [x + w / 2, y + h / 2];
      const bc = [xx + ww / 2, yy + hh / 2];
      const dx = bc[0] - ac[0];
      const dy = bc[1] - ac[1];
      if (Math.abs(dx) > Math.abs(dy)) {
        const s = [dx > 0 ? x + w : x, ac[1]];
        const t = [dx > 0 ? xx : xx + ww, bc[1]];
        const m = (s[0] + t[0]) / 2;
        return [s, [m, s[1]], [m, t[1]], t];
      }
      const s = [ac[0], dy > 0 ? y + h : y];
      const t = [bc[0], dy > 0 ? yy : yy + hh];
      const m = (s[1] + t[1]) / 2;
      return [s, [s[0], m], [t[0], m], t];
    }

    function labelPoint(p) {
      let best = 0;
      let pt = p[0];
      for (let i = 1; i < p.length; i++) {
        const len = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
        if (len > best) {
          best = len;
          pt = [(p[i][0] + p[i - 1][0]) / 2, (p[i][1] + p[i - 1][1]) / 2];
        }
      }
      return pt;
    }

    function draw() {
      const v = V[current];
      const svg = $('graph');
      svg.replaceChildren();
      svg.setAttribute('viewBox', `0 0 ${v.w} ${v.h}`);
      $('view-title').textContent = v.title;
      $('view-desc').textContent = v.desc;

      const defs = elem('defs');
      for (const [id, color] of Object.entries({
        normal: '#8195af',
        nckh: '#7654ba',
        safe: '#16745a'
      })) {
        const marker = elem('marker', {
          id: 'arrow-' + id,
          viewBox: '0 0 10 10',
          refX: 9,
          refY: 5,
          markerWidth: 6,
          markerHeight: 6,
          orient: 'auto-start-reverse'
        });
        marker.append(elem('path', { d: 'M 0 0 L 10 5 L 0 10 z', fill: color }));
        defs.append(marker);
      }
      svg.append(defs);

      // Swimlanes
      for (const [x, y, w, h, title, kind] of v.lanes) {
        const palette = {
          kltn: ['#f4f8ff', '#d9e6f7', '#1667c9'],
          nckh: ['#faf7ff', '#e4daf3', '#7654ba'],
          safe: ['#f3faf7', '#cde7dc', '#16745a'],
          actor: ['#fff9f3', '#f1dfce', '#a76632']
        }[kind];
        svg.append(elem('rect', {
          x, y, width: w, height: h, rx: 14,
          fill: palette[0], stroke: palette[1]
        }));
        svg.append(elem('text', {
          x: x + 16, y: y + 23, fill: palette[2],
          'font-size': 11, 'font-weight': 750, 'letter-spacing': 1.05
        }, title));
      }

      const map = Object.fromEntries(v.nodes.map(n => [n[0], n]));

      // Edges
      for (const e of v.edges) {
        const p = e.pts || autoPoints(map[e.a], map[e.b]);
        const color = e.kind === 'safe' ? '#16745a' : e.kind === 'normal' ? '#8195af' : '#7654ba';
        svg.append(elem('polyline', {
          points: p.map(a => a.join(',')).join(' '),
          fill: 'none',
          stroke: color,
          'stroke-width': 1.75,
          'stroke-linejoin': 'round',
          'stroke-dasharray': e.kind === 'normal' ? 'none' : '5 4',
          'marker-end': 'url(#arrow-' + e.kind + ')'
        }));
        if (e.label) {
          let [x, y] = labelPoint(p);
          const half = Math.min(110, e.label.length * 2.8 + 4);
          x = Math.max(half + 4, Math.min(v.w - half - 4, x));
          svg.append(elem('text', {
            x, y: y - 5, 'text-anchor': 'middle', class: 'edge-label'
          }, e.label));
        }
      }

      // Nodes
      for (const [id, x, y, w, h] of v.nodes) {
        const m = M[id];
        const g = elem('g', {
          class: `graph-node ${m.status} ${id === selected ? 'selected' : ''}`,
          role: 'button',
          tabindex: 0,
          'aria-label': m.title + ' – xem đặc tả chi tiết',
          'aria-pressed': String(id === selected),
          'data-id': id
        });
        g.append(elem('title', {}, m.title + ' — ' + m.role));
        g.append(elem('rect', { class: 'node-bg', x, y, width: w, height: h, rx: 9, 'stroke-dasharray': m.implementation.state==='TARGET_NOT_COMMITTED'?'6 4':'none' }));
        g.append(elem('rect', { class: 'accent', x: x + 9, y: y + 11, width: 4, height: 16, rx: 2 }));
        g.append(elem('text', { class: 'openmark', x: x + w - 12, y: y + 17, 'text-anchor': 'end' }, '↗'));

        const lines = wrap(m.title, Math.floor((w - 36) / 7.1)).slice(0, 2);
        lines.forEach((l, i) => g.append(elem('text', {
          class: 'node-label', x: x + 19, y: y + 21 + i * 15
        }, l)));

        const sub = wrap(m.sub, Math.floor((w - 28) / 5.7)).slice(0, 2);
        sub.forEach((l, i) => g.append(elem('text', {
          class: 'node-sub', x: x + 19, y: y + 25 + lines.length * 14 + i * 12
        }, l)));

        // Render Sync / Async / Pattern execution pill badge if present
        if (m.badge) {
          const isPurple = m.badge.startsWith('ASYNC') || m.badge.includes('ORC-01');
          const pillW = m.badge.length * 6.2 + 14;
          const pillX = x + 19;
          const pillY = y - 17;
          g.append(elem('rect', {
            x: pillX, y: pillY, width: pillW, height: 17, rx: 4,
            fill: isPurple ? '#f2edf9' : '#e4f3ec',
            stroke: isPurple ? '#d7c8f0' : '#bce0d0',
            'stroke-width': 0.9
          }));
          g.append(elem('text', {
            x: pillX + 7, y: pillY + 11.5,
            fill: isPurple ? '#7654ba' : '#16745a',
            'font-size': 9.2, 'font-weight': 750, 'letter-spacing': 0.3
          }, m.badge));
        }

        g.addEventListener('click', () => choose(id, true));
        g.addEventListener('keydown', ev => {
          if (ev.key === 'Enter' || ev.key === ' ') {
            ev.preventDefault();
            choose(id, true);
          }
        });
        svg.append(g);
      }
      applyZoom();
    }

    function section(title, arr, steps = false) {
      return `<div class="section"><h3>${esc(title)}</h3><${steps ? 'ol' : 'ul'} class="${steps ? 'steps' : ''}">${arr.map(x => `<li>${esc(x)}</li>`).join('')}</${steps ? 'ol' : 'ul'}></div>`;
    }

    function details() {
      const m = M[selected];
      const badgeLabel = m.status === 'kltn'
        ? 'LÕI KLTN — PHẠM VI THEO ĐỀ CƯƠNG'
        : m.status === 'nckh'
          ? 'MỞ RỘNG & ĐIỀU PHỐI NCKH'
          : m.status === 'actor'
            ? 'TÁC NHÂN / NGƯỜI DÙNG HỆ THỐNG'
            : 'DESIGN PATTERN, AN TOÀN & REGISTRY';

      const execBadge = m.badge
        ? ` <span class="status ${(m.badge.startsWith('ASYNC') || m.badge.includes('ORC-01')) ? 'nckh' : 'safe'}" style="margin-left:4px">${esc(m.badge)}</span>`
        : '';

      $('detail').innerHTML = `
        <div class="detailtop">
          <span class="status ${m.status}">${badgeLabel}</span>${execBadge}
          <h2>${esc(m.title)}</h2>
          <p class="sub">${esc(m.sub)}</p>
          <p style="font-size:12.8px;margin-top:9px">${esc(m.role)}</p>
        </div>
        <div class="detailbody">
          ${section('00 / Mức bằng chứng thực tế', [m.implementation.label, 'Đầu mối đề xuất: '+m.implementation.proposed_owner, 'Người thực hiện đã xác nhận: '+(m.implementation.verified_contributors.join(', ')||'Chưa có minh chứng ghi công.'), ...m.implementation.evidence.map(e=>e.artifact+' — '+e.scope), 'Cần bổ sung: '+m.implementation.next_evidence_required])}
          ${section('01 / Đầu vào (Inputs)', m.inputs)}
          ${section('02 / Logic xử lý chi tiết', m.steps, true)}
          ${section('03 / Đầu ra & JSON Contract', m.outputs)}
          ${section('04 / Ràng buộc, Design Pattern & Fallback', m.guards)}
          <div class="section">
            <h3>05 / Module liên quan</h3>
            <div class="rel">
              ${m.links.map(id => `<button data-link="${id}">${esc(M[id].title)} ↗</button>`).join('')}
            </div>
          </div>
          <div class="section">
            <h3>06 / Căn cứ & Tài liệu đối chiếu</h3>
            <p class="small">${esc(m.ref)}</p>
          </div>
        </div>
      `;
      $('detail').scrollTop = 0;
      document.querySelectorAll('[data-link]').forEach(b => b.addEventListener('click', () => navigate(b.dataset.link)));
    }

    function choose(id, fromGraph = false) {
      selected = id;
      document.querySelectorAll('.graph-node').forEach(g => {
        const sel = g.dataset.id === id;
        g.classList.toggle('selected', sel);
        g.setAttribute('aria-pressed', String(sel));
      });
      details();
      if (fromGraph && window.innerWidth <= 1050) {
        $('detail').scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    }

    function setView(id, sel) {
      current = id;
      selected = sel || V[id].default;
      zoom = 1;
      document.querySelectorAll('.tab').forEach(b => b.setAttribute('aria-selected', String(b.dataset.view === id)));
      draw();
      details();
      $('graphwrap').scrollTo(0, 0);
    }

    function navigate(id) {
      if (V[current].nodes.some(n => n[0] === id)) {
        choose(id);
      } else {
        const key = Object.keys(V).find(k => V[k].nodes.some(n => n[0] === id));
        if (key) setView(key, id);
        else choose(id);
      }
      if (window.innerWidth <= 1050) {
        $('detail').scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    }

    tabNames.c4_evidence='06 · T-shaped & bằng chứng mục tiêu';
    // Build tabs
    for (const [id, name] of Object.entries(tabNames)) {
      const b = document.createElement('button');
      b.className = 'tab';
      b.dataset.view = id;
      b.setAttribute('role', 'tab');
      b.setAttribute('aria-selected', String(id === current));
      b.textContent = name;
      b.onclick = () => setView(id);
      $('tabs').append(b);
    }

    // Zoom controls
    function applyZoom() {
      $('graph').style.width = (zoom * 100) + '%';
      $('graph').style.minWidth = Math.round(720 * zoom) + 'px';
      $('zoom').textContent = Math.round(zoom * 100) + '%';
    }
    $('plus').onclick = () => { zoom = Math.min(2, zoom + 0.2); applyZoom(); };
    $('minus').onclick = () => { zoom = Math.max(0.6, zoom - 0.2); applyZoom(); };
    $('fit').onclick = () => { zoom = 1; applyZoom(); $('graphwrap').scrollTo(0, 0); };
    $('print').onclick = () => window.print();

    // Search
    function norm(x) {
      return x.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');
    }
    $('search').addEventListener('input', () => {
      const q = norm($('search').value.trim());
      const r = $('results');
      r.replaceChildren();
      if (!q) {
        r.classList.add('hidden');
        return;
      }
      const hits = Object.keys(M).filter(k => norm(k + ' ' + M[k].title + ' ' + M[k].sub + ' ' + M[k].role).includes(q));
      for (const id of hits) {
        const b = document.createElement('button');
        b.className = 'result';
        b.textContent = M[id].title + ' (' + M[id].sub + ')';
        b.onclick = () => {
          navigate(id);
          r.classList.add('hidden');
          $('search').value = '';
        };
        r.append(b);
      }
      if (!hits.length) {
        const p = document.createElement('div');
        p.className = 'result';
        p.textContent = 'Không tìm thấy module hoặc design pattern phù hợp';
        r.append(p);
      }
      r.classList.remove('hidden');
    });
    document.addEventListener('click', e => {
      if (!e.target.closest('.search')) $('results').classList.add('hidden');
    });
    $('search').addEventListener('keydown', e => {
      if (e.key === 'Escape') $('results').classList.add('hidden');
      if (e.key === 'Enter') $('results').querySelector('button')?.click();
    });

    // Interactive Decision Walkthrough Simulator
    function simulation() {
      const fixture=CATALOG.cases.find(c=>c.case_id===$('sim-case').value);
      const snap=fixture.snapshot;
      if(snap)Contract.assertSnapshot(snap);
      const rows=[['client','Chọn '+fixture.case_id+': '+fixture.title+' (fixture, không chạy mô hình).']];
      if(fixture.ocr_result)rows.push(['adp_ocr','OCR '+fixture.ocr_result.status+': rà soát trước phân tích; không tự gửi khi không đọc được.']);
      if(snap){
        rows.push(['api','POST /api/v1/analyze → 202, snapshot đầy đủ; GET theo revision khi done=false. Scope='+snap.scope+'.']);
        for(const channel of snap.channels)rows.push([{'ENG-01':'eng_hieu','ENG-02':'eng_thao','ENG-03':'eng_hung'}[channel.engine],channel.engine+' — '+channel.status+'; mode='+(channel.mode||'null')+'; score_type='+(channel.score_type||'null')+'; score='+(channel.score??'null')+'. '+channel.reason]);
        rows.push(['orch','Chỉ tổng hợp ưu tiên và khử trùng nguồn; chưa liên kết ngữ nghĩa hoặc xác minh thực thể.']);
        rows.push(['pat_triage','Ưu tiên '+snap.triage.priority+'; không cộng điểm và không tính trùng source_id.']);
        rows.push(['xai','P0 có giải thích/liên kết tối thiểu cho H1; P1 đối chiếu hai chiều nâng cao.']);
      }
      for(const test of fixture.negative_api_checks||[])rows.push(['api',test.endpoint+' → '+test.expected_http_status+'; no-store. Đây là kỳ vọng kiểm thử, chưa gửi request.']);
      rows.push(['out','API thật giữ RAM <=10 phút; mô phỏng dùng fixture tĩnh.']);
      $('trace-metrics').textContent=fixture.case_id+' · '+(snap?'Scope '+snap.scope+' · '+snap.triage.priority:'Ca kế hoạch/OCR/lỗi, không có snapshot thành công');
      $('trace').innerHTML=rows.map(([id,text],i)=>'<div class="trace-step"><b>'+String(i+1).padStart(2,'0')+'</b><div><button data-trace="'+id+'">'+esc(M[id].title)+' ↗</button><div>'+esc(text)+'</div></div></div>').join('');
      document.querySelectorAll('[data-trace]').forEach(b=>b.onclick=()=>{navigate(b.dataset.trace);$('detail').scrollIntoView({block:'start'});});
    }
    $('sim-case').addEventListener('change',simulation);
    setView('c4_context');
    simulation();
```

## embedded-openapi (application/json)


```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "MFI-01 — Rà soát rủi ro lừa đảo đa phương thức",
    "version": "0.9.0",
    "description": "Bản hợp nhất v0.9 để rà soát G0. Hợp đồng đề xuất; không phải backend hay kết quả thực nghiệm. Client tích hợp dự kiến dùng AnalysisSnapshot; prototype giao diện hiện tại chỉ mô phỏng cục bộ, không kết nối API. Xem đặc tả MFI-03 và bộ nghiệm thu cùng phiên bản. Contract kế thừa v0.7 bổ sung provenance; v0.9 giữ contract phân tích hiện có và bổ sung contract Agent/KN-First. Provenance ở envelope NCKH; ba hợp đồng lõi độc lập giữ nguyên. Agent V2/KN-First là contract thiết kế cam kết v0.9 với /verify/start, /verify/answer, /explanations; chưa có minh chứng backend nghiệm thu. CaseFeedback opt-in vẫn là đề xuất P2. Các schema không được tham chiếu bởi paths không phải API đã mở."
  },
  "servers": [
    {
      "url": "http://127.0.0.1:8000",
      "description": "Local loopback sandbox (single-worker in-memory PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô))"
    }
  ],
  "tags": [
    {
      "name": "Workbench",
      "description": "Luồng điều phối đa kênh và phân quyền Scope (POST 202 + GET polling theo analysis_id)."
    },
    {
      "name": "OCR (NCKH Only)",
      "description": "Cầu nối PaddleOCR (ADP-03) trích xuất văn bản và URL từ ảnh chụp màn hình/poster để người dùng rà soát trước khi phân tích."
    },
    {
      "name": "KLTN Independent",
      "description": "Ba endpoint chạy độc lập giữ nguyên ranh giới, thang đo và mô hình lõi của 03 Khóa luận tốt nghiệp."
    }
  ],
  "paths": {
    "/api/v1/ocr": {
      "post": {
        "tags": [
          "OCR (NCKH Only)"
        ],
        "operationId": "extractOcr",
        "summary": "Trích xuất văn bản & URL từ ảnh để người dùng rà soát trong Scope nckh (ADP-03 / CF08)",
        "description": "Chỉ khả dụng trong phạm vi NCKH. Kết quả trích xuất được trả về Workbench để người dùng xác nhận/chỉnh sửa trước khi gọi /api/v1/analyze. Ảnh mờ không đọc được chữ trả status=UNAVAILABLE và không tự suy diễn.",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/OcrRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Bản trích xuất để người dùng rà soát hoặc trạng thái không trích xuất được nội dung văn bản từ ảnh.",
            "headers": {
              "Cache-Control": {
                "schema": {
                  "type": "string",
                  "const": "no-store"
                },
                "description": "Không cache dữ liệu lượt hoặc lỗi."
              }
            },
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/OcrResult"
                }
              }
            }
          },
          "400": {
            "description": "JSON hoặc multipart không đọc được.",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/Problem"
                }
              }
            },
            "headers": {
              "Cache-Control": {
                "schema": {
                  "type": "string",
                  "const": "no-store"
                }
              }
            }
          },
          "413": {
            "$ref": "#/components/responses/PayloadTooLarge413"
          },
          "422": {
            "$ref": "#/components/responses/UnprocessableEntity422"
          },
          "503": {
            "$ref": "#/components/responses/ServiceUnavailable503"
          }
        }
      }
    },
    "/api/v1/analyze": {
      "post": {
        "tags": [
          "Workbench"
        ],
        "operationId": "createAnalysis",
        "summary": "Tạo lượt phân tích theo Scope (Hybrid Sync Fast-Path + Async Bulkhead Worker)",
        "description": "Xác thực Scope-Driven Strategy tại cổng tiếp nhận. Các kênh nhẹ (ENG-01, ENG-02) có thể trả ngay kết quả sớm trong snapshot 202; kênh video nặng (ENG-03) chạy nền trên Bulkhead Worker Pool và được cập nhật dần qua GET /api/v1/analyze/{analysis_id}.",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/AnalysisRequest"
              }
            }
          }
        },
        "responses": {
          "202": {
            "description": "Đã tiếp nhận lượt phân tích. Snapshot ban đầu có thể chứa kết quả Pha 1 (Sync Fast-Path).",
            "headers": {
              "Cache-Control": {
                "schema": {
                  "type": "string",
                  "const": "no-store"
                },
                "description": "Không cache dữ liệu lượt hoặc lỗi."
              },
              "Location": {
                "$ref": "#/components/headers/AnalysisLocation"
              },
              "Retry-After": {
                "$ref": "#/components/headers/PollRetryAfter"
              }
            },
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/AnalysisSnapshot"
                }
              }
            }
          },
          "400": {
            "description": "JSON hoặc multipart không đọc được.",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/Problem"
                }
              }
            },
            "headers": {
              "Cache-Control": {
                "schema": {
                  "type": "string",
                  "const": "no-store"
                }
              }
            }
          },
          "413": {
            "$ref": "#/components/responses/PayloadTooLarge413"
          },
          "422": {
            "$ref": "#/components/responses/UnprocessableEntity422"
          },
          "503": {
            "$ref": "#/components/responses/ServiceUnavailable503"
          }
        }
      }
    },
    "/api/v1/analyze/{analysis_id}": {
      "get": {
        "tags": [
          "Workbench"
        ],
        "operationId": "getAnalysis",
        "summary": "Lấy snapshot hiện tại theo mã lượt phân tích",
        "description": "Workbench polling định kỳ (mặc định mỗi 1 giây) theo revision và dừng khi done=true hoặc lượt hết hạn TTL trên PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô) (tối đa 10 phút theo expires_at).",
        "parameters": [
          {
            "name": "analysis_id",
            "in": "path",
            "required": true,
            "description": "Mã định danh lượt phân tích tạm thời trên PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô).",
            "schema": {
              "type": "string",
              "pattern": "^[A-Za-z0-9_-]{1,80}$"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Snapshot hiện tại của lượt phân tích. Dừng polling khi done=true.",
            "headers": {
              "Cache-Control": {
                "schema": {
                  "type": "string",
                  "const": "no-store"
                },
                "description": "Không cache dữ liệu lượt hoặc lỗi."
              }
            },
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/AnalysisSnapshot"
                }
              }
            }
          },
          "404": {
            "$ref": "#/components/responses/NotFound404"
          },
          "503": {
            "$ref": "#/components/responses/ServiceUnavailable503"
          }
        }
      }
    },
    "/api/v1/scam/analyze": {
      "post": {
        "tags": [
          "KLTN Independent"
        ],
        "operationId": "analyzeScam",
        "summary": "Phân tích độc lập KLTN 1 — Investment Scam (ENG-01 · ENG01)",
        "description": "Vận hành độc lập qua ADP-01 (tự xử lý văn bản và đặc trưng URL cơ bản khi scope=eng01, không phụ thuộc ADP-02). Xuất xác suất đã hiệu chỉnh (calibrated_probability) hoặc ABSTAINED với score=null.",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/DirectScamRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Kết quả kênh ENG-01.",
            "headers": {
              "Cache-Control": {
                "schema": {
                  "type": "string",
                  "const": "no-store"
                },
                "description": "Không cache dữ liệu lượt hoặc lỗi."
              }
            },
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/AnalysisChannel"
                }
              }
            }
          },
          "400": {
            "description": "JSON hoặc multipart không đọc được.",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/Problem"
                }
              }
            },
            "headers": {
              "Cache-Control": {
                "schema": {
                  "type": "string",
                  "const": "no-store"
                }
              }
            }
          },
          "413": {
            "$ref": "#/components/responses/PayloadTooLarge413"
          },
          "422": {
            "$ref": "#/components/responses/UnprocessableEntity422"
          },
          "503": {
            "$ref": "#/components/responses/ServiceUnavailable503"
          }
        }
      }
    },
    "/api/v1/phishing/analyze": {
      "post": {
        "tags": [
          "KLTN Independent"
        ],
        "operationId": "analyzePhishing",
        "summary": "Phân tích độc lập KLTN 2 — Phishing Web Tĩnh (ENG-02 · ENG02)",
        "description": "Phân tích URL và HTML tĩnh trong Zero-Trust Sandbox DOM (BeautifulSoup/lxml + nh3, không mở URL sống, không chạy JS). Hỗ trợ chế độ B0/B1/B3 và tự động hạ cấp an toàn B3 → B1 (status=DEGRADED) khi thiếu/lỗi HTML.",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/DirectPhishingRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Kết quả kênh ENG-02.",
            "headers": {
              "Cache-Control": {
                "schema": {
                  "type": "string",
                  "const": "no-store"
                },
                "description": "Không cache dữ liệu lượt hoặc lỗi."
              }
            },
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/AnalysisChannel"
                }
              }
            }
          },
          "400": {
            "description": "JSON hoặc multipart không đọc được.",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/Problem"
                }
              }
            },
            "headers": {
              "Cache-Control": {
                "schema": {
                  "type": "string",
                  "const": "no-store"
                }
              }
            }
          },
          "413": {
            "$ref": "#/components/responses/PayloadTooLarge413"
          },
          "422": {
            "$ref": "#/components/responses/UnprocessableEntity422"
          },
          "503": {
            "$ref": "#/components/responses/ServiceUnavailable503"
          }
        }
      }
    },
    "/api/v1/deepfake/analyze": {
      "post": {
        "tags": [
          "KLTN Independent"
        ],
        "operationId": "analyzeDeepfake",
        "summary": "Phân tích độc lập KLTN 3 — Deepfake Hình–Tiếng (ENG-03 · ENG03)",
        "description": "Nhận tệp video ngắn qua multipart/form-data. Hỗ trợ AUDIO_VISUAL (4 nhóm FakeAVCeleb), tự động hạ cấp VISUAL_ONLY (audio=NOT_EVALUATED, forgery_category=null) khi mất luồng tiếng và gắn cảnh báo nén mờ nếu chất lượng thấp.",
        "requestBody": {
          "required": true,
          "content": {
            "multipart/form-data": {
              "schema": {
                "$ref": "#/components/schemas/DirectDeepfakeRequest"
              },
              "encoding": {
                "video": {
                  "contentType": "video/mp4, video/quicktime"
                }
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Kết quả kênh ENG-03.",
            "headers": {
              "Cache-Control": {
                "schema": {
                  "type": "string",
                  "const": "no-store"
                },
                "description": "Không cache dữ liệu lượt hoặc lỗi."
              }
            },
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/AnalysisChannel"
                }
              }
            }
          },
          "400": {
            "description": "JSON hoặc multipart không đọc được.",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/Problem"
                }
              }
            },
            "headers": {
              "Cache-Control": {
                "schema": {
                  "type": "string",
                  "const": "no-store"
                }
              }
            }
          },
          "413": {
            "$ref": "#/components/responses/PayloadTooLarge413"
          },
          "422": {
            "$ref": "#/components/responses/UnprocessableEntity422"
          },
          "503": {
            "$ref": "#/components/responses/ServiceUnavailable503"
          }
        }
      }
    },
    "/api/v1/verify/start": {
      "post": {
        "operationId": "startUnifiedVerification",
        "summary": "Mở phiên Agent V2 tập trung",
        "description": "Chỉ Scope nckh. Đọc candidate_questions từ các Engine, namespace theo engine_id + ctx_rule_id, khử trùng theo fact/question_id đã duyệt. Chọn tối đa 3 câu; EARLY_STOP nếu không có câu phù hợp. Không gọi LLM. Cùng idempotency_key và payload trả cùng phiên; key trùng payload khác trả 409.",
        "x-maturity": "COMMITTED_V09",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "additionalProperties": false,
                "properties": {
                  "analysis_id": {
                    "type": "string",
                    "minLength": 1
                  },
                  "idempotency_key": {
                    "type": "string",
                    "minLength": 1
                  }
                },
                "required": [
                  "analysis_id",
                  "idempotency_key"
                ]
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Kết quả contract thiết kế v0.9; cần kiểm thử backend trước nghiệm thu.",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/VerificationSession"
                }
              }
            }
          },
          "404": {
            "description": "Không tồn tại hoặc hết TTL."
          },
          "409": {
            "description": "Revision cũ hoặc yêu cầu trùng khác payload."
          },
          "422": {
            "description": "Sai Scope, câu hỏi, câu trả lời hoặc nội dung."
          },
          "503": {
            "description": "Dịch vụ chưa sẵn sàng."
          }
        }
      }
    },
    "/api/v1/verify/answer": {
      "post": {
        "operationId": "answerUnifiedVerification",
        "summary": "Ghi nhận trả lời và cập nhật P2 Shadow",
        "description": "Server xác thực analysis/session/source/question và revision; tối đa 3 câu khác nhau, không cộng lại đáp án lặp. Map fact về đúng từng Engine; dùng luật/trọng số versioned của Engine để tính min(1,max(P1,P1+sum_delta)). Không ghi đè P1; không gọi LLM. ABSTAINED không có điểm giữ P2=null/không thêm vào p2_shadow_by_engine; chỉ bổ sung hướng dẫn.",
        "x-maturity": "COMMITTED_V09",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "additionalProperties": false,
                "properties": {
                  "analysis_id": {
                    "type": "string",
                    "minLength": 1
                  },
                  "idempotency_key": {
                    "type": "string",
                    "minLength": 1
                  },
                  "session_id": {
                    "type": "string"
                  },
                  "expected_revision": {
                    "type": "integer",
                    "minimum": 1
                  },
                  "observation": {
                    "$ref": "#/components/schemas/FactObservation"
                  }
                },
                "required": [
                  "analysis_id",
                  "idempotency_key",
                  "session_id",
                  "expected_revision",
                  "observation"
                ]
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Kết quả contract thiết kế v0.9; cần kiểm thử backend trước nghiệm thu.",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/VerificationSession"
                }
              }
            }
          },
          "404": {
            "description": "Không tồn tại hoặc hết TTL."
          },
          "409": {
            "description": "Revision cũ hoặc yêu cầu trùng khác payload."
          },
          "422": {
            "description": "Sai Scope, câu hỏi, câu trả lời hoặc nội dung."
          },
          "503": {
            "description": "Dịch vụ chưa sẵn sàng."
          }
        }
      }
    },
    "/api/v1/explanations": {
      "post": {
        "operationId": "buildGroundedExplanation",
        "summary": "KN-First và giải thích liên kênh ORC-02",
        "description": "Chỉ Scope nckh và bằng chứng hợp lệ. KN HIT dùng mẫu đã duyệt (0 LLM); MISS đặt chỗ ngân sách nguyên tử tối đa 1 lần thử/analysis_id, tính cả lỗi/timeout/hủy; không retry ngầm. Engine luôn include_explanation=false. Validate schema/whitelist/evidence_ids; lỗi dùng template fallback. Revision đổi sau khi dùng ngân sách thì fallback. Chỉ ghi candidate đã khử PII ở PENDING_REVIEW; duyệt/publish/rollback ngoại tuyến có người duyệt, không tự học. Các phản hồi Cache-Control:no-store; quyền đọc gắn phiên; không mở provider ngoài mạng mặc định.",
        "x-maturity": "COMMITTED_V09",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "additionalProperties": false,
                "properties": {
                  "analysis_id": {
                    "type": "string",
                    "minLength": 1
                  },
                  "idempotency_key": {
                    "type": "string",
                    "minLength": 1
                  },
                  "expected_revision": {
                    "type": "integer",
                    "minimum": 1
                  }
                },
                "required": [
                  "analysis_id",
                  "idempotency_key",
                  "expected_revision"
                ]
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Kết quả contract thiết kế v0.9; cần kiểm thử backend trước nghiệm thu.",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/GroundedExplanation"
                }
              }
            }
          },
          "404": {
            "description": "Không tồn tại hoặc hết TTL."
          },
          "409": {
            "description": "Revision cũ hoặc yêu cầu trùng khác payload."
          },
          "422": {
            "description": "Sai Scope, câu hỏi, câu trả lời hoặc nội dung."
          },
          "503": {
            "description": "Dịch vụ chưa sẵn sàng."
          }
        }
      }
    }
  },
  "components": {
    "headers": {
      "NoStoreCacheControl": {
        "description": "Không lưu phản hồi chứa hiện vật/kết quả rà soát vào bất kỳ bộ nhớ đệm nào.",
        "schema": {
          "type": "string",
          "const": "no-store"
        }
      },
      "AnalysisLocation": {
        "description": "Đường dẫn polling snapshot theo mã lượt vừa tạo.",
        "schema": {
          "type": "string",
          "pattern": "^/api/v1/analyze/[A-Za-z0-9_-]{1,80}$"
        }
      },
      "PollRetryAfter": {
        "description": "Chu kỳ gợi ý (giây) cho Workbench polling GET /api/v1/analyze/{analysis_id}.",
        "schema": {
          "type": "integer",
          "minimum": 1,
          "default": 1
        }
      }
    },
    "responses": {
      "BadRequest400": {
        "description": "Cú pháp yêu cầu hoặc JSON không hợp lệ.",
        "headers": {
          "Cache-Control": {
            "$ref": "#/components/headers/NoStoreCacheControl"
          }
        },
        "content": {
          "application/json": {
            "schema": {
              "$ref": "#/components/schemas/Problem"
            }
          }
        }
      },
      "NotFound404": {
        "description": "Mã lượt phân tích không tồn tại, đã hết hạn TTL (≤ 10 phút trên PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô)) hoặc không tìm thấy trong phiên worker hiện tại.",
        "headers": {
          "Cache-Control": {
            "$ref": "#/components/headers/NoStoreCacheControl"
          }
        },
        "content": {
          "application/json": {
            "schema": {
              "$ref": "#/components/schemas/Problem"
            }
          }
        }
      },
      "PayloadTooLarge413": {
        "description": "Dung lượng dữ liệu hoặc tệp đính kèm vượt giới hạn cho phép.",
        "headers": {
          "Cache-Control": {
            "$ref": "#/components/headers/NoStoreCacheControl"
          }
        },
        "content": {
          "application/json": {
            "schema": {
              "$ref": "#/components/schemas/Problem"
            }
          }
        }
      },
      "UnprocessableEntity422": {
        "description": "Đầu vào vi phạm ranh giới Scope, thiếu trường bắt buộc hoặc định dạng tệp/URL không hợp lệ.",
        "headers": {
          "Cache-Control": {
            "$ref": "#/components/headers/NoStoreCacheControl"
          }
        },
        "content": {
          "application/json": {
            "schema": {
              "$ref": "#/components/schemas/Problem"
            }
          }
        }
      },
      "ServiceUnavailable503": {
        "description": "Dịch vụ hoặc Bulkhead Worker Pool tạm thời quá tải/không sẵn sàng.",
        "headers": {
          "Cache-Control": {
            "$ref": "#/components/headers/NoStoreCacheControl"
          }
        },
        "content": {
          "application/json": {
            "schema": {
              "$ref": "#/components/schemas/Problem"
            }
          }
        }
      }
    },
    "schemas": {
      "ImageInput": {
        "type": "object",
        "additionalProperties": false,
        "description": "Tệp ảnh PNG/JPEG mã hóa Base64, tối đa 5 MiB sau giải mã (tối đa 6,990,508 ký tự Base64).",
        "properties": {
          "mime_type": {
            "enum": [
              "image/png",
              "image/jpeg"
            ]
          },
          "data_base64": {
            "type": "string",
            "minLength": 4,
            "maxLength": 6990508,
            "contentEncoding": "base64"
          }
        },
        "required": [
          "mime_type",
          "data_base64"
        ]
      },
      "VideoInput": {
        "type": "object",
        "additionalProperties": false,
        "description": "Tệp video MP4/MOV mã hóa Base64, tối đa 30 MiB sau giải mã (tối đa 41,943,040 ký tự Base64) và thời lượng tối đa 30 giây.",
        "properties": {
          "mime_type": {
            "enum": [
              "video/mp4",
              "video/quicktime"
            ]
          },
          "data_base64": {
            "type": "string",
            "minLength": 4,
            "maxLength": 41943040,
            "contentEncoding": "base64"
          }
        },
        "required": [
          "mime_type",
          "data_base64"
        ]
      },
      "MediaInput": {
        "description": "Lược đồ hợp nhất phương tiện Base64 (tương thích ngược với v0.9; khuyến nghị dùng ImageInput/VideoInput cụ thể theo ngữ cảnh).",
        "oneOf": [
          {
            "$ref": "#/components/schemas/ImageInput"
          },
          {
            "$ref": "#/components/schemas/VideoInput"
          }
        ]
      },
      "OcrRequest": {
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "scope": {
            "const": "nckh",
            "description": "Tùy chọn xác nhận phạm vi; nếu truyền bắt buộc phải là nckh."
          },
          "image": {
            "$ref": "#/components/schemas/ImageInput"
          }
        },
        "required": [
          "image"
        ]
      },
      "OcrResult": {
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "status": {
            "enum": [
              "COMPLETED",
              "UNAVAILABLE"
            ]
          },
          "text": {
            "type": "string",
            "maxLength": 12000
          },
          "urls": {
            "type": "array",
            "items": {
              "type": "string",
              "pattern": "^https?://",
              "maxLength": 2048
            }
          },
          "ocr_confidence": {
            "description": "Độ tin cậy trích xuất trung bình của PaddleOCR (nếu có).",
            "anyOf": [
              {
                "type": "number",
                "minimum": 0,
                "maximum": 1
              },
              {
                "type": "null"
              }
            ]
          },
          "message": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          }
        },
        "required": [
          "status",
          "text",
          "urls",
          "message"
        ],
        "allOf": [
          {
            "if": {
              "properties": {
                "status": {
                  "const": "UNAVAILABLE"
                }
              }
            },
            "then": {
              "properties": {
                "text": {
                  "const": ""
                },
                "urls": {
                  "maxItems": 0
                }
              }
            }
          }
        ]
      },
      "AnalysisRequest": {
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "scope": {
            "enum": [
              "nckh",
              "eng01",
              "eng02",
              "eng03"
            ],
            "description": "Chế độ phạm vi thực thi: nckh (đa kênh hợp nhất) hoặc eng01/eng02/eng03 (cô lập đúng 1 KLTN)."
          },
          "text": {
            "type": "string",
            "minLength": 1,
            "maxLength": 12000,
            "pattern": "\\S"
          },
          "url": {
            "type": "string",
            "pattern": "^https?://",
            "maxLength": 2048
          },
          "static_html": {
            "type": "string",
            "maxLength": 250000,
            "description": "Bản sao mã nguồn HTML tĩnh chỉ đọc (không tải tài nguyên ngoài). Nếu bỏ trống hoặc rỗng khi phishing_mode=B3, ENG-02 tự hạ cấp an toàn về B1 (status=DEGRADED)."
          },
          "phishing_mode": {
            "enum": [
              "B0",
              "B1",
              "B3"
            ]
          },
          "video": {
            "$ref": "#/components/schemas/VideoInput"
          },
          "source_provenance": {
            "type": "object",
            "additionalProperties": false,
            "minProperties": 1,
            "properties": {
              "text": {
                "$ref": "#/components/schemas/SourceProvenance"
              },
              "url": {
                "$ref": "#/components/schemas/SourceProvenance"
              },
              "static_html": {
                "$ref": "#/components/schemas/SourceProvenance"
              },
              "video": {
                "$ref": "#/components/schemas/SourceProvenance"
              }
            },
            "description": "Metadata NCKH tùy chọn. Không gửi vào DirectScamRequest/DirectPhishingRequest hoặc vector đặc trưng mô hình. Key chỉ được xuất hiện khi có trường hiện vật tương ứng; server kiểm tra ở tầng ứng dụng."
          }
        },
        "required": [
          "scope"
        ],
        "allOf": [
          {
            "anyOf": [
              {
                "required": [
                  "text"
                ]
              },
              {
                "required": [
                  "url"
                ]
              },
              {
                "required": [
                  "video"
                ]
              }
            ]
          },
          {
            "if": {
              "anyOf": [
                {
                  "required": [
                    "static_html"
                  ]
                },
                {
                  "required": [
                    "phishing_mode"
                  ]
                }
              ]
            },
            "then": {
              "required": [
                "url"
              ]
            }
          },
          {
            "if": {
              "properties": {
                "scope": {
                  "const": "eng01"
                }
              }
            },
            "then": {
              "anyOf": [
                {
                  "required": [
                    "text"
                  ]
                },
                {
                  "required": [
                    "url"
                  ]
                }
              ],
              "not": {
                "anyOf": [
                  {
                    "required": [
                      "static_html"
                    ]
                  },
                  {
                    "required": [
                      "phishing_mode"
                    ]
                  },
                  {
                    "required": [
                      "video"
                    ]
                  }
                ]
              }
            }
          },
          {
            "if": {
              "properties": {
                "scope": {
                  "const": "eng02"
                }
              }
            },
            "then": {
              "required": [
                "url"
              ],
              "not": {
                "anyOf": [
                  {
                    "required": [
                      "text"
                    ]
                  },
                  {
                    "required": [
                      "video"
                    ]
                  }
                ]
              }
            }
          },
          {
            "if": {
              "properties": {
                "scope": {
                  "const": "eng03"
                }
              }
            },
            "then": {
              "required": [
                "video"
              ],
              "not": {
                "anyOf": [
                  {
                    "required": [
                      "text"
                    ]
                  },
                  {
                    "required": [
                      "url"
                    ]
                  },
                  {
                    "required": [
                      "static_html"
                    ]
                  },
                  {
                    "required": [
                      "phishing_mode"
                    ]
                  }
                ]
              }
            }
          },
          {
            "if": {
              "required": [
                "source_provenance"
              ]
            },
            "then": {
              "properties": {
                "scope": {
                  "const": "nckh"
                }
              }
            }
          }
        ]
      },
      "Source": {
        "type": "object",
        "additionalProperties": false,
        "description": "Nguồn hiện vật thô dùng làm neo liên kết source_id cho XAI Tầng 1. HTML tĩnh bắt buộc đã được làm sạch (nh3) và hiển thị plain text escape chỉ đọc.",
        "properties": {
          "source_id": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "kind": {
            "enum": [
              "TEXT",
              "URL",
              "HTML",
              "MEDIA",
              "OCR_TEXT"
            ]
          },
          "label": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "content": {
            "anyOf": [
              {
                "type": "string",
                "maxLength": 250000
              },
              {
                "type": "null"
              }
            ]
          },
          "source_provenance": {
            "$ref": "#/components/schemas/SourceProvenance"
          }
        },
        "required": [
          "source_id",
          "kind",
          "label",
          "content"
        ]
      },
      "Evidence": {
        "type": "object",
        "additionalProperties": false,
        "description": "XAI Tầng 1 — Bằng chứng quan sát trực tiếp trong dữ liệu đầu vào, gắn chặt với source_id và vị trí định vị loc.",
        "properties": {
          "evidence_id": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "source_id": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "label": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "detail": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "loc": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
              "line": {
                "type": "integer",
                "minimum": 1
              },
              "start_char": {
                "type": "integer",
                "minimum": 0
              },
              "end_char": {
                "type": "integer",
                "minimum": 1
              },
              "start_sec": {
                "type": "number",
                "minimum": 0
              },
              "end_sec": {
                "type": "number",
                "exclusiveMinimum": 0
              },
              "stream": {
                "enum": [
                  "VISUAL",
                  "AUDIO"
                ]
              }
            },
            "dependentRequired": {
              "start_char": [
                "end_char"
              ],
              "end_char": [
                "start_char"
              ],
              "start_sec": [
                "end_sec"
              ],
              "end_sec": [
                "start_sec"
              ]
            }
          }
        },
        "required": [
          "evidence_id",
          "source_id",
          "label",
          "detail",
          "loc"
        ]
      },
      "Attribution": {
        "type": "object",
        "additionalProperties": false,
        "description": "XAI Tầng 2 — Đóng góp đặc trưng/vùng chú ý từ mô hình (TF-IDF weights, SHAP, Grad-CAM), liên kết hai chiều về Tầng 1 qua evidence_ids và luôn kèm giới hạn kỹ thuật (limitation).",
        "properties": {
          "attribution_id": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "evidence_ids": {
            "type": "array",
            "items": {
              "type": "string",
              "minLength": 1,
              "maxLength": 1000
            }
          },
          "method": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "label": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "value_label": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "limitation": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          }
        },
        "required": [
          "attribution_id",
          "evidence_ids",
          "method",
          "label",
          "value_label",
          "limitation"
        ]
      },
      "AnalysisChannel": {
        "type": "object",
        "additionalProperties": false,
        "description": "Một kênh. Chỉ COMPLETED/DEGRADED có score và priority. Mọi trạng thái khác, kể cả ABSTAINED: score_type/score/priority/threshold/audio/forgery_category = null, evidence/attributions = [].",
        "properties": {
          "engine": {
            "enum": [
              "ENG-01",
              "ENG-02",
              "ENG-03"
            ]
          },
          "status": {
            "enum": [
              "NOT_SUBMITTED",
              "QUEUED",
              "RUNNING",
              "COMPLETED",
              "DEGRADED",
              "ABSTAINED",
              "UNAVAILABLE",
              "ERROR",
              "OUT_OF_SCOPE"
            ]
          },
          "mode": {
            "anyOf": [
              {
                "enum": [
                  "B0",
                  "B1",
                  "B3",
                  "TEXT",
                  "URL_CONTEXT",
                  "AUDIO_VISUAL",
                  "VISUAL_ONLY",
                  "AUDIO_ONLY"
                ]
              },
              {
                "type": "null"
              }
            ]
          },
          "priority": {
            "anyOf": [
              {
                "enum": [
                  "LOW",
                  "MEDIUM",
                  "HIGH"
                ]
              },
              {
                "type": "null"
              }
            ]
          },
          "score_type": {
            "anyOf": [
              {
                "enum": [
                  "calibrated_probability",
                  "suspicion_score"
                ]
              },
              {
                "type": "null"
              }
            ]
          },
          "score": {
            "anyOf": [
              {
                "type": "number",
                "minimum": 0,
                "maximum": 1
              },
              {
                "type": "null"
              }
            ]
          },
          "threshold": {
            "anyOf": [
              {
                "type": "number",
                "minimum": 0,
                "maximum": 1
              },
              {
                "type": "null"
              }
            ]
          },
          "model_version": {
            "anyOf": [
              {
                "type": "string",
                "minLength": 1,
                "maxLength": 1000
              },
              {
                "type": "null"
              }
            ]
          },
          "audio": {
            "anyOf": [
              {
                "enum": [
                  "EVALUATED",
                  "NOT_EVALUATED"
                ]
              },
              {
                "type": "null"
              }
            ]
          },
          "forgery_category": {
            "anyOf": [
              {
                "enum": [
                  "REAL_VIDEO_REAL_AUDIO",
                  "FAKE_VIDEO_REAL_AUDIO",
                  "REAL_VIDEO_FAKE_AUDIO",
                  "FAKE_VIDEO_FAKE_AUDIO"
                ]
              },
              {
                "type": "null"
              }
            ]
          },
          "latency_ms": {
            "anyOf": [
              {
                "type": "integer",
                "minimum": 0
              },
              {
                "type": "null"
              }
            ]
          },
          "reason": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "warnings": {
            "type": "array",
            "items": {
              "type": "string",
              "minLength": 1,
              "maxLength": 1000
            }
          },
          "evidence": {
            "type": "array",
            "items": {
              "$ref": "#/components/schemas/Evidence"
            }
          },
          "attributions": {
            "type": "array",
            "items": {
              "$ref": "#/components/schemas/Attribution"
            }
          }
        },
        "required": [
          "engine",
          "status",
          "mode",
          "priority",
          "score_type",
          "score",
          "threshold",
          "model_version",
          "audio",
          "forgery_category",
          "latency_ms",
          "reason",
          "warnings",
          "evidence",
          "attributions"
        ],
        "allOf": [
          {
            "if": {
              "properties": {
                "status": {
                  "enum": [
                    "NOT_SUBMITTED",
                    "QUEUED",
                    "RUNNING",
                    "UNAVAILABLE",
                    "ERROR",
                    "OUT_OF_SCOPE",
                    "ABSTAINED"
                  ]
                }
              }
            },
            "then": {
              "properties": {
                "priority": {
                  "type": "null"
                },
                "score": {
                  "type": "null"
                },
                "score_type": {
                  "type": "null"
                },
                "threshold": {
                  "type": "null"
                },
                "forgery_category": {
                  "type": "null"
                },
                "audio": {
                  "type": "null"
                },
                "evidence": {
                  "maxItems": 0
                },
                "attributions": {
                  "maxItems": 0
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "engine": {
                  "const": "ENG-01"
                }
              }
            },
            "then": {
              "properties": {
                "mode": {
                  "anyOf": [
                    {
                      "enum": [
                        "TEXT",
                        "URL_CONTEXT"
                      ]
                    },
                    {
                      "type": "null"
                    }
                  ]
                },
                "audio": {
                  "type": "null"
                },
                "forgery_category": {
                  "type": "null"
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "engine": {
                  "const": "ENG-02"
                }
              }
            },
            "then": {
              "properties": {
                "mode": {
                  "anyOf": [
                    {
                      "enum": [
                        "B0",
                        "B1",
                        "B3"
                      ]
                    },
                    {
                      "type": "null"
                    }
                  ]
                },
                "audio": {
                  "type": "null"
                },
                "forgery_category": {
                  "type": "null"
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "engine": {
                  "const": "ENG-03"
                }
              }
            },
            "then": {
              "properties": {
                "mode": {
                  "anyOf": [
                    {
                      "enum": [
                        "AUDIO_VISUAL",
                        "VISUAL_ONLY",
                        "AUDIO_ONLY"
                      ]
                    },
                    {
                      "type": "null"
                    }
                  ]
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "mode": {
                  "const": "VISUAL_ONLY"
                }
              }
            },
            "then": {
              "properties": {
                "engine": {
                  "const": "ENG-03"
                },
                "audio": {
                  "const": "NOT_EVALUATED"
                },
                "forgery_category": {
                  "type": "null"
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "mode": {
                  "const": "AUDIO_ONLY"
                }
              }
            },
            "then": {
              "properties": {
                "engine": {
                  "const": "ENG-03"
                },
                "audio": {
                  "const": "EVALUATED"
                },
                "forgery_category": {
                  "type": "null"
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "forgery_category": {
                  "type": "string"
                }
              }
            },
            "then": {
              "properties": {
                "engine": {
                  "const": "ENG-03"
                },
                "mode": {
                  "const": "AUDIO_VISUAL"
                },
                "audio": {
                  "const": "EVALUATED"
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "score_type": {
                  "const": "calibrated_probability"
                }
              }
            },
            "then": {
              "properties": {
                "engine": {
                  "const": "ENG-01"
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "score_type": {
                  "const": "calibrated_probability"
                },
                "status": {
                  "enum": [
                    "COMPLETED",
                    "DEGRADED",
                    "ABSTAINED"
                  ]
                }
              }
            },
            "then": {
              "properties": {
                "score": {
                  "type": "number",
                  "minimum": 0,
                  "maximum": 1
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "score_type": {
                  "const": "suspicion_score"
                }
              }
            },
            "then": {
              "properties": {
                "engine": {
                  "enum": [
                    "ENG-02",
                    "ENG-03"
                  ]
                },
                "status": {
                  "enum": [
                    "COMPLETED",
                    "DEGRADED"
                  ]
                },
                "score": {
                  "type": "number",
                  "minimum": 0,
                  "maximum": 1
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "score_type": {
                  "type": "null"
                }
              }
            },
            "then": {
              "properties": {
                "score": {
                  "type": "null"
                },
                "threshold": {
                  "type": "null"
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "engine": {
                  "const": "ENG-01"
                },
                "status": {
                  "enum": [
                    "COMPLETED",
                    "DEGRADED"
                  ]
                }
              }
            },
            "then": {
              "properties": {
                "mode": {
                  "enum": [
                    "TEXT",
                    "URL_CONTEXT"
                  ]
                },
                "score_type": {
                  "const": "calibrated_probability"
                },
                "score": {
                  "type": "number",
                  "minimum": 0,
                  "maximum": 1
                },
                "priority": {
                  "enum": [
                    "LOW",
                    "MEDIUM",
                    "HIGH"
                  ]
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "engine": {
                  "const": "ENG-02"
                },
                "status": {
                  "enum": [
                    "COMPLETED",
                    "DEGRADED"
                  ]
                }
              }
            },
            "then": {
              "properties": {
                "mode": {
                  "enum": [
                    "B0",
                    "B1",
                    "B3"
                  ]
                },
                "score_type": {
                  "const": "suspicion_score"
                },
                "score": {
                  "type": "number",
                  "minimum": 0,
                  "maximum": 1
                },
                "priority": {
                  "enum": [
                    "LOW",
                    "MEDIUM",
                    "HIGH"
                  ]
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "engine": {
                  "const": "ENG-03"
                },
                "status": {
                  "enum": [
                    "COMPLETED",
                    "DEGRADED"
                  ]
                }
              }
            },
            "then": {
              "properties": {
                "mode": {
                  "enum": [
                    "AUDIO_VISUAL",
                    "VISUAL_ONLY",
                    "AUDIO_ONLY"
                  ]
                },
                "score_type": {
                  "const": "suspicion_score"
                },
                "score": {
                  "type": "number",
                  "minimum": 0,
                  "maximum": 1
                },
                "priority": {
                  "enum": [
                    "LOW",
                    "MEDIUM",
                    "HIGH"
                  ]
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "mode": {
                  "const": "AUDIO_VISUAL"
                }
              }
            },
            "then": {
              "properties": {
                "audio": {
                  "const": "EVALUATED"
                }
              }
            }
          }
        ]
      },
      "AnalysisSnapshot": {
        "type": "object",
        "additionalProperties": false,
        "description": "Snapshot nguyên khối. Có đúng ba engine duy nhất. Tham chiếu source/evidence/attribution phải tồn tại; triage lấy mức cao nhất, khử trùng theo source_id. Các quy tắc tham chiếu và TTL được kiểm tra ở tầng ứng dụng.",
        "properties": {
          "analysis_id": {
            "type": "string",
            "pattern": "^[A-Za-z0-9_-]{1,80}$"
          },
          "scope": {
            "enum": [
              "nckh",
              "eng01",
              "eng02",
              "eng03"
            ]
          },
          "revision": {
            "type": "integer",
            "minimum": 0
          },
          "done": {
            "type": "boolean"
          },
          "expires_at": {
            "type": "string",
            "format": "date-time",
            "description": "Thời điểm hết hạn của snapshot trên PostgreSQL 15+ (Metadata/KN) + Ephemeral TTL (Media thô) (tối đa 10 phút từ lúc khởi tạo; sau mốc này GET trả 404)."
          },
          "channels": {
            "type": "array",
            "items": {
              "$ref": "#/components/schemas/AnalysisChannel"
            },
            "minItems": 3,
            "maxItems": 3,
            "allOf": [
              {
                "contains": {
                  "properties": {
                    "engine": {
                      "const": "ENG-01"
                    }
                  },
                  "required": [
                    "engine"
                  ]
                }
              },
              {
                "contains": {
                  "properties": {
                    "engine": {
                      "const": "ENG-02"
                    }
                  },
                  "required": [
                    "engine"
                  ]
                }
              },
              {
                "contains": {
                  "properties": {
                    "engine": {
                      "const": "ENG-03"
                    }
                  },
                  "required": [
                    "engine"
                  ]
                }
              }
            ]
          },
          "sources": {
            "type": "array",
            "items": {
              "$ref": "#/components/schemas/Source"
            }
          },
          "triage": {
            "type": "object",
            "additionalProperties": false,
            "description": "Kết quả tổng hợp mức ưu tiên rà soát theo Non-Intrusive Triage Matrix (không cộng trung bình điểm).",
            "properties": {
              "priority": {
                "enum": [
                  "PENDING",
                  "INSUFFICIENT_EVIDENCE",
                  "LOW",
                  "MEDIUM",
                  "HIGH"
                ]
              },
              "summary": {
                "type": "string",
                "minLength": 1,
                "maxLength": 1000
              },
              "evidence_ids": {
                "type": "array",
                "items": {
                  "type": "string",
                  "minLength": 1,
                  "maxLength": 1000
                }
              }
            },
            "required": [
              "priority",
              "summary",
              "evidence_ids"
            ]
          },
          "verification_actions": {
            "type": "array",
            "description": "Danh sách khuyến nghị xác minh độc lập qua kênh chính thức (UBCKNN, ứng dụng ngân hàng, gọi số danh bạ).",
            "items": {
              "type": "string",
              "minLength": 1,
              "maxLength": 1000
            }
          }
        },
        "required": [
          "analysis_id",
          "scope",
          "revision",
          "done",
          "expires_at",
          "channels",
          "sources",
          "triage",
          "verification_actions"
        ],
        "allOf": [
          {
            "if": {
              "properties": {
                "done": {
                  "const": true
                }
              }
            },
            "then": {
              "properties": {
                "channels": {
                  "items": {
                    "properties": {
                      "status": {
                        "not": {
                          "enum": [
                            "QUEUED",
                            "RUNNING"
                          ]
                        }
                      }
                    }
                  }
                },
                "triage": {
                  "properties": {
                    "priority": {
                      "not": {
                        "const": "PENDING"
                      }
                    }
                  }
                }
              }
            }
          }
        ]
      },
      "Problem": {
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "code": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000,
            "examples": [
              "INVALID_JSON",
              "PAYLOAD_TOO_LARGE",
              "SCOPE_VIOLATION",
              "VALIDATION_ERROR",
              "ANALYSIS_NOT_FOUND_OR_EXPIRED",
              "SERVICE_BUSY"
            ]
          },
          "message": {
            "type": "string",
            "minLength": 1,
            "maxLength": 1000
          },
          "detail": {
            "anyOf": [
              {
                "type": "string",
                "minLength": 1,
                "maxLength": 1000
              },
              {
                "type": "null"
              }
            ]
          }
        },
        "required": [
          "code",
          "message"
        ]
      },
      "DirectScamRequest": {
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "scope": {
            "enum": [
              "eng01",
              "nckh"
            ]
          },
          "text": {
            "type": "string",
            "minLength": 1,
            "maxLength": 12000,
            "pattern": "\\S"
          },
          "url": {
            "type": "string",
            "pattern": "^https?://",
            "maxLength": 2048
          }
        },
        "required": [
          "scope"
        ],
        "anyOf": [
          {
            "required": [
              "text"
            ]
          },
          {
            "required": [
              "url"
            ]
          }
        ]
      },
      "DirectPhishingRequest": {
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "scope": {
            "enum": [
              "eng02",
              "nckh"
            ]
          },
          "url": {
            "type": "string",
            "pattern": "^https?://",
            "maxLength": 2048
          },
          "static_html": {
            "type": "string",
            "maxLength": 250000
          },
          "phishing_mode": {
            "enum": [
              "B0",
              "B1",
              "B3"
            ]
          }
        },
        "required": [
          "scope",
          "url"
        ]
      },
      "DirectDeepfakeRequest": {
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "scope": {
            "enum": [
              "eng03",
              "nckh"
            ]
          },
          "video": {
            "type": "string",
            "format": "binary",
            "description": "MP4/MOV tối đa 30 MiB và 30 giây."
          }
        },
        "required": [
          "scope",
          "video"
        ]
      },
      "SourceProvenance": {
        "type": "array",
        "items": {
          "enum": [
            "raw_text",
            "pasted_url",
            "static_html",
            "uploaded_video",
            "ocr_extracted",
            "user_edited_ocr"
          ]
        },
        "minItems": 1,
        "uniqueItems": true,
        "description": "Nguồn do adapter/client khai báo, không phải xác minh danh tính hay độ đúng. Source dùng hợp các origin cho cùng source_id."
      },
      "FactObservation": {
        "type": "object",
        "additionalProperties": false,
        "x-maturity": "COMMITTED_V09",
        "description": "Lời khai user_reported/UNVERIFIED trong Agent tập trung v0.9; không thay đổi P1. Contract thiết kế, backend chưa nghiệm thu.",
        "properties": {
          "observation_id": {
            "type": "string",
            "minLength": 1
          },
          "source_id": {
            "type": "string",
            "minLength": 1
          },
          "question_id": {
            "type": "string",
            "minLength": 1,
            "description": "ID đã duyệt trong question_bank, được server đối chiếu với phiên."
          },
          "answer": {
            "enum": [
              "YES",
              "NO",
              "UNKNOWN",
              "SKIPPED"
            ]
          },
          "provenance": {
            "const": "user_reported"
          },
          "verification_status": {
            "const": "UNVERIFIED"
          },
          "observed_at": {
            "type": "string",
            "format": "date-time"
          }
        },
        "required": [
          "observation_id",
          "source_id",
          "question_id",
          "answer",
          "provenance",
          "verification_status",
          "observed_at"
        ]
      },
      "ContextReview": {
        "type": "object",
        "additionalProperties": false,
        "x-maturity": "COMMITTED_V09",
        "properties": {
          "analysis_id": {
            "type": "string"
          },
          "policy_version": {
            "const": "context-actions-0.9"
          },
          "observations": {
            "type": "array",
            "items": {
              "$ref": "#/components/schemas/FactObservation"
            },
            "maxItems": 3
          },
          "ranked_action_ids": {
            "type": "array",
            "items": {
              "enum": [
                "VERIFY_SENDER",
                "VERIFY_APP_SOURCE",
                "GET_CONTEXT"
              ]
            },
            "uniqueItems": true
          },
          "core_scores_unchanged": {
            "const": true
          },
          "ranked_context_alert_ids": {
            "type": "array",
            "items": {
              "type": "string"
            },
            "uniqueItems": true,
            "maxItems": 3,
            "description": "ID câu hỏi có tín hiệu cần xác minh; không dùng làm điểm lõi."
          }
        },
        "required": [
          "analysis_id",
          "policy_version",
          "observations",
          "ranked_action_ids",
          "core_scores_unchanged",
          "ranked_context_alert_ids"
        ]
      },
      "AdviceDraft": {
        "type": "object",
        "additionalProperties": false,
        "x-maturity": "COMMITTED_V09",
        "description": "LLM chỉ chọn/thứ tự template đã duyệt; không trả lời khuyên tự do, không tạo điểm, bằng chứng hay nguồn mới.",
        "properties": {
          "items": {
            "type": "array",
            "minItems": 1,
            "maxItems": 3,
            "items": {
              "type": "object",
              "additionalProperties": false,
              "properties": {
                "template_id": {
                  "enum": [
                    "VERIFY_OFFICIAL",
                    "VERIFY_SENDER",
                    "VERIFY_APP_SOURCE"
                  ]
                },
                "evidence_ids": {
                  "type": "array",
                  "items": {
                    "type": "string"
                  },
                  "uniqueItems": true
                }
              },
              "required": [
                "template_id",
                "evidence_ids"
              ]
            }
          }
        },
        "required": [
          "items"
        ]
      },
      "CaseFeedback": {
        "type": "object",
        "additionalProperties": false,
        "x-maturity": "PROPOSED_P2",
        "description": "Phiếu tự nguyện xuất riêng; không chứa raw text, URL, HTML, ảnh/video hoặc định danh người dùng. Chỉ báo lỗi chưa phải nhãn ground truth.",
        "properties": {
          "schema_version": {
            "const": "0.9.0"
          },
          "analysis_id": {
            "type": "string"
          },
          "feedback_type": {
            "enum": [
              "SUSPECTED_FALSE_POSITIVE",
              "SUSPECTED_FALSE_NEGATIVE",
              "UNCLEAR_EXPLANATION"
            ]
          },
          "model_versions": {
            "type": "array",
            "items": {
              "type": "string"
            },
            "uniqueItems": true
          },
          "reference_release_id": {
            "type": [
              "string",
              "null"
            ]
          },
          "consent_to_export": {
            "const": true
          },
          "review_status": {
            "const": "QUARANTINED_UNREVIEWED"
          }
        },
        "required": [
          "schema_version",
          "analysis_id",
          "feedback_type",
          "model_versions",
          "reference_release_id",
          "consent_to_export",
          "review_status"
        ]
      },
      "VerificationQuestion": {
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "question_id": {
            "type": "string"
          },
          "question_vi": {
            "type": "string"
          },
          "options": {
            "type": "array",
            "items": {
              "enum": [
                "YES",
                "NO",
                "UNKNOWN",
                "SKIPPED"
              ]
            }
          },
          "targets": {
            "type": "array",
            "minItems": 1,
            "items": {
              "type": "object",
              "additionalProperties": false,
              "properties": {
                "engine_id": {
                  "enum": [
                    "ENG-01",
                    "ENG-02",
                    "ENG-03"
                  ]
                },
                "ctx_rule_id": {
                  "type": "string",
                  "pattern": "^CTX_R0[1-7]$"
                }
              },
              "required": [
                "engine_id",
                "ctx_rule_id"
              ]
            }
          }
        },
        "required": [
          "question_id",
          "question_vi",
          "options",
          "targets"
        ]
      },
      "VerificationSession": {
        "type": "object",
        "additionalProperties": false,
        "x-maturity": "COMMITTED_V09",
        "properties": {
          "analysis_id": {
            "type": "string"
          },
          "session_id": {
            "type": "string"
          },
          "revision": {
            "type": "integer",
            "minimum": 1
          },
          "status": {
            "enum": [
              "ACTIVE",
              "COMPLETED",
              "EARLY_STOPPED"
            ]
          },
          "turn_count": {
            "type": "integer",
            "minimum": 0,
            "maximum": 3
          },
          "questions": {
            "type": "array",
            "maxItems": 3,
            "items": {
              "$ref": "#/components/schemas/VerificationQuestion"
            }
          },
          "observations": {
            "type": "array",
            "maxItems": 3,
            "items": {
              "$ref": "#/components/schemas/FactObservation"
            }
          },
          "p2_shadow_by_engine": {
            "type": "array",
            "maxItems": 3,
            "items": {
              "type": "object",
              "additionalProperties": false,
              "properties": {
                "engine_id": {
                  "enum": [
                    "ENG-01",
                    "ENG-02",
                    "ENG-03"
                  ]
                },
                "p1_score_ref": {
                  "type": "number",
                  "minimum": 0,
                  "maximum": 1
                },
                "p2_shadow_score": {
                  "type": "number",
                  "minimum": 0,
                  "maximum": 1
                },
                "score_type": {
                  "const": "context_risk_heuristic"
                }
              },
              "required": [
                "engine_id",
                "p1_score_ref",
                "p2_shadow_score",
                "score_type"
              ]
            }
          },
          "core_scores_unchanged": {
            "const": true
          }
        },
        "required": [
          "analysis_id",
          "session_id",
          "revision",
          "status",
          "turn_count",
          "questions",
          "observations",
          "p2_shadow_by_engine",
          "core_scores_unchanged"
        ]
      },
      "GroundedExplanation": {
        "type": "object",
        "additionalProperties": false,
        "x-maturity": "COMMITTED_V09",
        "properties": {
          "analysis_id": {
            "type": "string"
          },
          "revision": {
            "type": "integer",
            "minimum": 1
          },
          "generation_mode": {
            "enum": [
              "KN_CACHE_HIT",
              "LLM_GROUNDED",
              "DETERMINISTIC_FALLBACK"
            ]
          },
          "llm_attempts": {
            "type": "integer",
            "minimum": 0,
            "maximum": 1
          },
          "advice": {
            "$ref": "#/components/schemas/AdviceDraft"
          },
          "candidate_status": {
            "enum": [
              "NOT_CREATED",
              "PENDING_REVIEW"
            ]
          },
          "core_scores_unchanged": {
            "const": true
          }
        },
        "required": [
          "analysis_id",
          "revision",
          "generation_mode",
          "llm_attempts",
          "advice",
          "candidate_status",
          "core_scores_unchanged"
        ]
      }
    }
  },
  "x-release-status": "draft-for-G0-review",
  "x-application-invariants": [
    "URL được parse thực tế và chỉ chấp nhận HTTP(S), không tự truy cập hiện vật.",
    "Đếm ký tự request theo Unicode code point; định vị văn bản theo UTF-16 [start_char,end_char). Chuẩn hóa CRLF/CR thành LF trước khi gán Source và định vị.",
    "Base64 phải hợp lệ; kiểm tra số byte sau giải mã, MIME thực tế và thời lượng bằng parser. Schema không thay thế kiểm tra nội dung tệp.",
    "Video <=30 MiB và <=30 giây; ảnh <=5 MiB. Giới hạn HTTP body 48 MiB đủ chứa video Base64 cùng phần văn bản/HTML tối đa. Vượt byte/body:413; sai MIME/base64/thời lượng/Scope:422.",
    "Đúng một ENG-01, ENG-02, ENG-03. Ngoài Scope => OUT_OF_SCOPE. Không có dữ liệu trong Scope => NOT_SUBMITTED.",
    "done tương đương không có QUEUED/RUNNING. priority tổng hợp là max HIGH>MEDIUM>LOW; không có kết quả và còn chạy => PENDING; đã xong => INSUFFICIENT_EVIDENCE.",
    "source_id, evidence_id, attribution_id duy nhất trong một snapshot; tham chiếu hợp lệ; vị trí trong giới hạn Source. Các evidence trong triage có source_id không trùng.",
    "expires_at cố định <=10 phút từ lúc nhận; dừng suy luận và hủy hiện vật khi hết hạn. Không kéo dài TTL khi GET. Không ghi hiện vật vào đĩa/log; bản triển khai phải kiểm chứng cấu hình thư viện tạm, swap và crash dump.",
    "POST /analyze trả 202 cùng snapshot đầy đủ; có thể done=true nếu tất cả kênh đã kết thúc. Revision tăng khi nội dung snapshot thay đổi; GET không thay đổi revision.",
    "OCR là bước riêng, chỉ nckh; chỉ nội dung đã rà soát và áp dụng mới được gửi sang /analyze. Không tự phân tích khi OCR UNAVAILABLE.",
    "Hủy theo dõi chỉ dừng client; không phải API hủy job. Có giới hạn hàng đợi; 503 trước khi tiếp nhận nếu hết tài nguyên.",
    "source_provenance chỉ dùng trong Scope nckh và chỉ cho field có trong request; metadata do client khai báo phải ghi rõ chưa xác minh. Không dùng provenance làm nhãn rủi ro hoặc đặc trưng lõi.",
    "URL trùng từ chat/OCR/đầu vào tay dùng cùng source_id trong một analysis; hợp origin metadata. Canonicalization bảo thủ: lowercase scheme/host và bỏ port mặc định; giữ path case, query/thứ tự, fragment, scheme và subdomain. Không tự bỏ tracking params hoặc gộp http/https.",
    "Adapter chỉ chuẩn hóa về text/url/static_html của contract lõi hiện có; không phát sinh rulebase phân loại mới. Metadata chỉ nằm ở tầng điều phối và Source.",
    "ContextReview v0.9 dùng endpoint xác minh riêng, không nằm trong AnalysisRequest hay điểm lõi. Tối đa ba câu hỏi; UNKNOWN/SKIPPED không sinh khẳng định. YES chỉ ưu tiên việc cần xác minh; NO không hạ rủi ro gốc hoặc xác nhận an toàn.",
    "KN-First v0.9: HIT dùng mẫu đã duyệt (0 call); MISS trên backend đã cấu hình: tối đa 1 lần thử cho một analysis_id, tính cả timeout/lỗi; không retry ngầm, polling hoặc đổi revision không mở ngân sách mới. Server phải đặt chỗ ngân sách nguyên tử và dùng idempotency.",
    "LLM chỉ sắp xếp template whitelist đã duyệt và trỏ evidence_id có thật. Draft sai schema, ID lạ, lỗi/timeout, circuit open hoặc hết ngân sách -> fallback template tĩnh; không thay đổi channels/triage. Giới hạn không bảo đảm tuyệt đối loại bỏ hallucination.",
    "Feedback là opt-in riêng; không tự lưu ngoài TTL hiện vật hoặc tự đưa vào huấn luyện/test. Danh sách tham chiếu chỉ nhận release đã được người có thẩm quyền duyệt, có manifest/checksum và rollback."
  ]
}
```

## embedded-danh-muc-loi (application/json)


```json
{
  "version": "0.9.0",
  "status": "DESIGN_CATALOG_NOT_ERROR_TELEMETRY",
  "entries": [
    {
      "code": "INVALID_REQUEST",
      "http_status": 400,
      "handling": "Từ chối body không đọc được; không tạo job."
    },
    {
      "code": "SCOPE_VIOLATION",
      "http_status": 422,
      "handling": "Không lặng lẽ lọc trường ngoài Scope."
    },
    {
      "code": "PAYLOAD_TOO_LARGE",
      "http_status": 413,
      "handling": "Từ chối trước suy luận."
    },
    {
      "code": "ANALYSIS_NOT_FOUND_OR_EXPIRED",
      "http_status": 404,
      "handling": "Dừng polling, xóa snapshot client."
    },
    {
      "code": "SERVICE_BUSY",
      "http_status": 503,
      "handling": "Từ chối trước tiếp nhận khi hết năng lực."
    },
    {
      "code": "LLM_DISABLED",
      "http_status": null,
      "component": "optional-advice-P2",
      "handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
    },
    {
      "code": "LLM_TIMEOUT",
      "http_status": null,
      "component": "optional-advice-P2",
      "handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
    },
    {
      "code": "LLM_PROVIDER_FAILURE",
      "http_status": null,
      "component": "optional-advice-P2",
      "handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
    },
    {
      "code": "LLM_INVALID_DRAFT",
      "http_status": null,
      "component": "optional-advice-P2",
      "handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
    },
    {
      "code": "LLM_UNKNOWN_EVIDENCE",
      "http_status": null,
      "component": "optional-advice-P2",
      "handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
    },
    {
      "code": "LLM_BUDGET_EXHAUSTED",
      "http_status": null,
      "component": "optional-advice-P2",
      "handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
    },
    {
      "code": "LLM_CIRCUIT_OPEN",
      "http_status": null,
      "component": "optional-advice-P2",
      "handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
    },
    {
      "code": "LLM_CONTEXT_CHANGED",
      "http_status": null,
      "component": "optional-advice-P2",
      "handling": "Fallback template tĩnh; không làm lỗi snapshot hoặc thay đổi điểm lõi. Không retry. Log mã lỗi/phiên bản, không log hiện vật."
    }
  ]
}
```

## embedded-trang-thai (application/json)


```json
{
  "version": "0.9.0",
  "as_of": "2026-12-05",
  "meaning": "State là mức bằng chứng trong hồ sơ, không phải khẳng định tiến độ thực tế ngoài hồ sơ. proposed_owner không đồng nghĩa tác giả hoặc người đã hoàn thành.",
  "labels": {
    "IMPLEMENTED_CLIENT": "CLIENT CÓ MÃ",
    "FIXTURE_ONLY": "CHỈ FIXTURE",
    "CONTRACT_ONLY": "MỚI HỢP ĐỒNG",
    "COMMITTED_V09": "CHỐT v0.9",
    "PROPOSED_P2": "ĐỀ XUẤT P2",
    "UNVERIFIED": "CHƯA CÓ MINH CHỨNG",
    "EXTERNAL_ROLE": "VAI TRÒ NGOÀI"
  },
  "modules": [
    {
      "module_id": "actor_user",
      "title": "Người dùng Phổ thông",
      "state": "EXTERNAL_ROLE",
      "label": "VAI TRÒ NGOÀI",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "actor_council",
      "title": "Hội đồng & Chuyên viên",
      "state": "EXTERNAL_ROLE",
      "label": "VAI TRÒ NGOÀI",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "sys_mfi",
      "title": "Hệ thống MFI-01 Sandbox",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "ext_lists",
      "title": "Danh sách Cảnh báo Ngoài",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "ext_verify",
      "title": "Kênh Xác minh Chính thức",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "ext_bench",
      "title": "3 Bộ Dữ liệu Benchmark",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "ext_oos",
      "title": "Ngoài Phạm vi (Out-of-Scope)",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "client",
      "title": "Prototype UI · Trợ lý kiểm chứng",
      "state": "IMPLEMENTED_CLIENT",
      "label": "CLIENT CÓ MÃ",
      "proposed_owner": "Phụ trách ENG03",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_06_Prototype_v0.9.html",
          "scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
        }
      ],
      "as_of": "2026-12-08",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "api",
      "title": "FastAPI Gateway & Router",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phụ trách ENG02",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "adp_ocr",
      "title": "ADP-03 · Cầu nối PaddleOCR",
      "state": "FIXTURE_ONLY",
      "label": "CHỈ FIXTURE",
      "proposed_owner": "Phụ trách ENG01; phối hợp Phụ trách ENG02",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_Acceptance_v0.9.json",
          "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "adp_text",
      "title": "ADP-01 · Chuẩn hóa Văn bản",
      "state": "FIXTURE_ONLY",
      "label": "CHỈ FIXTURE",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_Acceptance_v0.9.json",
          "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "adp_web",
      "title": "ADP-02 · Zero-Trust Sandbox DOM",
      "state": "FIXTURE_ONLY",
      "label": "CHỈ FIXTURE",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_Acceptance_v0.9.json",
          "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "adp_av",
      "title": "ADP-05 · Tách rãnh Hình–Tiếng",
      "state": "FIXTURE_ONLY",
      "label": "CHỈ FIXTURE",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_Acceptance_v0.9.json",
          "scope": "Có fixture/kỳ vọng, chưa có mã adapter backend thực tế trong đầu vào."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "eng_hieu",
      "title": "ENG-01 · Investment Scam",
      "state": "UNVERIFIED",
      "label": "CHƯA CÓ MINH CHỨNG",
      "proposed_owner": "Phụ trách ENG01",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "eng_thao",
      "title": "ENG-02 · Phishing Web Tĩnh",
      "state": "UNVERIFIED",
      "label": "CHƯA CÓ MINH CHỨNG",
      "proposed_owner": "Phụ trách ENG02",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "eng_hung",
      "title": "ENG-03 · Deepfake Hình–Tiếng",
      "state": "UNVERIFIED",
      "label": "CHƯA CÓ MINH CHỨNG",
      "proposed_owner": "Phụ trách ENG03",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "deg_hieu",
      "title": "Kiểm soát Bất định (Abstention)",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "deg_thao",
      "title": "Hạ cấp An toàn (B3 → B1)",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "deg_hung",
      "title": "Đơn mô thức & Cảnh báo Nén",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "orch",
      "title": "ORC-01 · Scatter-Gather & Triage Matrix",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phụ trách ENG02",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "xai",
      "title": "ORC-02 · Chuẩn hóa XAI 2 Tầng",
      "state": "IMPLEMENTED_CLIENT",
      "label": "CLIENT CÓ MÃ",
      "proposed_owner": "Phụ trách ENG03",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_06_Prototype_v0.9.html",
          "scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "out",
      "title": "ORC-03 · Đầu ra & vòng đời",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "verdict_ui",
      "title": "Progressive UI & JSON Response",
      "state": "IMPLEMENTED_CLIENT",
      "label": "CLIENT CÓ MÃ",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_06_Prototype_v0.9.html",
          "scope": "Prototype hội thoại có mã và tình huống mẫu cục bộ; không chứng minh contract, backend hoặc mô hình thật đã được triển khai."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "pat_scope",
      "title": "Pattern 01 · Scope-Driven Strategy",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "pat_bulkhead",
      "title": "Pattern 02 · Bulkhead & giới hạn hàng đợi (circuit breaker là phương án nâng cao)",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "pat_sandbox",
      "title": "Pattern 03 · Parser tĩnh không egress",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "pat_scatter",
      "title": "Pattern 04 · Scatter-Gather Router",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "pat_triage",
      "title": "Pattern 05 · Non-Intrusive Triage Matrix",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "pat_prog",
      "title": "Pattern 06 · Hybrid Sync/Async & Progressive UI",
      "state": "CONTRACT_ONLY",
      "label": "MỚI HỢP ĐỒNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_03_OpenAPI_v0.9.json",
          "scope": "Đặc tả/hợp đồng, không chứng minh dịch vụ đang chạy."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "mlops_data",
      "title": "3 Bộ Dữ liệu Benchmark Chuẩn",
      "state": "UNVERIFIED",
      "label": "CHƯA CÓ MINH CHỨNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "mlops_split",
      "title": "Phân tách Chống Rò rỉ Dữ liệu",
      "state": "UNVERIFIED",
      "label": "CHƯA CÓ MINH CHỨNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "mlops_train",
      "title": "Huấn luyện & Hiệu chỉnh (Validation)",
      "state": "UNVERIFIED",
      "label": "CHƯA CÓ MINH CHỨNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "mlops_eval",
      "title": "Đánh giá Test & Frozen Model Registry",
      "state": "UNVERIFIED",
      "label": "CHƯA CÓ MINH CHỨNG",
      "proposed_owner": "Phân công G0 cần xác nhận",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [],
      "as_of": "2026-12-05",
      "next_evidence_required": "Commit/bản bàn giao có người thực hiện, phiên bản, lệnh chạy và kết quả tương ứng. Với mô hình cần manifest chia tập, model hash, train/eval log và báo cáo trên test khóa."
    },
    {
      "module_id": "adaptive",
      "title": "Kiểm chứng thích ứng",
      "state": "COMMITTED_V09",
      "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
      "proposed_owner": "ENG01; ENG03 (đề xuất)",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_06_Prototype_v0.9.html",
          "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
    },
    {
      "module_id": "advice",
      "title": "Ngân sách LLM và fallback",
      "state": "COMMITTED_V09",
      "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
      "proposed_owner": "ENG02; ENG03 (đề xuất)",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_06_Prototype_v0.9.html",
          "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
    },
    {
      "module_id": "feedback",
      "title": "Feedback opt-in",
      "state": "PROPOSED_P2",
      "label": "ĐỀ XUẤT P2",
      "proposed_owner": "ENG01; giảng viên duyệt (đề xuất)",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_06_Prototype_v0.9.html",
          "scope": "Chỉ diễn tập chính sách cục bộ, không có dịch vụ P2 thật."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Phê duyệt P2, triển khai server, kiểm thử, quyền dữ liệu và bản ghi bàn giao."
    },
    {
      "module_id": "feedback_quarantine",
      "title": "Kho cách ly phản hồi",
      "state": "COMMITTED_V09",
      "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
      "proposed_owner": "ENG01; người rà soát (đề xuất)",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_06_Prototype_v0.9.html",
          "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
    },
    {
      "module_id": "release_review",
      "title": "Duyệt candidate / chống nhiễm bẩn",
      "state": "COMMITTED_V09",
      "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
      "proposed_owner": "Người rà soát độc lập (đề xuất)",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_06_Prototype_v0.9.html",
          "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
    },
    {
      "module_id": "release_control",
      "title": "Phát hành tham chiếu / rollback",
      "state": "COMMITTED_V09",
      "label": "CHỐT THIẾT KẾ v0.9 / CHƯA NGHIỆM THU",
      "proposed_owner": "ENG02; giảng viên duyệt (đề xuất)",
      "verified_contributors": [],
      "contribution_evidence": [],
      "evidence": [
        {
          "artifact": "MFI_06_Prototype_v0.9.html",
          "scope": "Mô phỏng cục bộ; không chứng minh dịch vụ v0.9 đã triển khai."
        }
      ],
      "as_of": "2026-12-05",
      "next_evidence_required": "Triển khai server, contract tests, quyền dữ liệu và biên bản bàn giao; nhãn cam kết không xác nhận đã có backend."
    }
  ]
}
```

## embedded-mau-release (application/json)


```json
{
  "schema_version": "0.9.0",
  "state": "DRAFT_NOT_RELEASED",
  "release_id": null,
  "parent_release_id": null,
  "source_snapshot": {
    "publisher": null,
    "official_source_locator": null,
    "retrieved_at": null,
    "rights_record": null
  },
  "payload": {
    "schema_version": null,
    "sha256": null,
    "record_count": null,
    "added_count": null,
    "removed_count": null,
    "changed_count": null
  },
  "prepared_by": null,
  "approved_by": null,
  "approved_at": null,
  "validation_evidence": [],
  "leakage_poisoning_audit": [],
  "rollback_target_release_id": null,
  "activation_evidence": [],
  "instructions": "Mẫu thiết kế KN v0.9, không phải release đã duyệt. Chỉ activate khi đủ nguồn/quyền dữ liệu/checksum/schema/diff/audit; người duyệt khác người chuẩn bị; rollback chỉ về bản đã biết tốt. Không ghi payload hiện vật hoặc lời khai người dùng vào manifest."
}
```

## Sơ đồ SVG 1


```xml
<svg id="graph" role="group" aria-label="S&#x1A1; &#x111;&#x1ED3; ki&#x1EBF;n tr&#xFA;c t&#x1B0;&#x1A1;ng t&#xE1;c MFI-01 chu&#x1EA9;n C4 &amp; System Design"/>
```
