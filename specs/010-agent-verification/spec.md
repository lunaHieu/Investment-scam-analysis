# 010 · Xác minh ngữ cảnh hồ sơ đầu tư

Ngày 16/12/2026 · **Đã duyệt B cho V1–V3 ngoại tuyến** · U02, FR-006. Mục tiêu là cho người dùng bổ sung điều còn thiếu, xem nguồn từng dữ kiện và sửa câu trả lời mà vẫn đối chiếu được kết quả phân tích ban đầu.

## Quyết định theo ADD-06

| Lựa chọn | Ví dụ P1 = 0,60, phát sinh một yêu cầu đóng phí để rút | Hệ quả |
| --- | --- | --- |
| A · Giữ [ADD-01 §5](../../docs/baseline/01_QUYET_DINH_THONG_NHAT.md) | min(1, max(P1, P1 + tổng delta)) = 0,80 | Khớp sàn điểm trong DB cũ. Hai hồ sơ có cùng dữ kiện bổ sung cho hai giá trị khác nhau nếu P1 khác nhau. Dễ bị đọc thành xác suất đã cập nhật. |
| **B · Đã duyệt theo [Agent v4.1 §3](../../docs/specs/eng01/v4.1/docs_md/ENG01_08_Agent_and_Orchestrator_v4.1.md)** | P1 vẫn 0,60. Chỉ số ngữ cảnh riêng là 0,20. | Cùng dữ kiện bổ sung cho cùng chỉ số. Cần bản ghi và hợp đồng riêng. Giao diện ưu tiên mô tả dấu hiệu và nguồn, không hiển thị phần trăm hay mức rủi ro tổng hợp. |

Đã duyệt **B cho thử nghiệm ngoại tuyến**, gồm công thức, quy tắc thiếu dữ kiện và phạm vi dưới đây. Phiên bản `ctx-index-pilot-1` dùng kiểu `heuristic_context_index`. v4.1 quy định tính độc lập. Bảng trọng số dưới đây là lựa chọn thử nghiệm của dự án, chưa được hiệu chỉnh. [ADD-06](../../docs/baseline/06_AGENT_CONTEXT_PILOT.md) chỉ thay cách tính ADD-01 trong thử nghiệm này. Analyze vẫn trả P2 null. API verify thử nghiệm trả chỉ số khi chủ hồ sơ có quyền và cờ được bật. Không bật CTX, sửa schema hay triển khai ML.

## Quy tắc của B

1. Chỉ xét hồ sơ đầu tư còn hiệu lực, đúng chủ thể, đúng request, input_revision và P1. Giữ cổng ADD-01 cho fixture có điểm hợp lệ thỏa 0,35 ≤ P1 < 0,85 hoặc ABSTAINED có thể bổ sung ngữ cảnh. Loại ngoài phạm vi, lỗi và thiếu artifact. Không tạo P1 giả trong dịch vụ. Các mốc này chưa được kiểm định cho phát hành.
2. Dùng [ADD-05 §3](../../docs/baseline/05_NANG_CAP_RULEBASE.md). Ghép theo concept, đối tượng, sự kiện và phạm vi thời gian của cùng hồ sơ. Giữ fact_id ổn định qua lần sửa. Không nối hai khoản khác nhau. Bỏ câu đã đủ dữ kiện, chỉ hỏi thuộc tính còn thiếu khi xác định được đối tượng. Nếu còn nhiều đối tượng ngang nhau, ghi lý do và bỏ qua. Chọn tối đa ba mã khác nhau theo thứ tự đề xuất trong bảng rồi ghim danh sách, phiên bản câu hỏi và chính sách. Không bổ sung câu thứ tư khi sửa hoặc bỏ qua.
3. Tính lại từ câu trả lời hiện hành. Mỗi fact mới đủ điều kiện chỉ đóng góp một lần. Cùng bằng chứng qua nhiều nguồn, fact đã biết, mâu thuẫn chưa giải quyết hoặc chỉ xác nhận lại thì đóng góp 0. Giữ cả hai nguồn khi mâu thuẫn. Một slot bổ sung chỉ được tính khi lần đầu làm đủ điều kiện của thẻ. Không suy lời khai thành xác minh độc lập.
4. Nếu P1 có điểm và có ít nhất một câu YES/NO đủ rõ, `context_index = min(1, tổng đóng góp)` bằng cách cộng số nguyên theo đơn vị 0,01 rồi chia 100. P1 chỉ là tham chiếu. Nếu toàn bộ câu còn thiếu, mâu thuẫn, UNKNOWN hoặc SKIPPED thì P2 null. Câu phủ định rõ có thể cho 0, nghĩa là chưa ghi nhận thêm tín hiệu. ABSTAINED luôn P2 null, kể cả khi đã có lời khai. Chỉ lưu fact và hướng dẫn ở nhánh này. Không đổi quyết định P1, quota, nhãn hoặc ngưỡng cảnh báo.

## Ngân hàng câu hỏi thử nghiệm

Đối chiếu [7 thẻ CTX](../../docs/rulebase/v0.2/). Mỗi câu chỉ áp dụng cho khoản đang xét. Mã rút gọn R07 tương ứng CTX_R07. YES/NO dưới đây là đóng góp khi đã qua các điều kiện trên. UNKNOWN là chưa rõ, SKIPPED là chủ động bỏ qua, cả hai đóng góp 0 và vẫn thiếu thông tin. Câu chưa hỏi không tạo observation.

| Mã | Câu hỏi khi còn thiếu dữ kiện | Thuộc tính cần đối chiếu | YES | NO |
| --- | --- | --- | --- | --- |
| R07 | Bên mời có yêu cầu bạn nộp thêm phí hoặc thuế thì mới cho rút tiền không? | additional_payment, conditional_link | 0,20 | 0 |
| R06 | Họ có yêu cầu chuyển tiền đầu tư vào tài khoản cá nhân hoặc bên thứ ba không? | recipient_claim, recipient_basis | 0,18 | 0 |
| R02 | Họ có hứa bảo toàn vốn hoặc bù lỗ ngoài hợp đồng không? | guarantee_scope, contractual_basis | 0,15 | 0 |
| R03 | Họ có yêu cầu cài ứng dụng đầu tư từ ngoài kho ứng dụng chính thức không? | investment_app, installation_route | 0,18 | 0 |
| R04 | Họ có ép bạn nạp tiền ngay hoặc trước hạn gấp không? | deposit_request, pressure_or_deadline | 0,12 | 0 |
| R01 | Lời mời này đến từ nhóm kín hoặc tài khoản lạ phải không? | contact_origin, group_or_contact_role | 0,10 | 0 |
| R05 | Bạn đã đối chiếu giấy phép của đơn vị cho sản phẩm này với nguồn chính thức chưa? | entity, jurisdiction, product_scope, independent_reference, checked_at | 0 | 0,05 |

R02 khi đã biết lời hứa chỉ hỏi “Lời hứa này có nằm ngoài hợp đồng không?”. Bảo đảm lợi nhuận đơn thuần chưa đủ kết luận bảo toàn vốn. R05 chỉ hỏi khi xác định được đơn vị, sản phẩm và phạm vi cấp phép. NO ghi nhận chưa kiểm tra, không kết luận thiếu giấy phép. YES tự khai chưa chứng minh nguồn hoặc thời điểm. Trong B, loại bỏ delta âm của A, kể cả với đối chiếu chính thức. Ghi căn cứ độc lập riêng. Nếu đã có một phần hồ sơ đối chiếu, chỉ thiếu nguồn hoặc thời điểm, loại câu hỏi có/không với mã INCOMPLETE_CHECK. Giữ thiếu dữ kiện vì câu này không thu được tài liệu hay thời điểm.

## Ví dụ nghiệm thu

Với P1 = 0,60, R07 YES và R06 YES cho 0,38. Sửa R07 thành UNKNOWN còn 0,18. Sửa R06 thành NO còn 0. Nếu tiếp tục đổi R06 thành SKIPPED thì P2 null. Lặp cùng chuỗi trên P1 = 0,40 cho cùng dãy chỉ số. Không dùng chỉ số để so hạng hồ sơ có bộ câu hỏi khác nhau.

Xem [thiết kế và khoảng cách triển khai](plan.md) và [tiêu chí nghiệm thu](tasks.md).
