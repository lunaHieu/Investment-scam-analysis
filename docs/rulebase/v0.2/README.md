# Rule cards 0.2 — bản thiết kế

Ngày 14/12/2026. 9 FIN/URL + 7 observation + 4 relation + 7 CTX. Tất cả DEFINITION_ONLY/disabled; chưa có detector được nghiệm thu.

Xem [ADD-05](../../baseline/05_NANG_CAP_RULEBASE.md), [nguồn](../../research/2026-12-14-rulebase-sources.md) và [protocol đánh giá](EVALUATION.md).

| ID | Mô tả | Vai trò |
| --- | --- | --- |
| [FIN_R01](FIN_R01.md) | Cam kết lợi nhuận cố định phi thực tế | CANDIDATE_SIGNAL |
| [FIN_R02](FIN_R02.md) | Cam kết bảo toàn vốn hoặc bao lỗ | CANDIDATE_SIGNAL |
| [FIN_R03](FIN_R03.md) | Kéo vốn hoặc ủy thác nhóm kín | CANDIDATE_SIGNAL |
| [FIN_R04](FIN_R04.md) | Chuyển tiền vào tài khoản cá nhân | CANDIDATE_SIGNAL |
| [FIN_R05](FIN_R05.md) | Thu phí hoặc thuế trước khi cho rút | CANDIDATE_SIGNAL |
| [URL_R01](URL_R01.md) | Giả mạo thương hiệu/tên miền | CANDIDATE_SIGNAL |
| [URL_R02](URL_R02.md) | TLD và ngữ cảnh tài chính | SUPPORT_ONLY |
| [URL_R03](URL_R03.md) | Cấu trúc subdomain bất thường | SUPPORT_ONLY |
| [URL_R04](URL_R04.md) | Liên kết rút gọn trong lời mời | SUPPORT_ONLY |
| [OBS_R01](OBS_R01.md) | Cam kết về khả năng và điều kiện rút tiền | OBSERVATION_ONLY |
| [OBS_R02](OBS_R02.md) | Thúc ép nạp thêm vốn hoặc đặt hạn chót | OBSERVATION_ONLY |
| [OBS_R03](OBS_R03.md) | Yêu cầu cài ứng dụng đầu tư và tuyến cài đặt | OBSERVATION_ONLY |
| [OBS_R04](OBS_R04.md) | Tự nhận danh tính tổ chức/chuyên gia | OBSERVATION_ONLY |
| [OBS_R05](OBS_R05.md) | Dùng lợi nhuận hiển thị/lời chứng thực để chào mời | OBSERVATION_ONLY |
| [OBS_R06](OBS_R06.md) | Người dùng khai đã nhận khoản rút tiền | OBSERVATION_ONLY |
| [OBS_R07](OBS_R07.md) | Đề nghị thu hồi khoản đầu tư với điều kiện trả trước | OBSERVATION_ONLY |
| [REL_R01](REL_R01.md) | Điều kiện rút được hứa trước khác yêu cầu trả thêm về sau | RELATION_ONLY |
| [REL_R02](REL_R02.md) | Khai nhận khoản rút rồi xuất hiện yêu cầu nạp vốn lớn hơn | RELATION_ONLY |
| [REL_R03](REL_R03.md) | Thông tin tổ chức được tự nhận và quan hệ người nhận tiền cần đối chiếu | RELATION_ONLY |
| [REL_R04](REL_R04.md) | Lặp yêu cầu trả thêm sau các lần rút bị báo chặn | RELATION_ONLY |
| [CTX_R01](CTX_R01.md) | Mời chào qua nhóm kín hoặc tài khoản lạ | GAP_FILLING_ONLY |
| [CTX_R02](CTX_R02.md) | Hứa bảo đảm/bao lỗ ngoài hợp đồng | GAP_FILLING_ONLY |
| [CTX_R03](CTX_R03.md) | Yêu cầu cài app ngoài kho | GAP_FILLING_ONLY |
| [CTX_R04](CTX_R04.md) | Thúc ép nạp tiền | GAP_FILLING_ONLY |
| [CTX_R05](CTX_R05.md) | Đã kiểm tra giấy phép chưa? | GAP_FILLING_ONLY |
| [CTX_R06](CTX_R06.md) | Yêu cầu chuyển tiền cá nhân/bên thứ ba | GAP_FILLING_ONLY |
| [CTX_R07](CTX_R07.md) | Phí/thuế trước khi rút | GAP_FILLING_ONLY |
