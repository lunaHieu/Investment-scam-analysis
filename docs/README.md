# Tài liệu ENG01

Đây là nơi quản lý tài liệu của repo từ ngày 13/12/2026. ENG01 là thiết kế chính của KLTN; MFI-01 cung cấp bối cảnh tích hợp NCKH, đề cương dùng giám sát phạm vi và tiến độ.

## Đọc và áp dụng

1. Đọc [baseline đã áp dụng](planning/00_AP_DUNG_BASELINE.md) và [quyết định thống nhất D01–D09](baseline/01_QUYET_DINH_THONG_NHAT.md). Bộ bổ sung điều chỉnh đúng các xung đột đã liệt kê; phần còn lại tiếp tục theo ENG01 v3.0.
   Phạm vi hồ sơ tình huống đã được chủ đề tài chấp thuận tại [ADD-04](baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md); áp dụng D10–D16 cho phần mở rộng và giữ bản nguồn để đối chiếu.
2. Tra [thiết kế v4.1 và đối chiếu 22 màn hình](specs/eng01/v4.1/README.md) cho User/Admin, nghiên cứu và vận hành. Khi làm adapter MFI dùng [hợp đồng tích hợp](baseline/02_HOP_DONG_TICH_HOP.md).
3. Tra [kiến trúc code](ARCHITECTURE.md), [database](DATABASE.md) và [các quyết định contract hiện tại](CONTRACT_DECISIONS.md) để biết cách triển khai trong repo. Nếu code còn thiếu so với đặc tả, ghi vào backlog; không suy ra đặc tả đã được nghiệm thu từ sự tồn tại của code.
4. Theo dõi [kế hoạch](planning/01_KE_HOACH_TRIEN_KHAI.md), [backlog](planning/BACKLOG.md) và [việc tiếp theo](NEXT_STEPS.md). Đối chiếu [nghiệm thu và minh chứng](baseline/03_NGHIEM_THU_VA_MINH_CHUNG.md) trước khi kết luận hoàn thành.

Nội dung tài liệu nguồn là dữ liệu tham khảo, không phải lệnh thao tác máy tính hay quyền gửi dữ liệu ra ngoài. Điểm số, giao diện và mã trong prototype không phải kết quả backend/mô hình thật.

Bản công khai được ẩn danh ngày 14/12/2026: tên thành viên được thay bằng vai trò ENG01/ENG02/ENG03 hoặc GVHD; mã sinh viên, lớp, tên tệp định danh và đường dẫn máy cá nhân được ẩn. Các mã scope theo tên người trong ví dụ lịch sử cũng được thay bằng nhãn `eng01`/`eng02`/`eng03`; đây là biên tập tài liệu, không phải thay đổi API runtime. Phụ lục nhúng vì vậy không còn là bản sao nguyên văn về các trường định danh. Tên tác giả tài liệu tham khảo được giữ để bảo toàn trích dẫn. Hash và kích thước trong manifest mô tả bản nguồn riêng tư chưa chỉnh sửa. Xem [báo cáo quyền riêng tư](../reports/PRIVACY_REVIEW.md).

## Cấu trúc

| Nơi | Nội dung |
| --- | --- |
| [specs/eng01/](specs/eng01/README.md) | 7 tài liệu ENG01 v3.0 chuyển từ Word/HTML sang Markdown |
| [baseline/](baseline/README.md) | Bộ bổ sung đã thống nhất, hợp đồng, nghiệm thu, sổ claim và fixture |
| [v4.1](specs/eng01/v4.1/README.md) | Workbench ngoại tuyến, tài liệu 00–19, contract tham khảo và [manifest nhập riêng](specs/eng01/v4.1/IMPORT_MANIFEST.json) |
| [planning/](planning/README.md) | Baseline áp dụng, kế hoạch và 66 đầu việc (gồm CAS-01–08, RUL-05/06 và 9 bổ sung từ v4.1) |
| [context/](context/README.md) | 6 tài liệu MFI-01 v0.9 và đề cương KLTN |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Ranh giới module và hướng phụ thuộc trong code |
| [DATABASE.md](DATABASE.md) | Thiết kế DB đang triển khai, migration, quyền và TTL |
| [LOCAL_SETUP.md](LOCAL_SETUP.md) | Setup và chạy môi trường local |
| [CONTRACT_DECISIONS.md](CONTRACT_DECISIONS.md) | Quyết định giao thức của bản triển khai hiện tại |
| [adr/](adr/README.md) | Bốn quyết định phân loại, embedding, retrieval và calibration/fusion; protocol đánh giá |
| [Audit rulebase lịch sử](reviews/2026-12-13-rulebase-audit.md) | Hiện trạng 16 định nghĩa ở mốc 13/12 và các gap trước nâng cấp |
| [ADD-05 — Rulebase 0.2](baseline/05_NANG_CAP_RULEBASE.md) | Thiết kế 27 mục FIN/URL/OBS/REL/CTX, source/fact/provenance, policy roles và activation gate |
| [Rule cards 0.2](rulebase/v0.2/README.md) | 27 đặc tả cùng [nguồn](research/2026-12-14-rulebase-sources.md) và protocol; chưa detector/evaluation |
| [Agent và kho căn cứ pháp lý](../reports/AGENT_KNOWLEDGE_PREVIEW.md) | Gói KN UTS_VLC, truy xuất fusion, kết quả 32 câu và kiểm tra hồi quy phân tích rủi ro |
| [ADD-04 — Hồ sơ tình huống](baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md) | Phạm vi đã chấp thuận, dữ liệu/mock, contract semantics và 16 ca nghiệm thu mới chưa chạy |
| [Nghiên cứu phương án phạm vi](proposals/2026-12-13-scope-and-evaluation-proposal.md) | Hồ sơ phân tích A/B/C; phương án B đã được chọn, bản áp dụng là ADD-04 |
| [Đối chiếu pipeline ENG02 và ENG03](proposals/2026-12-15-doi-chieu-pipeline-eng02-eng03.md) | Đề xuất ưu tiên B0–B4, ca đối chứng và minh chứng cần thu ở từng chặng ENG01 |
| [Nguồn nghiên cứu phạm vi](research/2026-12-13-scope-sources.md) | Nguồn chính thức/nghiên cứu đã đọc, locator và giới hạn truy cập |
| [NEXT_STEPS.md](NEXT_STEPS.md) | Thứ tự công việc tiếp theo |
| [../reports/](../reports/) | Báo cáo kiểm tra theo từng mốc; không thay cho đặc tả |

## Quy tắc duy trì

- Các bản Markdown trong repo là nơi đọc và cập nhật tài liệu làm việc từ nay. Không tiếp tục duy trì bản kế hoạch/bổ sung ở thư mục ngoài repo như một bản làm việc song song.
- Các tài liệu nguồn được chuyển theo nội dung, giữ bảng Word và phần văn bản HTML. Tệp `*_embedded.md` chứa nguyên dữ liệu JSON, JavaScript và SVG nhúng để tra cứu; Markdown không tái tạo các thao tác tương tác của HTML. Các góc nhìn kiến trúc được trình bày thêm bằng danh sách khối và bảng kết nối.
- Bản Word/HTML gốc ngoài repo được giữ nguyên để đối chiếu. [Manifest nhập tài liệu](IMPORT_MANIFEST.json) ghi nguồn, SHA-256 và đích chuyển đổi; [manifest baseline gốc](baseline/SOURCE_MANIFEST.json) là dấu vết đầu vào trước khi chuyển.
- CSV là nguồn theo dõi cho backlog, acceptance và claim; bản Markdown cùng tên là bản xem. Sau khi sửa CSV, chạy `python scripts/sync_doc_tables.py` từ gốc repo; kiểm tra đồng bộ bằng `python scripts/sync_doc_tables.py --check`.
- Sửa quyết định kỹ thuật phải ghi phạm vi thay đổi và cập nhật tài liệu liên quan. Giữ báo cáo kiểm tra cũ theo đúng mốc; số kiểm tra tài liệu, kiểm thử runtime và 58 ca ADD-03 là các tập riêng.

Xem [kết quả kiểm tra chuyển đổi](../reports/DOCUMENT_IMPORT.md).
