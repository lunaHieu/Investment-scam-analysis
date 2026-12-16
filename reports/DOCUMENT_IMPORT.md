# Nhập tài liệu vào repo

Ngày 13/12/2026. Kết quả: PASS. Điểm bắt đầu: [docs/README.md](../docs/README.md).

## Phạm vi

- Chuyển 14 tài liệu nguồn sang Markdown: 7 ENG01 v3.0, 6 MFI-01 v0.9 và kế hoạch dự án ENG01.
- Đưa bộ bổ sung v1.0, kế hoạch v1.0, backlog, acceptance tracker, claim register và 4 fixture JSON vào repo.
- Giữ 7 phụ lục Markdown cho dữ liệu/mã/sơ đồ nhúng từ HTML. Nội dung JavaScript chỉ được trích xuất, không thực thi.
- Thêm mục lục phân biệt đặc tả, baseline, kế hoạch, bối cảnh và hướng dẫn triển khai. Có 42 tệp Markdown trong docs, bao gồm 5 hướng dẫn đã có.
- Đường dẫn evidence của backlog được chuẩn hóa về gốc repo bằng cách bỏ tiền tố `eng01/`; không đổi định nghĩa công việc hay trạng thái. CSV là nguồn theo dõi, Markdown là bản xem sinh bằng [scripts/sync_doc_tables.py](../scripts/sync_doc_tables.py).

## Đối chiếu

| Nội dung | Kết quả |
| --- | --- |
| 29 tệp đầu vào trong manifest nhập | SHA-256 nguồn không đổi |
| 14 nguồn trong manifest baseline gốc | SHA-256 khớp toàn bộ |
| 158 đoạn văn Word không rỗng | Có trong Markdown |
| 327 ô bảng Word | Có trong Markdown, giữ cấu trúc hàng/cột |
| 1.511 nút văn bản HTML không rỗng | Có trong Markdown |
| 11 script nhúng | Nội dung giữ nguyên trong phụ lục, bỏ khoảng trắng cuối khối khi đóng code fence |
| 18 sơ đồ SVG | Giữ cấu trúc SVG trong phụ lục, nhãn văn bản ở bản đọc |
| 124 liên kết nội bộ | Đích tồn tại |
| 25 đường dẫn minh chứng backlog | Đích tồn tại |
| 47 đầu việc và 58 ca nghiệm thu | Số lượng giữ nguyên |
| 3 bảng CSV/Markdown | Đồng bộ; kiểm tra bằng `python scripts/sync_doc_tables.py --check` |

Manifest nguồn/đích: [docs/IMPORT_MANIFEST.json](../docs/IMPORT_MANIFEST.json). Đây là dấu vết lần nhập; các tài liệu làm việc có thể được cập nhật có kiểm soát từ sau mốc này.

## Giới hạn

Markdown giữ nội dung và dữ liệu thiết kế, không giữ phân trang Word, CSS hoặc tương tác HTML. Các góc nhìn kiến trúc nhúng được trình bày thêm thành danh sách khối và bảng kết nối; SVG gốc vẫn nằm trong phụ lục. Không thay đổi trạng thái nghiệm thu, không xác minh lại các tuyên bố thực nghiệm và không thay đổi runtime trong lần nhập này.

Word/HTML gốc và các thư mục xuất trước đây ngoài repo được giữ nguyên để đối chiếu. Tài liệu làm việc từ nay nằm trong docs của repo; không duy trì kế hoạch/baseline ngoài repo thành một bản làm việc song song.
