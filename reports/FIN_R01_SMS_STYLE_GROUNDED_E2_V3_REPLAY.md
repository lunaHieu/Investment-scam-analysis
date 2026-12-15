# FIN_R01 — Kết quả ngoại tuyến trên 12 ca mô phỏng E2 v3

Ngày 14/12/2026. Chạy trên 12 tình huống tiếng Việt có nhãn đã duyệt và được khóa trước lần chạy. Bộ trích trực tiếp và bộ trích liên kết nhiều câu của FIN_R01 đều dùng nguyên văn mỗi ca. Detector giữ nguyên trong lúc chạy và chẩn đoán. [Phiếu nhãn đã duyệt](FIN_R01_SMS_STYLE_GROUNDED_E2_V3_REVIEW.md)

| Nhãn đã duyệt | Số ca | Trả PRESENT | Trả UNKNOWN | Trả NO_RESULT |
| --- | ---: | ---: | ---: | ---: |
| PRESENT | 4 | 0 | 0 | 4 |
| UNKNOWN | 4 | 0 | 0 | 4 |
| ABSENT | 4 | 0 | 0 | 4 |

**4/12 ca khớp kỳ vọng, 8 ca lệch.** Hai bộ trích thống nhất và trả rỗng trên cả tập. Bốn lời hứa đủ dữ kiện bị bỏ sót và bốn ca thiếu dữ kiện chưa trả UNKNOWN. Các ca loại trừ không phát tín hiệu, nhưng vì detector trả rỗng cả tập nên số báo nhầm bằng 0 chưa cho biết khả năng phân biệt. Đầu ra rỗng ở mọi ca cũng đồng nghĩa không có tỷ lệ, kỳ tính, kỳ trả hay đoạn bằng chứng được trích để đối chiếu. Kết quả máy đọc được

## Từng ca còn lệch

| Mã ca | Kỳ vọng đã duyệt | Thực tế ở cả hai bộ trích | Nguyên nhân |
| --- | --- | --- | --- |
| R01-SIM-EXT-01 | PRESENT, 2,6% mỗi quý, chi vào cuối tháng | NO_RESULT | Câu mở đầu về dòng tiền đứng riêng. Câu chứa “ghi mức cố định” và câu lịch trả độc lập không khớp các mẫu lời hứa và dữ kiện hiện tại. |
| R01-SIM-EXT-02 | PRESENT, tổng 4,4% trong 8 tháng | NO_RESULT | Cam kết nằm trong câu dẫn điều khoản, với “tổng lợi nhuận” và “8 tháng đầu”. Câu thời hạn giữ vốn 12 tháng cũng ngoài các mẫu dữ kiện hiện có. |
| R01-SIM-EXT-03 | PRESENT, khoảng 1,2–1,6% mỗi tuần của S22 | NO_RESULT | Mẫu không nhận lời của “bên mình” với tỷ lệ đứng trước từ “lợi nhuận”. Câu về kỳ hạn 9 tháng gọi S29 theo cách viết riêng, cũng không khớp mẫu dữ kiện. |
| R01-SIM-EXT-04 | PRESENT, 7,2% mỗi năm nếu giữ vốn đủ 12 tháng | NO_RESULT | Lời hứa được đặt sau cấu trúc “Với khoản …, nếu … thì …”. Bộ trích chưa nhận dạng mẫu có điều kiện đặt trước cam kết. |
| R01-SIM-EXT-05 | UNKNOWN, có bảo đảm nhưng thiếu tỷ lệ và kỳ tính | NO_RESULT | Cụm “bảo đảm có lợi nhuận đều đặn” trong thư chào và câu hẹn ghi mức lãi trong phụ lục chưa nằm trong mẫu nhận quan sát từng phần. |
| R01-SIM-EXT-06 | UNKNOWN, có 6,4% mỗi quý, chưa rõ bảo đảm | NO_RESULT | Mức lãi nằm trong mô tả bảng giới thiệu, còn sự mơ hồ về bảo đảm nằm ở câu sau. Hai câu không khớp mẫu nhận tỷ lệ hoặc mẫu UNKNOWN toàn đoạn. |
| R01-SIM-EXT-07 | UNKNOWN, có 5,8% và lịch trả hàng tháng, thiếu kỳ tính | NO_RESULT | Mẫu nhận lời hứa trực tiếp chưa nhận tổ hợp “bên mời … cho khoản …”. Nhịp trả đứng thành một câu riêng cũng chưa được nối vào lời hứa. |
| R01-SIM-EXT-08 | UNKNOWN, hứa giá token tăng 45% khi niêm yết, thiếu kỳ tính | NO_RESULT | Cấu trúc “hứa giá sẽ tăng” chưa có trong nhóm câu sinh lời được trích. Mốc niêm yết là sự kiện và đoạn sau không cung cấp kỳ tính. |

Chẩn đoán tách câu cho thấy không có câu nào trong tám ca lệch khớp mẫu lời hứa hoặc mẫu dữ kiện tường minh. Không ca nào trong tám ca khớp nhánh `UNKNOWN` toàn đoạn. Bộ trích liên kết dừng khi gặp câu ngoài mẫu. Mã bộ trích

## Chạy lại

```powershell
$env:PYTHONPATH = 'src'
python scripts/evaluate_fin_return_sms.py reports/local/fin-r01-independent-alternative/fin_r01_vi_sms_style_grounded_e2_v3_approved.json
```

Tệp JSON kết quả ghi SHA-256 của tập đã duyệt và bộ trích. Lần này chỉ chạy đánh giá trên tập mô phỏng, giữ nguyên mã và nhãn. Đầu việc tiếp theo là tạo cặp đối chứng cho lời hứa có điều kiện và lịch trả đứng ở câu riêng, giữ nguyên tập này để so kết quả trước và sau.
