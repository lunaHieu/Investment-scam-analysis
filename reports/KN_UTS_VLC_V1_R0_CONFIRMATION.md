# KN UTS_VLC — Xác nhận các biến thể R0

Ngày 15/12/2026. Chạy PostgreSQL 17.12 trên cùng 26 đoạn KN. Tập xác nhận gồm **20 câu mới**, khóa nhãn và mã băm trước lần chạy đầu. Có 12 câu đủ căn cứ, mỗi câu cần một điều bắt buộc, và 8 câu thiếu căn cứ. Codex soạn nhóm câu theo lỗi đã biết từ lần trước; chưa có người gán nhãn độc lập. Tập cũ vẫn được chạy lại để phát hiện thoái lui. [Câu hỏi đã khóa](../data/reference/kn_uts_vlc_r0_confirm_v1/queries.jsonl) · [Qrels](../data/reference/kn_uts_vlc_r0_confirm_v1/qrels.jsonl) · [Manifest](../data/reference/kn_uts_vlc_r0_confirm_v1/manifest.json)

## Kết quả trên tập xác nhận mới

| Cấu hình | Đúng điều đầu tiên | Trả đủ điều bắt buộc | Nhận ra thiếu căn cứ |
| --- | ---: | ---: | ---: |
| R0 gốc | 5/12 | 7/12 | 4/8 |
| + Chuẩn hóa dấu ở câu hỏi và văn bản | 9/12 | 11/12 | 3/8 |
| + Ưu tiên số hiệu và số điều | 10/12 | 11/12 | 1/8 |
| + Trả thiếu căn cứ khi kho thiếu loại tài liệu được hỏi | **10/12** | **11/12** | **7/8** |

- Tập validation cũ chọn ngưỡng **1,60** cho từng cấu hình; tập 20 câu mới chỉ dùng để xác nhận. Phiên bản gốc chạy lại cho kết quả giống lần trước ở cấp xếp hạng, điểm và từng ứng viên trả ra cho đủ 31 câu.
- Bỏ dấu dùng Unicode, kể cả chuẩn hóa đ/Đ. Tìm kiếm trên bản chuẩn hóa; câu hỏi và văn bản gốc giữ nguyên để trình bày. Các ca không dấu C01–C04 từ 0/4 lên 4/4.
- Khớp cả điều và số hiệu hoặc số văn bản hợp nhất được cộng 2,0; khớp điều khi câu hỏi không nêu số hiệu cộng 1,0; khớp số hiệu cộng 0,4. Khi truy vấn nêu nhiều số hiệu, giữ thứ hạng từ khóa để tránh ghép điều với nhầm văn bản. Luôn lọc hiệu lực theo ngày câu hỏi.
- Trong gói KN chỉ có đoạn diễn giải và thiếu danh sách cấp phép theo từng tổ chức. Với câu hỏi yêu cầu nguyên văn hoặc hỏi tình trạng cấp phép của chủ thể, cấu hình cuối giữ trạng thái thiếu căn cứ và ghi lý do; đoạn ứng viên còn trong nhật ký để chẩn đoán. Hỏi chung về cơ quan có thẩm quyền vẫn trả nguồn nếu tìm được. Chỉ riêng cộng điểm số hiệu/số điều làm giảm khả năng trả thiếu căn cứ trong tập mới, nên không chọn làm cấu hình riêng.

## Lỗi còn lại

| Ca | Kết quả và nguyên nhân |
| --- | --- |
| KN-R0-C11 | Hỏi mốc áp dụng danh mục ngành kinh doanh có điều kiện tại ngày 15/06/2026. Điều 51 Luật Đầu tư đứng hạng hai với **1,50**, dưới ngưỡng. Đoạn Điều 3 Luật Bảo vệ quyền lợi người tiêu dùng đứng đầu nhờ khớp các từ chung như “mục”, “điều”, “dùng”. |
| KN-R0-C20 | Hỏi biểu phí chính thức của một sàn cụ thể. R0 trả Điều 47 về phân loại tài sản số, điểm **2,00**. Bỏ dấu làm trùng các từ chung như “sàn” và “sản”; kiểm tra loại nguồn hiện chỉ nhận yêu cầu tra giấy phép và nguyên văn, chưa nhận yêu cầu kiểm chứng biểu phí. |
| KN-R0-C06 | Điều 71 Luật Chứng khoán đứng đầu đúng yêu cầu, nhưng trả kèm Điều 27 Luật Doanh nghiệp vì cụm “đăng ký doanh nghiệp”. |
| KN-R0-C10 | Tìm được Điều 70 về thẩm quyền cấp và thu hồi giấy phép, nhưng Điều 71 đứng trước do trùng nhiều từ về công ty quản lý quỹ và cấp giấy phép. |

Trên **19 câu holdout cũ**, cấu hình cuối tìm đủ điều ở **13/14** câu có căn cứ, so với **10/14** của R0 gốc. Nhận ra thiếu căn cứ ở **4/5**, so với **3/5**. Vẫn bỏ sót KN-VLC-21 về hiệu lực Luật Chứng khoán 2006 và phát sinh báo nhầm KN-VLC-15, nơi câu hỏi yêu cầu kết luận tội danh từ một lời hứa lãi, nhưng số Điều 174 làm vượt ngưỡng.

[JSON kết quả từng câu mới và bốn cấu hình](KN_UTS_VLC_V1_R0_CONFIRMATION_RESULTS.json) · Bộ chạy. Các lần thử dùng PostgreSQL cô lập đã dừng sau khi chạy. Cấu hình cải tiến chưa đưa vào runtime.

Đầu việc tiếp theo là nhận diện truy vấn kiểm chứng biểu phí hoặc kết luận một vụ cụ thể khi kho thiếu hồ sơ, rồi kiểm tra bằng một nhóm câu mới có cả câu cần nhiều điều khoản.
