# 3 · Kịch bản, điểm ưu tiên và quyền quyết định

[Trang duyệt](README.md) · [Điều kiện từng luật](02-rules.md) · [Kiểm thử](05-validation.md)

**rb03-shadow-02** là mã bản thiết kế trong tài liệu. Cấu hình [decision_policy.json](../../../src/eng01/rulebase/decision_policy.json) vẫn dùng eng01-policy-1.0. Các số dưới đây là giả thuyết ưu tiên xử lý. 85 điểm không có nghĩa là 85% xác suất lừa đảo. Chưa có bất kỳ ngưỡng hoặc đường cảnh báo nào được phê duyệt vận hành.

## 1. Đơn vị kết hợp

Một đường chứng minh là các dữ kiện đã liên kết cho một bên mời, một khoản và một hành động đích. Có thể đi qua nhiều ngày, nhiều lượt và nhiều người nếu chứng minh được quan hệ vai. Không gom mọi hành vi trong một hồ sơ. Tính lại trên mỗi tiền tố theo [hợp đồng](01-architecture.md). Mỗi C phải lưu ID sự kiện, ID luật thành phần và căn cứ thỏa từng phép nối. Không có kết nối thì không khớp. Nếu thiếu căn cứ để xác định kết nối thì UNKNOWN.

Ký hiệu F01 = FIN_R01, O01 = OBS_R01, L01 = REL_R01. T giữ mã ở danh mục. PAY là yêu cầu chuyển tiền đầu tư trực tiếp có chủ thể, khoản, hành động và đích được ghi nhận. PAY không bắt buộc đích là cá nhân. Một yêu cầu chỉ nằm trong cảnh báo, ví dụ, câu hỏi hoặc chưa có hiệu lực không phải PAY. “Và” yêu cầu đủ các điều kiện, “hoặc” chỉ cần một nhánh đúng. Phản chứng liên quan phải được xử lý trước.

## 2. Mười tổ hợp đề xuất

| Mã | Bằng chứng bắt buộc | Loại trừ hoặc dừng | Điểm | Tuyến thử nếu là điểm cao nhất |
|---|---|---|---:|---|
| C01 · Đảo điều kiện | L01 với O01 nêu rõ không cần nộp ngoài → F05 đang có hiệu lực, gắn cùng quyền rút | Miễn một loại phí khác, khác khoản, điều kiện ban đầu chưa rõ hoặc thay đổi được giải thích hợp lệ | 85 | HIGH → Agent |
| C02 · Đòi thêm lần nữa | L04 với hai F05, nghĩa vụ sau còn hiệu lực, cả hai đòi nộp ngoài và gắn đúng hai lần báo chặn | Gửi lại hóa đơn, nhắc lần cũ, các đợt đã được thỏa thuận, không xác định được thứ tự | 95 | HIGH → Agent |
| C03 · Tăng vốn có áp lực | L02 và O02 cùng yêu cầu nạp sau khoản đã khai nhận | Khác tiền tệ chưa đối chiếu, nạp tự nguyện hoặc số tiền khác mục đích | 45 | MEDIUM → kiểm cấu hình ML |
| C04 · Hứa và chỉ định thu | (F01 hoặc F02) và F04 trong cùng lời mời, yêu cầu chuyển đích cá nhân/bên thứ ba cụ thể | Phương án cá nhân chỉ tùy chọn chưa được chọn, lợi nhuận quá khứ, đại lý được xác minh đúng phạm vi thì không lấy tổ hợp này | 60 | MEDIUM → kiểm cấu hình ML |
| C05 · Giao quyền và cản kiểm tra | F03 và F04 và O09 cùng quyền giao dịch, cùng yêu cầu nộp | Gặp riêng tư thông thường hoặc không có căn cứ liên kết người nhận với lời mời | 75 | MEDIUM → kiểm cấu hình ML |
| C06 · Chuyển hướng thu tiền | O10 và T05 và F04 cùng đích mới và (O02 hoặc O09) | Đổi đã xác minh hợp lệ, tài khoản song song hoặc thiếu lịch sử để xác định T05 | 70 | MEDIUM → kiểm cấu hình ML |
| C07 · Tăng tuyến dưới | F06 và O02 gắn khoản phải nộp để tham gia hoặc giữ quyền hưởng của cùng mạng lưới | Chỉ thưởng lượt mở tài khoản trực tiếp, không có quyền lợi cấp sau | 55 | MEDIUM → kiểm cấu hình ML |
| C08 · Che mục đích | F07 và PAY và O09, có hành vi ngăn kiểm chứng riêng ngoài lời khai sai | Một câu khai sai không được tính lại thành cản kiểm tra. Giữ F07 đơn nếu thiếu hành vi thứ hai | 75 | MEDIUM → kiểm cấu hình ML |
| C09 · Đích trùng cảnh báo | PAY và T04 đúng đích, nguồn, thời điểm và phạm vi | Khớp gần đúng, nguồn tự khai, đã thu hồi. Tham chiếu mẫu chỉ chạy demo | 90 | HIGH → Agent |
| C10 · Mâu thuẫn danh tính và thụ hưởng | O04 và L03 và F04 với căn cứ độc lập mâu thuẫn trực tiếp về quyền thu | Tài khoản khác tên, danh sách không đầy đủ hoặc đại diện được phép | 70 | MEDIUM → kiểm cấu hình ML |

L01 và L04 đã tham chiếu F05. Không coi đó là nhiều phiếu độc lập. Nếu hai nhánh cùng trỏ một khoản, giữ cả hai cách giải thích và chỉ tính một mức. Một kịch bản có thể được xác lập muộn hơn bằng sự kiện mới. Không yêu cầu bộ phát hiện đi qua đủ mọi giai đoạn trước đó.

## 3. Cách tính

| Đường đơn đã khớp | Điểm cơ sở |
|---|---:|
| F01 có bảo đảm nhưng chưa kết luận lợi suất bất thường | 15 |
| F02 | 25 |
| F03 | 20 |
| F04 khi bên mời yêu cầu dùng đích đó | 30 |
| F05 | 60 |
| F06 | 35 |
| F07 | 50 |
| Mọi trường hợp khác, kể cả F04 chỉ nêu lựa chọn, T, URL, OBS, REL và CTX đứng riêng | 0 |

Đường đơn được tính trên phát ngôn trực tiếp đủ trường, chưa bị loại, cùng phạm vi. Các luật hỗ trợ có thể tạo nhu cầu xác minh dù không có điểm. Các mức thấp dành cho hành vi có thể gặp trong giao dịch thông thường. Mức cao tập trung vào yêu cầu trả tiền cụ thể và mâu thuẫn đã thể hiện rõ. Chưa có dữ liệu để suy trọng số thống kê.

```text
điểm_khoản = max({0} ∪ điểm đơn đủ điều kiện ∪ điểm tổ hợp khớp của khoản)
điểm_hồ_sơ = max(điểm_khoản) trên các khoản đã đánh giá
```

- Mỗi tổ hợp thay tổng thành phần. Không cộng điểm giữa hồ sơ, khoản, bản sao hoặc các lần nhắc một nghĩa vụ. Khi hòa, giữ mọi đường, sắp theo mã và ID sự kiện để hiển thị. Điểm cao nhất chỉ giúp ưu tiên xử lý. Không bỏ qua khoản khác trong cùng hồ sơ.
- COMPLETE khi đã đánh giá đủ thành phần cần thiết của phạm vi và không thiếu dữ kiện quyết định. PARTIAL chỉ báo phần đã chứng minh, không dùng để cho qua. Không có dữ liệu chấm thì null/INSUFFICIENT_DATA. Thiếu cấu hình thì null/NOT_CONFIGURED. Lỗi nguồn bắt buộc hoặc lỗi toàn vẹn thì UNAVAILABLE. Ngoài miền đầu tư thì OUT_OF_SCOPE.
- T không áp dụng nếu hồ sơ không yêu cầu đối chiếu lịch sử. Chỉ coi thiếu T là lỗ hổng trọng yếu khi kết luận phụ thuộc vào T. Cấu hình phải có phiên bản, đủ khóa, điểm nguyên 0–100, ngưỡng có thứ tự. Không điều chỉnh trọng số bù phần thiếu.

## 4. Chính sách định tuyến rb03-shadow-02

**Luồng bản 2 đã duyệt ngày 17/12/2026.** Chỉ LOW đủ căn cứ được kết thúc sớm. HIGH bỏ bước ML nhưng bắt buộc Agent rà ngữ cảnh. Không luật hay số điểm riêng lẻ nào được quyền kết luận rủi ro cao.

CORE kiểm P độc lập trước khi chờ bất kỳ khối bắt buộc nào, kể cả khi C01/C02 chuyển Agent. P đạt chỉ hỗ trợ khuyến nghị có căn cứ trong phạm vi đã duyệt. Xem [vòng đời P](07-routing.md).

Các mốc dưới đây dùng để kiểm thử biên. Chưa duyệt cho vận hành. Chạy theo từng khoản có liên kết rõ. Chỉ được kết thúc cả hồ sơ khi tất cả khoản đã đi hết tuyến bắt buộc. Khoản HIGH không được làm mất lượt ML cần thiết của khoản MEDIUM khác.

| Bước | Điều kiện | Bước tiếp theo |
|---|---|---|
| RB LOW, 0–19 | Đạt cổng cho qua L | CORE có thể kết thúc với nhận định giới hạn “Chưa thấy đủ dấu hiệu rủi ro trong dữ liệu đã xét”. Không chạy ML hoặc Agent. |
| RB LOW nhưng chưa đạt L | Có dấu hiệu chưa được giải thích, độ phủ thiếu hoặc có phản chứng chưa giải quyết | Không cho qua. Nếu đủ đầu vào ML thì chạy ML để hỗ trợ, sau đó Agent kiểm phần còn thiếu. Nếu thiếu dữ kiện có thể bổ sung, thu thập trước rồi xét lại. |
| RB MEDIUM, 20–79 | ML bật trong cấu hình phiên | Kiểm điều kiện M → ML → Fusion. Mọi kết quả hợp lệ kể cả LOW đều phải qua Agent. Không bỏ ML vì Agent đã có câu trả lời. |
| RB MEDIUM, 20–79 | ML tắt rõ theo cấu hình | 03 → 05. Ghi NOT_RUN / DISABLED_BY_CONFIG, không gọi ML hay Fusion. Agent rà mức RB tạm. Nếu chỉ còn thiếu quyền chốt thì 07c, INCONCLUSIVE / POLICY_PENDING. |
| RB MEDIUM, 20–79 | Thiếu cấu hình bắt buộc hoặc thành phần đang bật gặp lỗi | 07b, UNAVAILABLE nếu RB còn hợp lệ. Giữ mức tạm. Không tự chuyển sang nhánh tắt. |
| RB HIGH, 80–100 | Kể cả điểm cao nhưng căn cứ yếu | Bỏ ML, chuyển cả bằng chứng và phần chưa rõ cho Agent. Nếu đã đủ, Agent trả hồ sơ ngay, không cần hỏi người dùng. |
| Chưa xác định mức | Thiếu dữ liệu, không có đường chấm hoặc lỗi | Thu thập phần có thể hỏi hoặc dừng với lý do cụ thể. Không biến null thành LOW. |
| Agent đã rà | Đủ căn cứ cho mức đề xuất, không còn mâu thuẫn trọng yếu | CORE áp chính sách có phiên bản để quyết định hoặc giữ bất định. Agent không phát nhãn. |
| Agent chưa đủ | Có câu hỏi hữu ích và còn ngân sách | Hỏi một câu, nhập mọi dữ kiện mới, vô hiệu câu cũ và tính lại. Nếu thiếu không thể giải quyết thì dừng chưa kết luận. |

### Đầu ra Fusion và giới hạn

Fusion chỉ nhận kết quả RB và ML cùng snapshot và đúng đối tượng. Không ghép xác suất cho cả văn bản với từng khoản khi thiếu ánh xạ. Không cộng thẳng điểm luật với xác suất. Version, hàm kết hợp và ngưỡng sau Fusion cần đánh giá theo ADR-004 trước khi sử dụng. Khi chưa có cấu hình, ghi FUSION_NOT_CONFIGURED.

**Đã chốt trong shadow.** Khi RB MEDIUM và Fusion LOW, giữ mức RB tạm cùng đề nghị LOW riêng, mở lượt rà Agent kể cả khi ML hợp lệ. CORE ghi DISAGREEMENT và phiên bản các thành phần để đánh giá lại Fusion/model.

| Sau rà soát | Xử lý |
|---|---|
| Còn thiếu một dữ kiện có thể đảo kết quả | Hỏi đúng trường nếu người dùng có thể cung cấp và còn lượt. Nếu cần nguồn độc lập thì tra nguồn đó. Có dữ kiện mới phải xét lại toàn tuyến liên quan. |
| Đủ dữ kiện, hai kết quả vẫn khác | Agent trả ngay, không hỏi để buộc đồng thuận. CORE tra policy bất đồng. Khi chưa được duyệt, ghi POLICY_PENDING, D chưa đạt, INCONCLUSIVE, giữ mức tạm. |
| Không thể bổ sung hoặc hết lượt | Ghi thiếu gì và lý do dừng. Không coi im lặng là bằng chứng để hạ mức. |

Trên cùng snapshot, chỉ CORE có thể chấp nhận đề nghị hạ mức theo policy được duyệt, qua D và cả L nếu kết thúc LOW. Khi bằng chứng mới loại căn cứ cũ, xét lại từ RB. Nếu bản mới là LOW và đạt L thì đây là kết thúc sớm của bản mới, độc lập với đề nghị Fusion trước đó (G06). Chưa chọn công thức hay ngưỡng giải quyết bất đồng. Đề nghị LOW cần [hồ sơ giải thích](07-routing.md) dù sau đó bị bác.

**Nhánh 06 → 05 chỉ bổ sung ngữ cảnh.** Câu trả lời là lời tự khai (SELF_DECLARED, tương ứng USER_REPORTED). Không dùng riêng lời khai mới, điểm ML thấp hoặc im lặng để hạ mức. Agent phải chỉ ra bằng chứng độc lập hoặc phản chứng đã xác minh, đúng chủ thể, nghĩa vụ, thời điểm và thẩm quyền. CORE kiểm lại phạm vi và quyền quyết định. Đó là điều kiện cần, chưa đủ để tự hạ mức. Nếu bằng chứng làm mất hiệu lực đường chấm cũ, quay lại 01b → 02 trên phiên bản mới. Không gắn nhãn “sửa đầu vào” cho lời phủ nhận đơn thuần để bỏ qua đối chiếu. Giữ lịch sử bản cũ.

**Đã duyệt tuyến MEDIUM khi tắt ML.** [Nhánh ML tắt theo cấu hình](07-routing.md) cho phép Agent rà với mức RB tạm. Quyền đi tiếp tới Agent không cấp quyền kết luận thiếu ML. Ghi phiên bản cấu hình và lý do bỏ bước. Xác suất ML và kết quả Fusion để trống.

Luật định tuyến được thử bằng kết quả giả lập ở ranh giới từng khối, gắn TEST_ONLY. ML đang hoãn. Quyền chốt MEDIUM chỉ dựa trên RB chưa được duyệt. Không dùng điểm giả để vượt cổng. Các đường LOW và HIGH không cần tạo P1 giả. Trước khi phát hành phải duyệt hợp đồng đầu ra cho kết quả bỏ ML, với căn cứ quyết định riêng và xác suất null. API hiện hành giữ nguyên.

## 5. Ví dụ số

Các ví dụ đi ML giả định cấu hình bật. Khi tắt rõ, thay tuyến MEDIUM bằng 03 → 05 như mục 4.

| Bằng chứng | Điểm thử | Tuyến |
|---|---:|---|
| F01 + F02 + F04 bắt buộc cùng khoản | max(15,25,30,60) = 60 | C04 → ML → Fusion |
| F05, chưa thấy lời hứa trước | 60 | ML. Không tự tạo C01 |
| O01 → F05 mâu thuẫn rõ | max(60,85) = 85 | C01 → Agent, không kết luận ngay |
| Nhắc lại cùng phí ba lần | 85 nếu C01 vẫn đúng | Không kích C02, không hỏi lặp |
| C01 và C02 cùng đúng sau nghĩa vụ mới | max(60,85,95) = 95 | Agent rà cả hai nghĩa vụ trước khi CORE quyết định |
| C09 trên danh sách giả lập | 90 | Agent, chỉ trong demo. Không xác minh ngân hàng thật |
| C09 ở A, F05 ở B | max(90,60) = 90 | A qua Agent, B qua ML. Không dùng A kết luận B |
| Mới nghi có F01 nhưng chưa rõ kỳ hoặc bên cam kết | Chưa đủ để tính F01 | Không gán LOW từ thiếu dữ kiện |
| F05 được hủy rõ, hết ứng viên khác | 0 nếu đã đánh giá đầy đủ | Kiểm L trước khi cho qua, lưu bản cũ |

## 6. Thay đổi qua thời gian

Tính lại từ dữ liệu quan sát được ở từng mốc. Không yêu cầu hội thoại đi qua mọi giai đoạn. Từ một yêu cầu nộp ngoài 60 điểm có thể xuất hiện lời hứa gốc làm rõ mâu thuẫn và nâng lên 85. Chuyển ngay sang tuyến HIGH của snapshot mới, không chờ hay tái dùng ML cũ. Nếu đính chính làm mức giảm xuống MEDIUM, xét cấu hình đã ghim. Nếu bật thì chạy ML trên đầu vào hợp lệ mới, nếu tắt thì Agent rà mức RB mới. Nếu mức giảm tới LOW, kiểm lại L và lý do đã hạ mức. Gỡ khuyến nghị hết căn cứ khỏi trạng thái hiện hành và bảo toàn lịch sử.

[Hợp đồng khối, các cổng, trace và luồng lỗi](07-routing.md) là phần bắt buộc của chính sách này. [Bộ đối chứng định tuyến](08-routing-tests.md) quy định cách kiểm trước khi tích hợp.
