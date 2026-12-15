# KN UTS_VLC v1 · Truy xuất và hợp nhất theo từng vế

Ngày đánh giá 15/12/2026. Chọn **`fusion` cho đánh giá ngoại tuyến**. Tất cả tiêu chí đã duyệt đều đạt. Kết quả này đánh giá việc chọn đoạn căn cứ từ kho KN, chưa đánh giá câu trả lời hoàn chỉnh của Agent. Runtime chưa đổi.

## Cách truy xuất

Khi câu hỏi có nhiều vế độc lập và bộ chọn hiện tại chưa xác định được trọn tập điều, PostgreSQL tìm ứng viên cho mỗi vế trong cùng một lượt chạy. Vế gắn được với điều khoản cụ thể ưu tiên điều đó. Vế chưa gắn được vẫn có ứng viên theo từ khóa. Kết quả hợp nhất giữ tối đa ba đoạn khác nhau, ưu tiên ứng viên đầu tiên của mỗi vế rồi bổ sung điều thứ hai nếu một vế đã được gắn với nhiều điều. Bản mới giữ cách truy xuất hiện tại đối với cụm điều đã xác định trọn vẹn và các câu không cần tách.

Kết quả chẩn đoán ghi ứng viên theo từng vế nhận diện được, vế thiếu ứng viên và lý do thiếu dữ liệu khi xác định được. Trạng thái có ứng viên chỉ cho biết hệ thống đã lấy được đoạn. Mức độ đúng và đủ được đối chiếu riêng với tập nhãn.

## Đánh giá trên tập 32 câu

[Tập xác nhận đã khóa](../data/reference/kn_uts_vlc_r0_fusion_v6/manifest.json) có 24 câu có căn cứ, trong đó 18 câu cần nhiều văn bản và 22 câu cần nhiều điều. Tám câu còn lại yêu cầu dữ liệu ngoài kho. Bộ câu và nhãn được khóa trước lượt chạy xác nhận. Tất cả sửa đổi chỉ dùng các tập trước. SHA-256 của bộ chạy được ghi lại sau khi đạt các ca hồi quy ưu tiên, trước khi xem kết quả tập 32. Nhãn do Codex soạn trên bộ KN đóng băng và chưa có người thứ hai rà độc lập.

| Chỉ số | R0 gốc | Hiện tại `clause` | Mới `fusion` |
| --- | ---: | ---: | ---: |
| Đủ căn cứ | 14/24 | 20/24 | **23/24** |
| Đủ căn cứ khi cần nhiều văn bản | 8/18 | 15/18 | **17/18** |
| Đủ căn cứ khi cần nhiều điều | 12/22 | 18/22 | **21/22** |
| Điều đúng đứng đầu | 21/24 | 24/24 | **24/24** |
| Nhận ra kho thiếu căn cứ | 5/8 | 8/8 | **8/8** |
| Số câu kèm ít nhất một đối chứng âm | 11 | 5 | **0** |

Mức đủ căn cứ liên văn bản là 17/18, tương đương 94,4%, vượt ngưỡng 90%. Mức đủ căn cứ chung vượt ngưỡng 22/24 và cao hơn cấu hình hiện tại. Nhận ra thiếu căn cứ vượt ngưỡng 7/8. Số câu kèm đối chứng âm giảm từ 5 xuống 0. Các lượt dùng cùng 26 đoạn KN, PostgreSQL 17.12, ngưỡng 1,60 suy ra từ tập validation cũ và ngân sách ba đoạn.

## Hồi quy ưu tiên

| Ca | Căn cứ bản mới trả |
| --- | --- |
| L02 | Điều 10 Luật Giao dịch điện tử về giá trị như bản gốc, cùng Điều 87 Bộ luật Tố tụng hình sự về nguồn chứng cứ. |
| K04 | Điều 46 Luật Công nghiệp công nghệ số về tài sản số và Điều 131 Bộ luật Dân sự về hậu quả giao dịch vô hiệu. |
| K09 | Điều 46 Luật Công nghiệp công nghệ số được dẫn rõ, cùng Điều 145 Bộ luật Tố tụng hình sự về tiếp nhận tố giác. |
| J02 | Điều 51 Luật Đầu tư và Điều 134 Luật Chứng khoán. |
| J08 | Điều 87 Bộ luật Tố tụng hình sự và Điều 8 Luật Giao dịch điện tử. |
| J09 | Điều 145 Bộ luật Tố tụng hình sự và Điều 3 Luật Bảo vệ quyền lợi người tiêu dùng. |
| F03 | Điều 51 Luật Đầu tư và Điều 134 Luật Chứng khoán. |
| VLC-21, VLC-26, VLC-27 | Lần lượt chỉ trả Điều 134 Luật Chứng khoán, Điều 46 và Điều 47 Luật Công nghiệp công nghệ số. |

Holdout ban đầu giữ **14/14 đủ căn cứ**, **14/14 đúng hạng 1** và **5/5 nhận ra thiếu căn cứ**. Cả bảy tập hồi quy cũ trả đủ đoạn bắt buộc cho 101/101 câu có căn cứ và truy xuất rỗng ở 33/33 câu thiếu căn cứ. Các số này mô tả hồi quy, do đã dùng các bộ này để phát triển.

## Ca còn lệch

- **M04, tập 32 câu.** Câu hỏi dẫn Điều 46 rồi nhờ tìm nơi tiếp nhận tố giác. Bản mới chỉ trả Điều 46 Luật Công nghiệp công nghệ số và thiếu Điều 145 Bộ luật Tố tụng hình sự. Bộ tách bỏ qua cấu trúc “rồi tìm thêm căn cứ cho biết”, nên xem cả câu là một vế và ưu tiên trích dẫn đã nêu. Điều 145 có trong ứng viên chung ở hạng 3. Chẩn đoán theo vế cũng không đánh dấu phần bỏ sót ở ca này vì bộ tách chưa nhận ra vế thứ hai. Đây là ca thiếu điều duy nhất trong tập 32, không có ca trả dư đoạn hoặc báo có căn cứ trên câu thiếu dữ kiện.
- **K14, hồi quy không dấu.** Điều 99 đã có trong kết quả nhưng Điều 87 đứng trước. Danh sách “chữ viết, hình ảnh và âm thanh” vẫn nằm trong một câu và xếp hạng từ khóa ưu tiên nhầm điều về nguồn chứng cứ. Mức đủ căn cứ được giữ.
- **C02, tập xác nhận v1.** Điều 99 vẫn được trả, nhưng Điều 11 Luật Giao dịch điện tử đứng trước. Khi câu hỏi nói về ảnh chụp tin nhắn làm chứng cứ, cơ chế hợp nhất đưa ứng viên của vế khái quát lên trước điều về giá trị chứng cứ của dữ liệu điện tử. Bản `clause` trước đó đặt Điều 99 đứng đầu ở ca này.

Cấu hình được chọn đủ điều kiện để chuyển sang chuẩn bị tích hợp Agent ở bước sau. Giữ M04 làm ca hồi quy cho bộ tách, tập trung vào ranh giới sau cụm yêu cầu tìm căn cứ khi câu đã có số điều.

## Xác minh và bàn giao

Đã so thực tế đủ 31 thứ hạng và điểm của R0 và `clause` với các kết quả đã lưu. Hai lần chạy `fusion` trên bộ 32 câu cho JSON giống nhau theo SHA-256. Đối chứng riêng kiểm tra một câu có vế hỏi định nghĩa và vế hỏi biểu phí riêng của app vẫn giữ căn cứ cho vế định nghĩa và báo thiếu nguồn ở vế biểu phí. Một câu thử bốn vế với ngân sách ba đoạn đánh dấu đúng một vế chưa có ứng viên trong kết quả. Guard kiến trúc Python đã chạy và PostgreSQL thử nghiệm đã dừng.

Bộ chạy · [Truy vấn và nhãn](../data/reference/kn_uts_vlc_r0_fusion_v6/manifest.json) · [JSON đối chiếu từng câu](KN_UTS_VLC_V1_R0_FUSION_V6_RESULTS.json).

Để chạy lại, dùng bộ chạy với `--variant baseline`, `--variant clause` hoặc `--variant fusion`, cùng `--confirmation data/reference/kn_uts_vlc_r0_fusion_v6` và kho `data/reference/kn_uts_vlc_v1`. Kết quả thô của lượt này ở `reports/local/kn-r0-fusion-v6/`.

## Nhật ký thay đổi

- `scripts/evaluate_kn_r0.py` → `fusion_queries`, `fusion_clause_ids`, `fused_evidence` và CLI → truy xuất theo từng vế, hợp nhất và ghi trạng thái ứng viên.
- `data/reference/kn_uts_vlc_r0_fusion_v6/` → truy vấn, qrels và manifest → khóa 32 ca xác nhận.
- `reports/KN_UTS_VLC_V1_R0_FUSION_V6*` → báo cáo và JSON → lưu đối chiếu ba cấu hình, trạng thái ngưỡng và kết quả từng ca.
