# FIN_R01 — Lời hứa gắn với mô tả sản phẩm

Ngày 14/12/2026. Bộ trích bổ sung mẫu lời hứa định lượng gắn trực tiếp với mô tả khoản đầu tư, chẳng hạn dự án, quỹ, hợp đồng góp vốn hoặc căn hộ nghỉ dưỡng. Mẫu giữ nguyên tỷ lệ, kỳ tính và đoạn nguồn. Các cụm mô tả lịch sử, dự báo, cảnh báo, điều kiện đổi khoản và lời hứa trong ví dụ có ca loại trừ riêng.

## Kết quả

| Tập | PRESENT đúng | UNKNOWN đúng | Ca loại trừ không phát tín hiệu | Sai lệch |
| --- | ---: | ---: | ---: | --- |
| 22 SMS đã duyệt | 4/4 | 0/8 | 10/10 | 8 ca cần UNKNOWN trả rỗng |
| 14 SMS mới, nhãn sơ bộ khóa | Không có ca dương tính | 0/1 | 13/13 | 1 ca cần UNKNOWN trả rỗng |

Hai entry point trả cùng trạng thái cho 36 ca. Trên tập 22 SMS đã duyệt, lần trước bỏ sót cả 4 ca PRESENT. Cả 4 hiện có kết quả đúng tỷ lệ, kỳ tính và đoạn bằng chứng trong hồi quy. Không có ca phát nhầm PRESENT ở hai tập. [Lần chạy trước](FIN_R01_SMS_REPLAY_V1.md) · Kết quả 22 ca chạy lại · Kết quả 14 ca mới

| Ca từng bỏ sót | Tỷ lệ và kỳ tính phục hồi |
| --- | --- |
| R01-SMS-01 | 30% theo tháng |
| R01-SMS-02 | 3% theo tuần |
| R01-SMS-03 | 25% theo năm |
| R01-SMS-04 | 15% theo năm |

## Từng ca còn lệch

Các ca dưới đây đều có nhãn dự kiến UNKNOWN và thực tế trả `NO_RESULT`. Không còn ca PRESENT bị bỏ sót trong tập 22 đã duyệt.

| Mã ca | Lý do |
| --- | --- |
| R01-SMS-05 | Lời chào nhân đôi sau một tuần chưa xác định từ “cam kết” bổ nghĩa cho bao lỗ hay mức sinh lời. Mẫu mới chờ tỷ lệ phần trăm gắn trực tiếp với lời hứa. |
| R01-SMS-06 | Nêu cổ tức trọn đời, thiếu cả tỷ lệ và kỳ tính. Nhánh đang có chưa giữ được quan sát thiếu tỷ lệ. |
| R01-SMS-07 | Nêu sinh lời mỗi ngày, thiếu tỷ lệ phần trăm. |
| R01-SMS-08 | Hứa trả cả lãi lẫn gốc hàng tháng, thiếu tỷ lệ và kỳ tính. Hàng tháng là nhịp trả. |
| R01-SMS-09 | Nêu mức 2%/ngày như mô tả hợp đồng, thiếu lời bảo đảm đủ rõ để gắn với tỷ lệ. Điều kiện rút sau 30 ngày đứng riêng. |
| R01-SMS-10 | Hứa giá trị tài sản gấp mười lần sau IPO. Bội số và mốc sự kiện chưa được biểu diễn như tỷ lệ phần trăm có kỳ tính. |
| R01-SMS-11 | Nêu lợi tức dài hạn nhưng thiếu mức định lượng và kỳ tính cụ thể. |
| R01-SMS-12 | Rao mức lãi 20–30%/tháng cho nhóm đầu tư, chưa rõ cam kết. Bộ trích chưa trả quan sát từng phần cho kiểu quảng bá này. |
| R01-SMS-NEW-09 | Thông báo hồ sơ ủy thác chạy bot sinh lời được duyệt, thiếu tỷ lệ, kỳ tính và căn cứ bảo đảm. Bộ trích hiện chưa giữ dạng mô tả lợi ích này ở UNKNOWN. |

## Nguồn và tái lập

Tập mới gồm 14 SMS từ cùng bản phát hành CC BY 4.0. Dòng nguồn khác với tập 22. Loại cả các dòng gần trùng theo Jaccard cụm ba từ ở ngưỡng 0,65 trên văn bản đã che. Nhãn và đoạn quyết định do Codex gán sơ bộ và khóa trước khi sửa bộ trích. Mã băm tập mới là `6a1282c0a54de89994436753812a2f2ded8a4c8c2760ab052aa9f0a9ea4c21e8`. Tập mới chưa có ca dương tính và chưa được người thứ hai rà. Kết quả trên tập này chỉ kiểm tra báo nhầm và cách xử lý trường hợp thiếu dữ kiện. [Nguồn phát hành đã chốt](https://github.com/trannguyenthaituan251209/vietnamese_sms_dataset/blob/464a028878023598e16f2f344ee36f7d5d74257f/README.md) · [Hồ sơ tập SMS đã duyệt](FIN_R01_NATURAL_SMS_REVIEW.md)

Dữ liệu SMS đã che vẫn nằm trong thư mục cục bộ được bỏ qua bởi Git. Bốn ca hồi quy theo văn bản đã duyệt chạy khi có tệp cục bộ. Ca tổng hợp trong repo kiểm tra cùng nhóm cấu trúc, ngữ cảnh loại trừ và khoảng nguồn. Kiểm tra kiến trúc đạt. Suite có 428 test không tích hợp đạt và 20 ca tích hợp ngoài lần chạy. Tập E2 liên kết đạt 16/16 khi chạy lại và tập chọn mốc đạt 24/24.

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONUTF8 = '1'
python scripts/evaluate_fin_return_sms.py reports/local/fin-r01-natural-v1/fin_r01_vi_sms_natural_v1_approved.json
python scripts/evaluate_fin_return_sms.py --locked-draft reports/local/fin-r01-natural-v1/fin_r01_vi_sms_new_v2_locked.json
```

- Bộ trích bổ sung mẫu câu mô tả sản phẩm và giữ khoảng bằng chứng.
- Hồi quy khôi phục cả bốn ca đã duyệt và kiểm tra loại trừ lịch sử, dự báo, ví dụ và đổi phạm vi.
- Trình chạy SMS bổ sung chế độ đọc nhãn sơ bộ khóa với cờ riêng. Chế độ mặc định tiếp tục đòi bản đã duyệt.

FIN_R01 vẫn ở chế độ thí điểm. Đầu việc tiếp theo là thiết kế đầu ra UNKNOWN cho lời chào thiếu tỷ lệ hoặc chưa rõ tính bảo đảm, rồi kiểm thử với lãi vay, hoa hồng và số liệu quá khứ.
