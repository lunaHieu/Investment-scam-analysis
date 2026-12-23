# 1 · Từ dữ kiện đến quyết định

[Trang duyệt](README.md) · [Danh mục](02-rules.md)

## Kế thừa có chọn lọc từ FIN19

Đã đối chiếu bản Git cục bộ P-031, origin/main 5a6f76a. Các đường dẫn dưới đây tính từ gốc FIN19. Không cần checkout hay phụ thuộc vào mã FIN19 khi chạy ENG01.

| FIN19 | Cách áp dụng |
|---|---|
| docs/specs/rulebase.md và src/agents/rulebase/catalog.py có 4 T, 13 R gồm 5 SCORING, 5 VERIFICATION, 3 SAFETY | T trong ENG01 là Transaction. Giữ tách tín hiệu tính điểm, dấu hiệu hỗ trợ, xác minh và quyền hành động. Luật chỉ tạo căn cứ cho CORE. |
| src/agents/rulebase/context_rules.py kiểm required_facts, phản chứng, nguồn và xung đột trước biểu thức logic | Dùng điều kiện có căn cứ theo vai và khoản. Thiếu dữ kiện không biến thành phủ định. |
| src/agents/rulebase/scoring.py yêu cầu bộ trọng số hợp lệ và trạng thái đủ trước khi xuất số đầy đủ | Tách trạng thái đầy đủ của một đường chứng minh khỏi độ phủ toàn hệ thống. Không cần T để xác lập hai lời mời mâu thuẫn. |
| src/transactions/service.py có B1 dùng 70% điểm luật và 30% heuristic, cùng quy tắc nâng sàn | Không tái sử dụng tỷ lệ, mức tiền hay ngưỡng đó. ENG01 có hồ sơ nhiều sự kiện và chưa có số dư xác thực. |
| src/transactions/agent_decision_gate.py định tuyến Agent sau P1 | Mượn kiểm tra độ đầy đủ. Luồng [bản 2](03-policy.md) kiểm cấu hình trước ML. MEDIUM tắt rõ chuyển Agent, không tạo điểm ML. |
| FIN19 R01/02/03/04/07/08/22 | Đối chiếu lần lượt với OBS_R02, OBS_R09, REL_R03, FIN_R05, C04, OBS_R10 và REL_R04 kết hợp T06. R10 hoàn tiền chuyển nhầm, R21 đặt cọc mua hàng ngoài phạm vi. R06/R16/R20 chỉ chuyển cho chức năng an toàn phù hợp nếu đã có, không cấp điểm FIN. |

## Phân tầng và hợp đồng nội bộ

| Đối tượng | Nội dung tối thiểu |
|---|---|
| Snapshot | owner_scope, case_id, revision, as_of, nguồn và phiên bản đã biết, input_hash, phiên bản chuẩn hóa, bộ luật, tham chiếu và policy. |
| Evidence | evidence_id, source_id, source_version, locator, vai trò, origin_id, provenance, observed_at. Văn bản dùng khoảng code point gốc [start,end), giao dịch dùng khóa bản ghi. |
| Fact | fact_id, loại, giá trị chuẩn hóa và đơn vị, actor_id, target_id, event_id, assertion_mode, effective_time, observed_at, evidence_ids, trạng thái, phản chứng và conflict_ids. |
| Event | Người nói, người yêu cầu, người thực hiện, bên hưởng, hành động, khoản đầu tư, nghĩa vụ, điều kiện, thời gian. Giữ vai riêng dù cùng một người. |
| Link | Sự kiện đầu/cuối, loại quan hệ, căn cứ cùng khoản/chủ thể, thứ tự, provenance, khoảng thời gian và mức chắc chắn. |
| RuleResult | rule_id, version, binding_id, outcome, reason_code, evidence_ids theo vai, missing_facts, conflicting_facts, counter_evidence, coverage. |
| ScenarioResult | scenario_id, chuỗi sự kiện, thành phần bắt buộc, lý do chấp nhận/loại, điểm ứng viên, căn cứ đã dùng, dữ kiện thiếu và căn cứ cần rà. |
| DecisionTrace | snapshot_id, kết quả từng đường, đường thắng, điểm có trạng thái, route, kết quả cổng M/P/L/D, phiên bản chính sách và thông báo đề xuất. Không ghi nội dung riêng tư vào log. |

### Nguồn và đối tượng

- USER_PROVIDED là hiện vật được cung cấp. Có thể chứng minh nội dung phát ngôn xuất hiện, không chứng minh danh tính người viết. USER_REPORTED là lời khai. REFERENCE lấy qua dịch vụ tham chiếu được phép, theo thực thể, sản phẩm, thẩm quyền và thời gian. SIMULATED là dữ liệu giả định. Không nhận REFERENCE qua CaseInput của khách.
- Phân biệt nguồn dữ liệu với kiểu phát ngôn DIRECT, REPORTED, QUOTED, WARNING, EXAMPLE, HYPOTHETICAL. Bài cảnh báo có thể chứa nguyên văn lời hứa, nhưng không kích hoạt lời mời trực tiếp. Xét tin nhắn gốc riêng khi có.
- Ràng buộc theo chủ hồ sơ, phiên bản, bên mời hoặc quan hệ đại diện có căn cứ, khoản đầu tư và nghĩa vụ liên quan. Tên giống nhau, vị trí gần nhau hoặc số tiền bằng nhau chưa đủ. Không nối xuyên hồ sơ. Lưu căn cứ ghép cho từng cạnh.
- Dữ liệu sao chép giữa ảnh, chat, event và lời khai dùng chung origin_id nếu cùng nguồn gốc. Định danh sự kiện theo vai, hành động, khoản, nghĩa vụ và vị trí gốc. Hai bản sao không tạo hai nghĩa vụ. Chưa phân biệt được bản sao với lần yêu cầu mới thì UNKNOWN.
- occurred_at cho biết lúc diễn ra, observed_at là khi hệ thống có thể biết. Chỉ xét dữ liệu đã biết đến as_of. Thời điểm không rõ vẫn có thể dùng cho luật đơn. Quan hệ trước/sau cần khoảng thời gian không chồng nhau hoặc thứ tự có chứng cứ như liên kết trả lời và lời dẫn rõ. Hai bản ghi cùng ngày hay thứ tự mảng không đủ.
- Một khoản có thể có nhiều lần đánh giá. Chỉ xét trạng thái còn hiệu lực tại mốc chạy. Hủy/đính chính phải cùng thẩm quyền, đúng khoản và đúng hành động. Giữ cả lời gốc và lời sửa. Hủy giả định hoặc người khác nhắc lại không hủy lời thật. Hủy chưa rõ thẩm quyền dẫn tới UNKNOWN cho đường bị ảnh hưởng. Ghi phiên bản đánh giá mới, không sửa kết quả lịch sử.

### Xử lý văn bản một lần cho mỗi nguồn

1. Tái dùng [normalization](../../../src/eng01/domain/normalization.py). Giữ NFC và ánh xạ về bản gốc. Dạng bỏ dấu chỉ tìm ứng viên. Thử ký tự ẩn, emoji, NFD, dấu câu liền chữ và số thập phân.
2. Tách lượt, mệnh đề, tiêu đề lồng, trích dẫn, phủ định và phạm vi điều kiện. Đóng phạm vi ở ranh giới có căn cứ. Không loại cả nguồn vì một câu cảnh báo đầu đoạn.
3. Nhận cụm ngắn có vai bằng từ vựng, mẫu cục bộ và bộ đọc số. Dùng lại [R01](../../../src/eng01/domain/fin_return.py) và các mẫu hiện hành như đối chứng. Lập chỉ mục theo chủ thể và khoản, tránh quét mọi cặp sự kiện. Quá giới hạn phải báo thiếu độ phủ.
4. Liên kết trong mệnh đề trước, rồi tham chiếu rõ tên, cuối cùng đại từ chỉ có một tiền lệ phù hợp. “Và” có thể giữ nhiều đích cho một hành động, “hoặc” giữ tập lựa chọn, không nhân số hành vi. Khi luật đòi đúng đích và chưa phân giải được thì UNKNOWN.
5. Tách mệnh đề điều kiện làm lời mời chưa có hiệu lực khỏi điều kiện bắt buộc trong nội dung hành vi. “Chờ hội đồng duyệt” khác với “phải nộp thêm mới được rút”.
6. Mỗi sự kiện được đánh giá độc lập trên cùng tập dữ kiện. Không dùng kết luận của C để tạo ngược bằng chứng cho FIN. Quyết định mới khi có dữ liệu mới, chống lặp bằng snapshot và phiên bản.

### Bảng kết quả thống nhất

| Tình huống | Kết quả |
|---|---|
| Đủ căn cứ, điều kiện đúng, phạm vi hợp lệ | MATCHED, tương ứng PRESENT ở thẻ trích xuất |
| Phủ định rõ, ngữ cảnh loại trừ hoặc một điều kiện cần đã được chứng minh sai | NOT_MATCHED kèm lý do, có thể là EXCLUDED ở cấp phát ngôn |
| Không đủ căn cứ, xung đột trên cùng sự kiện, chưa phân giải vai | UNKNOWN kèm mã thiếu hoặc CONFLICT và mọi đoạn liên quan |
| Chưa có ứng viên thuộc phạm vi | NO_CANDIDATE ở báo cáo độ phủ, không khẳng định ABSENT trên toàn hồ sơ |
| Lỗi kỹ thuật, nguồn không đọc được | UNAVAILABLE ở thành phần. Không thay bằng UNKNOWN ngữ nghĩa hoặc 0 điểm |

Cùng một nghĩa vụ có hai mô tả trái ngược không rõ thứ tự là xung đột. Lời hứa trước và điều kiện mới sau có thứ tự rõ là bằng chứng cho REL_R01. Đây là hai trường hợp khác nhau.

**Quy tắc phủ định.** Mệnh đề “không X” cần bằng chứng phủ định X nếu X là điều kiện nghiệp vụ bắt buộc. Không tìm thấy chứng cứ xác minh khác với đã xác minh là sai. Không cần người dùng chứng minh mọi ngoại lệ tưởng tượng. Chỉ phản chứng có liên quan, được nêu hoặc bắt buộc theo thẻ mới làm treo quyết định.

### Ranh giới mã khi triển khai

Domain chứa kiểu dữ liệu, đánh giá điều kiện, quan hệ và điểm thuần. Application chịu trách nhiệm snapshot, phiên bản, thứ tự chạy và định tuyến. Infrastructure chuẩn hóa nguồn, nạp tham chiếu được duyệt. Đầu vào T thử nghiệm là dữ liệu mẫu trực tiếp. Không tạo hạ tầng ngân hàng. Không gọi LLM, mạng hay DB trong hàm tính luật. Không đánh giá lại phạm vi lần hai khi dựng observation. Bản v0.3 chạy ngoài đường API hiện tại.
