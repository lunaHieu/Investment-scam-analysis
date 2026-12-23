# 2 · Danh mục điều kiện v0.3

[Trang duyệt](README.md) · [Quy ước chung](01-architecture.md) · [Điểm và kịch bản](03-policy.md)

Các mã dưới đây có triển khai thử ngoại tuyến theo [báo cáo bàn giao](../../../reports/CORE_020_DE_ACCEPTANCE.md). Chưa đủ điều kiện bật vận hành. Dấu + trong cột điều kiện nghĩa là đồng thời. Áp dụng cho từng sự kiện trong phạm vi đầu tư. Phải có locator cho từng trường bắt buộc, bao gồm đoạn đổi phạm vi, phủ định hoặc hủy. Cột cuối ghi ngoại lệ và phần chưa đủ để kết luận. Các điều kiện thiếu còn lại mặc định UNKNOWN. Điểm đơn bằng 0 trừ khi ghi rõ ở chính sách. [Thẻ v0.2](../v0.2/README.md) giữ nguyên lịch sử.

## 2.1 FIN · Hành vi tài chính

| Mã và hành vi | Điều kiện kích hoạt | Phản chứng, thiếu dữ kiện và giới hạn |
|---|---|---|
| FIN_R01 · Bảo đảm lợi nhuận | Bên mời + khoản + lời bảo đảm + tỷ lệ hoặc khoảng + kỳ tính cùng lời hứa | Loại lãi vay, hoa hồng tuyển người, lợi nhuận quá khứ và dự báo rõ. Thiếu tỷ lệ, kỳ hoặc cam kết thì UNKNOWN. Lưu kỳ trả, ngày trả, kỳ hạn, cơ sở và loại sản phẩm riêng. Không suy bất thường từ mức lãi nếu chưa duyệt mốc so sánh. |
| FIN_R02 · Bảo toàn vốn | Chính bên mời + khoản + cam kết hoàn vốn, bù lỗ hoặc chịu thiệt hại cho người tham gia | Loại phủ định và mô tả bảo vệ có giới hạn hợp đồng rõ. Bị cắt điều kiện hoặc chưa rõ người chịu lỗ thì UNKNOWN. Không gán bảo toàn từ riêng lời hứa sinh lời. |
| FIN_R03 · Trao quyền hoặc chỉ đạo giao dịch | Bên mời + hành động đầu tư + giao quyền, đặt lệnh thay hoặc yêu cầu đặt lệnh theo chỉ đạo cụ thể | Loại chỉ học, nhóm kín, khuyến nghị tự quyết. Có thể ghi người nhận ủy thác khác bên mời, giữ quan hệ đại diện chưa rõ. Không suy thao túng giá. |
| FIN_R04 · Chỉ định tài khoản cá nhân hoặc bên thứ ba | Yêu cầu thanh toán + mục tiêu đầu tư + người nhận + phát ngôn xác định tài khoản cá nhân hoặc bên thứ ba | Tên riêng, số tài khoản hay mã ví đơn lẻ không đủ. Nếu công ty hoặc cá nhân đều được lựa chọn, ghi option, không kết luận bắt buộc. Nếu chỉ công ty và không có căn cứ bên thứ ba, loại nhánh này. |
| FIN_R05 · Trả thêm mới rút được · sửa | Bên yêu cầu + khoản đầu tư cần rút/mở khóa + nộp thêm từ ngoài số dư + quan hệ bắt buộc cùng khoản. Ghi phí, thuế, đặt cọc hoặc nộp bù | Loại khấu trừ, dịch vụ nhanh tùy chọn, ký quỹ mở vị thế và nạp để đầu tư thêm. Chưa rõ nộp ngoài hay khấu trừ thì hỏi CTX_R07. Không cần chứng minh đã nộp. |
| FIN_R06 · Thưởng theo vốn tuyến dưới · thử | Người hưởng + chương trình đầu tư + tuyển người + khoản góp vốn/mua gói của cấp gián tiếp làm phát sinh quyền lợi cho người hưởng | Loại ưu đãi mở tài khoản trực tiếp, giới thiệu một tầng hoặc thưởng bán hàng độc lập. Chỉ thấy F1/F2 thì UNKNOWN. Không suy Ponzi hoặc nguồn tiền chi trả thực. |
| FIN_R07 · Hướng dẫn khai sai với ngân hàng · thử | Bên mời + giao dịch đầu tư + chỉ dẫn trình bày sai mục đích với ngân hàng + bằng chứng về mục đích thực và sự khác biệt hoặc yêu cầu khai sai rõ ràng | Mã đối soát, giữ riêng tư thông thường, hướng dẫn khai đúng, cảnh báo trích lại đều không khớp. Chưa nối đúng giao dịch thì UNKNOWN. Cần kiểm tiếng Việt trước khi phát hành. |

Riêng R01 tiếp tục giữ [quy ước hiện hành](../v0.2/FIN_R01.md) về tỷ lệ và kỳ. R05 thay đổi phạm vi so với [thẻ cũ](../v0.2/FIN_R05.md) nên phải báo tách kết quả nhánh phí/thuế cũ và nhánh nộp bổ sung mới. R06 và R07 có thể hủy đề xuất nếu không chứng minh được giá trị tăng thêm.

## 2.2 OBS · Tình tiết có thể quan sát

| Mã | Điều kiện kích hoạt | Phản chứng hoặc hạn chế |
|---|---|---|
| OBS_R01 · Quyền rút | Người hứa + khoản + tuyên bố khả năng rút + điều kiện cụ thể hoặc nói rõ vô điều kiện | “Có thể rút” không tự chứng minh miễn phí hay rút mọi lúc. Điều kiện chưa đủ thì đánh dấu thiếu. |
| OBS_R02 · Thúc nạp | Người thúc + khoản + yêu cầu nạp + áp lực, hậu quả hoặc hạn chót cưỡng ép | Lịch công bố thông thường hoặc một chữ “ngay” không đủ. Không cần có khoản chuyển thành công. |
| OBS_R03 · Cài ứng dụng | Người yêu cầu + ứng dụng đầu tư + tuyến cài đặt được chỉ định | Chỉ nhắc app thì thiếu hành vi. Không kết luận malware từ APK hay an toàn từ kho chính thức. |
| OBS_R04 · Tự nhận vai trò | Người/trang + tổ chức được nêu + vai trò tự nhận | Logo, tên riêng, ảnh chứng nhận không xác minh được tư cách. Ghi CLAIMED. |
| OBS_R05 · Lợi nhuận làm chứng thực | Nguồn hiển thị hoặc người nói + số dư/lợi nhuận/lời chứng thực + dùng để mời chào | Loại báo cáo thuần túy. Không suy ảnh giả hoặc đã rút được tiền. |
| OBS_R06 · Khai đã nhận tiền | Người khai + khoản đầu tư + tuyên bố đã nhận khoản rút | Loại mới đặt lệnh, số dư trên màn hình hoặc lời hứa sẽ nhận. Giữ nguồn tự khai. |
| OBS_R07 · Mời thu hồi có trả trước | Người chào thu hồi + khoản đầu tư đã mất được khai + bắt buộc trả trước để thu hồi | Phân biệt nền tảng gốc yêu cầu mở khóa R05 và phí tư vấn không gắn thu hồi. |
| OBS_R08 · Suất đặc quyền · thử | Bên chào + tài sản + tuyên bố có quyền phân bổ suất hoặc mua ưu đãi nhờ quan hệ cụ thể | Chỉ nhắc IPO, ESOP, token hoặc giảm giá chưa đủ. Ghi bên cấp quyền để đối chiếu, không suy quyền đó giả. |
| OBS_R09 · Cản trở kiểm chứng · thử | Bên mời + giao dịch cụ thể + cấm hoặc ngăn liên hệ kênh độc lập để kiểm tra trước giao dịch | Loại bảo vệ thông tin cá nhân thông thường. Không tự coi lời dặn kín đáo là yêu cầu khai sai R07. |
| OBS_R10 · Đổi người nhận · thử | Hai chỉ dẫn thanh toán có thứ tự + cùng nghĩa vụ + tài khoản mới thay tài khoản cũ do bên yêu cầu chỉ định | Phân biệt phương án song song, khoản khác, sửa cách ghi cùng mã. Ghi riêng xác minh thay đổi, chưa xác minh không đồng nghĩa giả mạo. |

## 2.3 REL · Liên kết hành vi

Tất cả cần khóa khoản, liên kết vai, locator từng đầu mút và nguồn gốc. Dấu → yêu cầu thứ tự chứng minh được. Quan hệ không tự tạo điểm P1/P2.

| Mã | Điều kiện kích hoạt | Phản chứng hoặc hạn chế |
|---|---|---|
| REL_R01 · Đổi điều kiện rút | OBS_R01 → FIN_R05 của cùng bên/người đại diện, cùng quyền rút. Nghĩa vụ sau trái điều kiện ban đầu một cách rõ ràng | Khác sản phẩm, phiên bản hợp đồng không so được hoặc lời đầu im lặng về phí thì chưa đủ. Phí phù hợp điều kiện gốc không khớp. |
| REL_R02 · Rút rồi tăng vốn | OBS_R06 → yêu cầu nạp có số tiền lớn hơn khoản vừa khai nhận, cùng tiền tệ và khoản đầu tư, đúng vai | Không cần thúc ép. So số tiền bằng Decimal. Loại khoản mua hàng khác, thiếu tiền tệ hay mốc thì UNKNOWN. Không suy đã nạp. |
| REL_R03 · Mâu thuẫn thụ hưởng | OBS_R04 + chỉ định thanh toán cùng khoản + nguồn độc lập đúng đơn vị, thẩm quyền, phạm vi và thời điểm cho thấy bên nhận không phù hợp | Không đòi thứ tự. Khác tên hoặc không có tên trong danh sách chưa đầy đủ là UNKNOWN. Có đại diện hợp lệ đúng phạm vi thì loại. |
| REL_R04 · Đòi tiền lặp | Báo chặn rút → yêu cầu trả thêm A → báo vẫn bị chặn khi rút tiếp → yêu cầu B cùng khoản, cùng bên, khác nghĩa vụ | Nhắc lại A, tách tiền A thành đợt hoặc sao chép tin không tạo B. Không suy đã trả hay mất tiền. |

## 2.4 T · Giao dịch, tự tính từ bản ghi

Đối tượng xét là một yêu cầu chuyển có liên hệ đầu tư, định danh người chuyển, người nhận, khoản và thời điểm t. Dùng khóa ngân hàng + mã tài khoản giả định hoặc token ổn định đại diện cả cặp. Loại chính giao dịch đang xét. Giao dịch lịch sử phải cùng chủ, OUT, POSTED, chưa bị đảo tại t, phát sinh trước t và đã biết tại t. IN không chứng minh đã chuyển cho đối tác. Không có định danh hoặc giao dịch đích mơ hồ thì UNKNOWN.

| Mã | Điều kiện kích hoạt | Phản chứng hoặc hạn chế |
|---|---|---|
| T01 · Đã từng chuyển | Có ít nhất một giao dịch lịch sử hợp lệ cho đúng bên nhận | Có thể khớp dù lịch sử một phần. Không gọi là người nhận đáng tin, không trừ điểm. |
| T02 · Số tiền cao so với lịch sử | Số tiền yêu cầu ≥ 2,5 × trung vị chi hợp lệ của chủ trong [t−365 ngày,t), cùng tiền tệ, ít nhất 10 giao dịch, đủ độ phủ | Hệ số và cỡ mẫu là giả thuyết thử. Trung vị chẵn lấy trung bình hai số giữa. Thiếu bao phủ, trung vị không dương hoặc thiếu số tiền thì UNKNOWN. Không suy gian lận. |
| T03 · Chưa từng chuyển | Lịch sử đầy đủ từ lúc mở tài khoản đến t và không có giao dịch đi hợp lệ cho người nhận | Nếu có bằng chứng T01 thì T03 không khớp. Nếu không thấy và lịch sử thiếu thì cả hai UNKNOWN. Không dùng NOT T01 đơn thuần. |
| T04 · Trùng tham chiếu cảnh báo | Đúng cặp ngân hàng và tài khoản, bản ghi cảnh báo thuộc nguồn cho phép, còn hiệu lực, đúng phạm vi, chưa thu hồi | Chỉ so chính xác. Danh sách mock chỉ tạo kết quả demo. Thiếu danh sách hoặc hết hiệu lực thì UNKNOWN cho việc đối chiếu hiện tại. Không khớp không chứng minh an toàn. |
| T05 · Đích mới khác giao dịch trước | Có một giao dịch đi hợp lệ gần nhất gắn chắc cùng khoản và đối tác được chỉ định cho lần tiếp theo khác đích trước | Cần lịch sử đủ từ lần đó tới t để xác định gần nhất. Không so hai khoản khác nhau. T05 dựa vào giao dịch, OBS_R10 dựa vào hai chỉ dẫn. |
| T06 · Đã chuyển gần đây | Có giao dịch lịch sử đi cùng khoản, cùng bên nhận trong [t−7 ngày,t) và yêu cầu hiện tại là lần riêng | 7 ngày là cửa sổ thử. Một bản ghi dương đủ, nếu không thấy cần phủ đủ cửa sổ để phủ định. Không suy bị chặn rút từ số lần chuyển. |

T01–T04 giữ ý tưởng FIN19. T05–T06 là đề xuất cho ENG01. T01, T03, T06 có liên hệ logic, không được cộng như bằng chứng độc lập. T02 so lịch sử của chủ, không phải số tiền rút thử trong REL_R02. Nếu chỉ có cuộc trò chuyện thì bỏ tuyến T, không bịa lịch sử rỗng.

## 2.5 URL · Trích xuất và đối chiếu

| Mã | Điều kiện kích hoạt | Phản chứng hoặc hạn chế |
|---|---|---|
| URL_R01 · Mâu thuẫn thương hiệu và host | Host hợp lệ + tên miền đăng ký + tự nhận đại diện thương hiệu + nguồn độc lập xác định mâu thuẫn trong đúng phạm vi | Khóa phiên bản IDNA, PSL và bảng ký tự dễ nhầm. Khoảng cách chữ chỉ sinh ứng viên. Thiếu danh sách đủ phạm vi hoặc có ủy quyền chưa rõ thì UNKNOWN. |
| URL_R02 · Thuộc tính TLD | Host phân tích được + lời mời đầu tư + thuộc tính TLD từ danh mục có phiên bản và ngày áp dụng | Chưa có danh mục được duyệt thì NOT_CONFIGURED, không dựng danh sách từ ví dụ. |
| URL_R03 · Cấu trúc tên miền con | Xác định được ranh giới tên miền đăng ký + ngữ cảnh đầu tư + nhãn thương hiệu nằm ở phần tên miền con của một miền khác theo mẫu đã duyệt | Nhiều cấp đơn thuần không đủ. Kiểm hosting dùng chung. Chưa có mẫu hoặc PSL thì không kết luận. |
| URL_R04 · Rút gọn | Host khớp chính xác danh mục dịch vụ rút gọn có phiên bản + liên kết được dùng trong lời mời | Không truy cập đích. Tên gần giống không khớp. Đích cuối chưa biết vẫn UNKNOWN. |

URL_R02–04 chỉ hỗ trợ giải thích, không cộng điểm, không miễn cổng. URL_R01 chỉ chuyển rà nguồn cho đến khi được nghiệm thu.

## 2.6 CTX · Hỏi khi dữ kiện cần thiết còn thiếu

Các mã CTX đánh giá nhu cầu hỏi, không đánh giá gian lận. MATCHED khi tình huống liên quan, trường còn thiếu và câu trả lời có thể thay đổi kết quả. Đã có bằng chứng đủ, đã hỏi hoặc người dùng bỏ qua thì không hỏi lại trong phiên. Dùng lại dữ kiện có nguồn. Tối đa ba câu theo [ADD-04](../../baseline/04_PHAM_VI_HO_SO_TINH_HUONG.md). UNKNOWN/SKIPPED không tạo điểm. Không yêu cầu mật khẩu, OTP hoặc số tài khoản thật.

| Mã | Khi nào hỏi | Câu hỏi gợi ý và trường cần lưu |
|---|---|---|
| CTX_R01 | Có lời mời nhưng thiếu kênh tiếp cận và vai người liên hệ | “Bạn quen người mời qua đâu, họ có vai trò gì?” Lưu nguồn liên hệ và vai. |
| CTX_R02 | Có hứa bảo toàn nhưng thiếu phạm vi và căn cứ | “Ai chịu lỗ, và điều này được ghi ở đâu?” Lưu phạm vi và căn cứ hợp đồng. |
| CTX_R03 | Có yêu cầu cài ứng dụng nhưng thiếu tên hoặc tuyến cài | “Bạn được hướng dẫn cài ứng dụng nào, từ đâu?” Lưu tên và tuyến. |
| CTX_R04 | Có lời yêu cầu nạp, chưa rõ áp lực | “Họ yêu cầu nạp khi nào, điều gì xảy ra nếu bạn chưa nạp?” Lưu hạn và hậu quả. |
| CTX_R05 | Có tuyên bố tư cách nhưng thiếu căn cứ độc lập | “Bạn đã đối chiếu đơn vị và sản phẩm này ở nguồn nào, khi nào?” Lưu tên, phạm vi, nơi quản lý, nguồn, ngày. Tự khai không thành xác minh. |
| CTX_R06 | Có yêu cầu chuyển nhưng chưa rõ vai người nhận | “Họ giới thiệu tài khoản nhận tiền thuộc về ai, căn cứ nào cho thấy điều đó?” Lưu vai và căn cứ. |
| CTX_R07 | Rút bị chặn hoặc có phí chưa rõ cách thu | “Bạn phải chuyển thêm tiền mới rút được hay phí được trừ từ số dư?” Lưu hình thức thanh toán và quan hệ bắt buộc. |

Ưu tiên phần còn thiếu của giao dịch sắp diễn ra. Nếu cùng mức, chọn theo thứ tự 07, 06, 05, 04, 02, 03, 01. Nếu không có câu phù hợp, giữ thiếu dữ kiện. Không cố hỏi đủ ba câu. Dữ kiện tự khai có thể hướng việc kiểm tra, không tự cho phép quyết định sớm hay thay đổi P1.
