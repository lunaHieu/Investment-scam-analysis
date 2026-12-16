# Hướng dẫn nhãn FIN03/04 — independent-e2-v1

Nguồn là ca do agent dự án soạn mới, không chứa tin nhắn thật. Hai rule cards FIN_R03/FIN_R04 v0.2 là căn cứ gán nhãn, không dùng output detector. Reviewer độc lập: PENDING. Tập không đại diện phân bố vận hành.

## Đơn vị và nhãn

Một record là toàn bộ đoạn TEXT, một luật đích và snapshot hoàn chỉnh. Câu sau có thể thu hồi hoặc đính chính chỉ dẫn trước. Không trộn các nguồn hoặc khoản chưa được liên kết. Vai trò/người nhận là lời tự khai, không xác minh nhân thân, pháp lý hay tài khoản.

PRESENT: có hành vi theo rule card và đủ slot, trong lời mời/phát ngôn trực tiếp còn hiệu lực. FIN03 gồm đầu tư + bên mời + ủy thác hoặc chỉ dẫn đặt lệnh. FIN04 gồm yêu cầu thanh toán + khoản đầu tư + người nhận + căn cứ được khai là cá nhân/bên thứ ba. Đây là observation, không nhãn scam.

ABSENT: đoạn đủ phạm vi để loại trừ observation trực tiếp đang xét: phủ định, lời mời đã hủy, kịch bản/cảnh báo/trích dẫn, tham khảo không bắt đặt lệnh, mua hàng ngoài đầu tư hoặc tài khoản được khai là công ty. Chỉ áp dụng đoạn và luật đích, không kết luận an toàn.

UNKNOWN: thiếu slot, chưa rõ lời mời hay ví dụ, khoản, người mời, căn cứ loại người nhận, hoặc quyền chưa xác nhận. Không dùng tên/số tài khoản/nhóm kín/AI để điền slot. Missing assertion_scope là thiếu ngữ cảnh xác nhận phát ngôn, dù từ chỉ hành vi đã xuất hiện.

## Evidence

Locator [start,end) theo code point trên nguyên văn, source_id=text. Slot có locator riêng; UNKNOWN giữ slot đã có và missing_slots. ABSENT/UNKNOWN cũng có căn cứ cho review. Hợp các evidence là vùng cần thiết; NFD/emoji vẫn theo chuỗi gốc. Phát đúng luật và bằng chứng là hai kiểm tra riêng.

robustness_ascii/robustness_nfd cùng họ ngữ pháp pilot, chỉ kiểm Unicode/không dấu, không gọi là template mới. Ca phủ định/thu hồi cố ý dùng lại tiền đề để kiểm phạm vi; không coi cặp phụ thuộc là prevalence.

## So sánh pilot

Pilot chỉ trả observation hoặc rỗng, chưa có verdict ba trạng thái. PRESENT cần quan sát; ABSENT/UNKNOWN không được khẳng định PRESENT. UNKNOWN không sinh quan sát ghi WITHHELD_ONLY, không gọi là nhận ra UNKNOWN. Báo riêng thiếu khả năng verdict UNKNOWN của detector.

Báo số bỏ sót, quan sát không được phép theo ngữ cảnh, thiếu span và exact-evidence. Không suy precision/recall vận hành hoặc CI thực địa từ tập tổng hợp chủ đích. Không sửa detector/nhãn theo tập đã mở. Block sửa sau phải dùng dev mới và confirmation mới.
