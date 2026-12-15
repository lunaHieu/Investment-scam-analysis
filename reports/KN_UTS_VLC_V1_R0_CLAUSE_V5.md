# KN UTS_VLC v1 · Giữ phạm vi truy xuất mở khi có vế chưa được giải quyết

Đánh giá ngoại tuyến ngày 15/12/2026 trên PostgreSQL 17.12 và 26 đoạn KN đã khóa. So sánh R0 gốc (`baseline`), cấu hình ngoại tuyến hiện tại (`focused`), bản thử trước (`intent`) và bản mới (`clause`). Cả bốn dùng ngưỡng 1,60 từ tập validation ban đầu và tối đa ba đoạn trả về. Các tập mới do Codex soạn và khóa theo SHA-256. Chưa có người thứ hai rà nhãn.

Bản mới chỉ giới hạn kết quả khi các vế nhận diện được đều có điều khoản tương ứng. Khi còn vế chưa có điều hoặc câu hỏi kết hợp trích dẫn với vế chưa chọn được điều, nó giữ toàn bộ ứng viên tìm kiếm từ khóa và lấy theo thứ hạng. So sánh ở mức truy xuất đoạn, chưa đánh giá câu trả lời tổng hợp. Việc tìm ứng viên cho cả câu khi mở phạm vi vẫn có thể đẩy đoạn đúng của một vế ra ngoài ba kết quả.

| Ca hồi quy | Bản thử trước | Bản mới |
| --- | --- | --- |
| J02 | Điều 51 Luật Đầu tư | Điều 51 Luật Đầu tư và Điều 134 Luật Chứng khoán. Nhận mốc chung cho hai luật dù vế sau có thêm yêu cầu tra điều. |
| J08 | Điều 8 Luật Giao dịch điện tử | Điều 8 Luật Giao dịch điện tử và Điều 87 Bộ luật Tố tụng hình sự. Nhận cách nói “nguồn chứng cứ hình sự”. |
| J09 | Điều 3 Luật Bảo vệ quyền lợi người tiêu dùng | Điều 3 Luật Bảo vệ quyền lợi người tiêu dùng và Điều 145 Bộ luật Tố tụng hình sự. Nhận vế hỏi nơi tiếp nhận tố giác. |

Tập J chạy lại đạt **9/9 đủ điều**, **8/8 câu nhiều điều đủ căn cứ** và **3/3 nhận ra thiếu căn cứ**. F03 tiếp tục trả đúng hai điều. VLC-21/26/27 tiếp tục trả đúng tập điều. Holdout ban đầu đạt 14/14 đủ điều, 14/14 đúng hạng 1 và 5/5 nhận ra thiếu căn cứ.

## Đối chiếu hai tập mới

[Bộ L có dấu](../data/reference/kn_uts_vlc_r0_clause_accented_v5/manifest.json) gồm 10 câu cần nhiều văn bản và hai câu cần dữ liệu ngoài kho. Dùng bộ này làm so sánh chính vì R0 gốc lập chỉ mục có dấu. [Bộ K không dấu](../data/reference/kn_uts_vlc_r0_clause_v5/manifest.json) gồm 16 câu, trong đó 12 câu liên văn bản và một câu cần nhiều điều trong cùng văn bản. Bộ K đo độ nhạy với cách nhập không dấu. Cả hai tập được khóa trước khi chạy và không dùng để thêm luật nhận diện. Sau lượt K đầu tiên, các điều chỉnh bổ sung chỉ dựa trên lỗi hồi quy đã biết ở các tập trước.

| Tập | Phiên bản | Đủ điều | Đúng hạng 1 | Đủ khi cần nhiều điều | Nhận ra thiếu căn cứ | Số câu kèm đối chứng âm |
| --- | --- | --- | --- | --- | --- | --- |
| L có dấu | R0 gốc | 7/10 | 8/10 | 7/10 | 1/2 | 3 |
| L có dấu | Hiện tại | 7/10 | 9/10 | 7/10 | 2/2 | 3 |
| L có dấu | Thử nghiệm trước | 3/10 | 10/10 | 3/10 | 2/2 | 0 |
| L có dấu | Bản mới | 9/10 | 9/10 | 9/10 | 2/2 | 1 |
| K không dấu | R0 gốc | 0/14 | 0/14 | 0/13 | 2/2 | 0 |
| K không dấu | Hiện tại | 10/14 | 9/14 | 9/13 | 2/2 | 8 |
| K không dấu | Thử nghiệm trước | 5/14 | 14/14 | 4/13 | 2/2 | 1 |
| K không dấu | Bản mới | 12/14 | 12/14 | 11/13 | 2/2 | 4 |

R0 gốc không chuẩn hóa dấu nên trả rỗng ở cả 14 câu có căn cứ của tập K. Dùng bộ L để so tác động của bộ chọn điều, và so bản mới với hai cấu hình đã chuẩn hóa dấu trên bộ K.

## Từng ca còn lệch

Mã đoạn trong các bảng khớp với kho KN và JSON kết quả. Đối chứng âm là đoạn đã được gán nhãn gây nhiễu. Những đoạn ngoài tập bắt buộc còn lại có thể bổ trợ hoặc chưa được gán nhãn.

| Ca | Kết quả và nguyên nhân |
| --- | --- |
| L01 | Đủ hai mốc, kèm `sec-12` là đối chứng âm. Hai tên luật đứng trước vị từ thời gian chung. Bộ chọn mới chỉ truyền vị từ từ vế trước sang vế sau nên giữ kết quả lexical. |
| L02 | Thiếu `electronic-10` về giá trị như bản gốc, hạng 4. `procedure-87` đứng đầu, theo sau là `procedure-99` và `electronic-9`. Bộ chọn chưa nhận yêu cầu về bản gốc. Bộ xếp hạng lấy nhầm điều về hình thức văn bản và thêm một điều tố tụng liên quan. |
| L03 | Đủ căn cứ, kèm `digital-47`. Vế hỏi hình thức tố giác chưa có bộ chọn riêng, hai điều về tài sản số cùng được giữ theo từ khóa. |
| L05 | Đủ căn cứ, kèm `procedure-87`. Câu ghép một trích dẫn cụ thể và một vế không nêu điều, nên giữ các ứng viên tố tụng gần từ khóa. |
| L06 | Đủ căn cứ, kèm `sec-12`. Cách hỏi “bên nào cấp” ở vế thí điểm chưa chọn được điều trực tiếp. Điều cấm cùng chủ đề chứng khoán vào hạng 3. |
| L07 | Đủ căn cứ, `civil-127` đứng đầu còn `civil-131` đứng hạng 3. Cụm “bị tuyên vô hiệu” nghiêng về điều xác lập căn cứ vô hiệu, trong khi câu hỏi cần hệ quả sau tuyên vô hiệu. |
| L08 | Đủ căn cứ, kèm `sec-71`. Vế về hình thức văn bản chưa có bộ chọn trực tiếp, đoạn đăng ký doanh nghiệp trùng từ “giấy phép kinh doanh chứng khoán”. |
| L09 | Đủ căn cứ, kèm `consumer-3`. Chưa nhận vế về thông tin sai lệch ở mức điều, từ khóa người tiêu dùng kéo theo điều định nghĩa. |
| K04 | Thiếu `digital-46`, hạng 4. Kết quả có `civil-131`, `civil-127` và đối chứng âm `digital-47`. Vế hệ quả vô hiệu để phạm vi mở và điều phân loại tài sản số vượt điều định nghĩa. |
| K05 | Đủ căn cứ, `sec-71` đứng đầu. Vế hỏi nghiệp vụ của giấy phép chưa có bộ chọn trực tiếp, nên đoạn về đăng ký doanh nghiệp và giấy phép trùng cụm và đứng cao nhất. |
| K06 | Đủ căn cứ, kèm đối chứng âm `consumer-10`. Vế hỏi tố giác bằng lời hay văn bản giữ phạm vi mở, từ khóa người tiêu dùng đưa điều cấm lừa dối vào tập trả về. |
| K07 | Đủ căn cứ, kèm `electronic-9`. Hai đoạn về hình thức văn bản và bản gốc cùng chứa cụm “thông điệp dữ liệu”, vế này chưa có bộ chọn trực tiếp. |
| K08 | Đủ căn cứ, kèm đối chứng âm `pilot-7`. Vế hỏi thông tin sai lệch giữ phạm vi mở, đoạn thí điểm trùng từ “tài sản mã hóa”. |
| K09 | Thiếu `procedure-145`, hạng 4. Kết quả có `digital-46`, `digital-47` và `procedure-144`. Trích dẫn Điều 46 được ưu tiên, nhưng bộ kiểm tra phạm vi không liên kết trích dẫn với điều suy ra ở vế kia. Điều về khái niệm tố giác trùng từ hơn điều tiếp nhận. |
| K10 | Đủ căn cứ, kèm `procedure-99`. Câu ghép một trích dẫn cụ thể với một vế hỏi hiệu lực, nên mở phạm vi. Điều về giá trị chứng cứ trùng cụm dữ liệu điện tử. |
| K14 | Đủ căn cứ, `procedure-87` đứng trước `procedure-99`. Bộ tách xem “và âm thanh” như một vế chưa nhận diện dù nó là phần của danh sách. |

Hai ca hồi quy cũ còn lệch về thứ hạng hoặc nguồn kèm. I21 đủ `sec-12` và `sec-70`, nhưng `sec-71` đứng đầu. Cụm “cấp và thu hồi” bị tách làm hai nên không đóng phạm vi. C06 vẫn kèm đối chứng âm `ent-27` ở nhánh trích dẫn một điều, do chồng lấn từ khóa đăng ký doanh nghiệp.

Chọn `clause` làm cấu hình thử nghiệm ngoại tuyến ưu tiên cho bước tiếp theo. Phiên bản này tăng độ bao phủ liên văn bản trên cả hai tập mới và giữ kết quả holdout cũ. Runtime chưa đổi. Bước tiếp theo là thử xếp hạng theo từng vế khi phạm vi mở, rồi hợp nhất để một vế có nhiều đoạn sát từ khóa không chiếm cả ba vị trí.

Đã kiểm tra SHA-256 của hai bộ, đối chiếu thứ hạng và điểm của 31 câu gốc ở cả ba biến thể cũ, chạy lặp bộ L cho JSON giống nhau, kiểm tra các ca mở phạm vi và chạy guard kiến trúc. PostgreSQL kiểm thử đã dừng.

[JSON từng ca và cấu hình](KN_UTS_VLC_V1_R0_CLAUSE_V5_RESULTS.json) · Bộ chạy.

## Nhật ký thay đổi

- `scripts/evaluate_kn_r0.py` → `covered_clause_focus_ids`, `retrieval_query` và CLI → thêm biến thể ngoại tuyến kiểm tra độ bao phủ từng vế.
- `data/reference/kn_uts_vlc_r0_clause*_v5/` → truy vấn, qrels, manifest → khóa hai tập có dấu và không dấu.
- `reports/KN_UTS_VLC_V1_R0_CLAUSE_V5*` → báo cáo và JSON → lưu kết quả đối chiếu và bằng chứng hồi quy.
