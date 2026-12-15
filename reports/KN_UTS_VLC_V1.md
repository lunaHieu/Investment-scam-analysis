# KN UTS_VLC v1 — Pháp lý về đầu tư và lừa đảo

Ngày đối chiếu 15/12/2026. Gói có **10 nguồn, 26 đoạn tra cứu và 31 câu kiểm thử**. Đã khóa phiên bản UTS_VLC split 2026 ở commit `decbf8d7c0e1f18bdf1d4dcb429ff0fc322d4231`. Rà danh mục 306 văn bản để tìm ứng viên và chỉ đưa các điều phù hợp với tình huống đầu tư trực tuyến vào gói. [UTS_VLC theo phiên bản](https://huggingface.co/datasets/undertheseanlp/UTS_VLC/tree/decbf8d7c0e1f18bdf1d4dcb429ff0fc322d4231)

## Phạm vi và kiểm tra hiệu lực

| Nhóm | Điều khoản đã chọn và nguồn chính thức |
| --- | --- |
| Giao dịch dân sự, gian dối và chiếm đoạt | Bộ luật Dân sự 91/2015, Điều 127 và 131, hiệu lực từ 01/01/2017. Bộ luật Hình sự 100/2015, Điều 174 và 290, đối chiếu theo văn bản hợp nhất 135, kiểm tra điều kiện và giới hạn phạm vi ở khoản 1. Mốc hiệu lực thi hành của Bộ luật Hình sự là 01/01/2018. [Bộ luật Dân sự](https://vanban.chinhphu.vn/?pageid=27160&docid=183188) · [Toàn văn tại CSDL quốc gia](https://vbpl.moj.gov.vn/nganhangnhanuoc/Pages/vbpq-print.aspx?ItemID=95942) · [VBHN 135](https://congbao.chinhphu.vn/van-ban/van-ban-hop-nhat-so-135-vbhn-vpqh-46165/58891.htm) |
| Tố giác và bằng chứng điện tử | Bộ luật Tố tụng hình sự 101/2015, Điều 87, 99, 144, 145, đối chiếu VBHN 172/2026. Luật Giao dịch điện tử 20/2023, Điều 8–11, hiệu lực từ 01/07/2024, đối chiếu VBHN 154/2026. Phần sửa đổi có hiệu lực sau 15/12/2026 trong các bản hợp nhất nằm ngoài phần dùng cho gói. [VBHN 172](https://congbao.chinhphu.vn/van-ban/van-ban-hop-nhat-so-172-2026-vbhn-lq-vpqh-470669.htm) · [VBHN 154](https://congbao.chinhphu.vn/van-ban/van-ban-hop-nhat-so-154-2026-vbhn-lq-vpqh-470651.htm) · [Nghị quyết 41/2017/QH14](https://vanban.chinhphu.vn/?docid=190230&pageid=27160) |
| Kinh doanh chứng khoán và đăng ký doanh nghiệp | Luật Chứng khoán 54/2019, Điều 12, 70–72, 134, hiệu lực chung từ 01/01/2021. Loại dòng 54/2019 khỏi UTS_VLC vì tên và số hiệu là Luật Chứng khoán nhưng phần thân chứa Luật Dân số 113/2025/QH15. Dùng VBHN 102/2026 để tạo đoạn thay thế. Luật Doanh nghiệp 59/2020, Điều 27, đối chiếu VBHN 67. Luật Chứng khoán 70/2006 hết hiệu lực từ 01/01/2021 theo Điều 134. [VBHN 102](https://congbao.chinhphu.vn/van-ban/van-ban-hop-nhat-so-102-vbhn-vpqh-469444/64580.htm) · [VBHN 67](https://congbao.chinhphu.vn/van-ban/van-ban-hop-nhat-so-67-vbhn-vpqh-45865.htm) |
| Đầu tư kinh doanh có điều kiện | Luật Đầu tư 143/2025, Điều 7 và 51. Hiệu lực chung từ 01/03/2026. Điều 7 và Phụ lục IV áp dụng từ 01/07/2026, cùng mốc hết hiệu lực đối với Điều 7 và danh mục tương ứng của Luật Đầu tư 2020. Gói giữ ngày áp dụng theo từng đoạn và có câu thử kiểm tra mốc chuyển tiếp. [Luật Đầu tư 143/2025](https://vanban.chinhphu.vn/?docid=216524&pageid=27160&typegroupid=3) · [Lịch sử Luật 61/2020](https://vbpl.moj.gov.vn/bonoivu/Pages/vbpq-lichsu.aspx?ItemID=142867) |
| Bảo vệ người tiêu dùng | Luật 19/2023, Điều 3, 10, 37, hiệu lực chung từ 01/07/2024, đối chiếu VBHN 47. Câu hỏi về giao dịch đầu tư cần kiểm tra định nghĩa người tiêu dùng trước khi áp dụng quy định này. [VBHN 47](https://congbao.chinhphu.vn/van-ban/van-ban-hop-nhat-so-47-vbhn-vpqh-469132.htm) |
| Tài sản số và cơ chế thí điểm | Luật Công nghiệp công nghệ số 71/2025, Điều 46–47, hiệu lực từ 01/01/2026, đối chiếu VBHN 20. Bổ sung Điều 7 khoản 3 Nghị quyết 05/2025/NQ-CP từ nguồn chính thức để trích đúng thẩm quyền cấp phép trong thí điểm. Kho này chưa có danh sách đơn vị đã được cấp phép tại thời điểm tra. [VBHN 20](https://congbao.chinhphu.vn/van-ban/van-ban-hop-nhat-so-20-vbhn-vpqh-468973/62884.htm) · [Nghị quyết 05/2025](https://congbao.chinhphu.vn/van-ban/nghi-quyet-so-05-2025-nq-cp-46208.htm) |

UTS_VLC còn có 24/2018/QH14 và 86/2015/QH13. Cả hai bị loại khỏi phần tra cứu hiện hành vì đã hết hiệu lực từ 01/07/2026 theo Điều 44 Luật An ninh mạng 116/2025. Các quyết định đưa vào, loại hoặc dùng nguồn thay thế được lưu trong [nhật ký lọc](../data/reference/kn_uts_vlc_v1/selection_audit.jsonl). [Căn cứ về hiệu lực và thay thế](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/10/154-vbhn-vpqh.signed.pdf#page=26)

Gói dùng đoạn diễn giải biên tập để lập chỉ mục. Mỗi đoạn ghi văn bản, điều/khoản và mốc áp dụng; đoạn dựa trên UTS_VLC còn có vị trí code point và hash đoạn nguồn. Bản hợp nhất là tài liệu để đọc nội dung đã sửa đổi. Hiệu lực được xét theo quy định liên quan đến điều đang dùng.

## Bộ kiểm thử truy xuất

- [31 câu truy xuất](../data/reference/kn_uts_vlc_v1/queries.jsonl), gồm 12 câu validation và 19 câu holdout, tách họ tình huống. Có 23 câu kho hiện tại trả lời được và 8 câu kỳ vọng thiếu căn cứ.
- [Nhãn relevance từng đoạn](../data/reference/kn_uts_vlc_v1/qrels.jsonl). Mức 2 là đoạn cần có trong kết quả, mức 1 là bổ trợ, mức 0 là đối chứng dễ nhầm. Câu nhiều điều cần tìm đủ các đoạn mức 2. Câu thiếu căn cứ có thể có đoạn hướng dẫn chung nhưng phải giữ trạng thái thiếu căn cứ đối với quyết định cá biệt.
- Có truy vấn trực tiếp, diễn đạt lại, không dấu, ghép nhiều điều và truy vấn có mốc hiệu lực. Ví dụ, có truy vấn yêu cầu phân biệt giấy đăng ký doanh nghiệp với giấy phép môi giới, hoặc kiểm tra Điều 7 Luật Đầu tư đã áp dụng trong tháng 4/2026 chưa. Tên sàn trong câu hỏi về giấy phép và tình huống về số tiền được tạo để khảo sát khả năng từ chối suy diễn.
- Nhãn do Codex soạn và rà trong lượt này, chưa có người chấm độc lập. Chưa chạy R0/R1 và chưa có điểm chất lượng retriever. Khi chạy R0 theo ADR-003, ghi Recall@20/nDCG@10 và tỷ lệ trả nguồn thiếu căn cứ; với câu nhiều điều, ghi thêm tỷ lệ tìm đủ các đoạn bắt buộc. [ADR retrieval](../docs/adr/003-retrieval.md)

## Tệp sử dụng

- [Danh mục nguồn](../data/reference/kn_uts_vlc_v1/sources.jsonl) và [26 đoạn truy xuất](../data/reference/kn_uts_vlc_v1/chunks.jsonl).
- [Manifest và SHA-256](../data/reference/kn_uts_vlc_v1/manifest.json). Pipeline truy xuất chỉ đọc chunks/sources. Queries/qrels dành cho bộ chạy đánh giá.
- Dữ liệu nguồn UTS_VLC được ghi công theo [thẻ dữ liệu và giấy phép công bố](https://huggingface.co/datasets/undertheseanlp/UTS_VLC). Phần văn bản pháp luật đối chiếu theo các liên kết chính thức trong danh mục nguồn.

Đầu việc tiếp theo là nạp gói vào retrieval lexical R0 ở chế độ ngoại tuyến, đo trên validation rồi dùng cấu hình đã khóa để chạy holdout. Phiên này không có thay đổi runtime và việc xin tin nhắn thật tiếp tục tạm hoãn.
