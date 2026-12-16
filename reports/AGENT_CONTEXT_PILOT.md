# Agent · Kết quả V1–V3 ngoại tuyến

16/12/2026 · [ADD-06](../docs/baseline/06_AGENT_CONTEXT_PILOT.md) · `ctx-index-pilot-1` · checkout tại 1f2d0fe và thay đổi cục bộ chưa commit.

**81/81 kiểm thử đạt, không còn ca lệch trong bộ đã chạy.** Đây là kiểm tra tính nhất quán của chính sách trên hồ sơ tổng hợp. Không đo hiệu quả phát hiện lừa đảo hoặc độ chính xác trích xuất tin nhắn.

## Kỳ vọng và kết quả

[Fixture](../tests/fixtures/agent_verification/cases.json) khóa trước khi viết hai module, SHA-256 `c433ad947bb65e59c1b657bfe1c7b058c4aaa8d1da5b50e4efd7e2e30e04e4bc`. Gồm scope, nguồn, ma trận đáp án, ca biên, thứ tự câu và chuỗi sửa. Các kiểm thử bổ sung sau lượt đầu được ghi riêng bên dưới. Không đổi nhãn sau khi chạy.

| Nhóm | Kết quả |
| --- | --- |
| V1 | 7/7 mã khớp concept và slot trên thẻ. 28/28 đáp án khớp. NO tại R05 đóng góp 0,05. YES tự khai đóng góp 0 và giữ UNVERIFIED. |
| V2 | Biên dưới 0,35 được nhận, biên trên 0,85 bị loại. 0–4 ứng viên khác nhau cho 0/1/2/3/3 câu. Không ghép khác khoản, sự kiện, kỳ hoặc phiên bản. Loại nguồn mâu thuẫn, mơ hồ, fact đã đủ. |
| V3 | Bốn chuỗi × hai P1 = 8 lượt phát lại, 34 lần đối chiếu sau cập nhật. Điểm và quyết định gốc bất biến. ABSTAINED có hoặc không có điểm đều giữ P2 null. |
| Đối chứng mở rộng | Một kiểm thử duyệt 28 + 336 + 2.240 = 2.604 tổ hợp của mọi tập 1–3 câu theo thứ tự ưu tiên với bốn đáp án. Kỳ vọng tính từ ma trận khóa. 0 sai khác. 28 tổ hợp một câu trùng với ma trận V1. |

Ví dụ, với P1 bằng 0,40 và 0,60, cùng chuỗi R07 YES → R06 YES → R07 UNKNOWN → R06 NO → R06 SKIPPED đều cho 0,20 → 0,38 → 0,18 → 0 → null. Số 0 cần có câu trả lời rõ. Khi mọi câu đều chưa rõ hoặc bỏ qua, không có chỉ số.

## Các sai khác đã sửa

Lượt đầu đạt 74 ca. Thêm 7 kiểm thử đối chứng, trong đó 3 ca dưới đây thất bại trước khi sửa. Sau sửa cả ba đều đạt.

| Ca | Trước sửa và nguyên nhân | Kỳ vọng và kết quả cuối |
| --- | --- | --- |
| R05 thiếu independent_reference | Đã có thời điểm nhưng bộ chọn vẫn hỏi lại việc kiểm tra vì chỉ xét đủ bộ slot hay chưa. | INCOMPLETE_CHECK. Không hỏi lại, không coi là chưa kiểm tra. |
| R05 thiếu checked_at | Đã có nguồn nhưng câu Có/Không không thể bổ sung thời điểm. Bộ chọn vẫn đưa câu này vào phiên. | INCOMPLETE_CHECK. Giữ thiếu thời điểm, không cộng điểm. |
| Nguồn trả lời trùng bằng chứng gốc | Bộ xử lý chỉ kiểm trùng ID giữa các câu trả lời. R07 YES có thể tái dùng ID tin gốc để tính 0,20. | Từ chối sự kiện trước khi tính. Replay đúng cùng sự kiện vẫn giữ nguyên revision. |

## Phạm vi và tái lập

Đầu vào là P1 fixture và các thuộc tính được chuẩn hóa trước theo đúng đối tượng. Bộ chọn dùng cờ loại trừ, mơ hồ và mâu thuẫn do bên cung cấp dữ kiện gán. Không tự đọc văn bản hoặc xác nhận giấy phép. Khi một phần hồ sơ R05 đã tồn tại, cần cơ chế thu nguồn hoặc thời điểm riêng. Không dùng chỉ số để so hạng các bộ câu hỏi khác nhau.

Chạy từ gốc repo với Python 3.13, Pydantic 2.13.4 và pytest 9.2.0. Môi trường này bổ sung thư viện có sẵn từ site-packages 3.10 sau site-packages 3.13 qua PYTHONPATH cho cả tiến trình con, thêm src và tắt tự nạp plugin pytest. Lần đầu đường dẫn chỉ áp dụng trong tiến trình cha nên kiểm thử khởi động API lỗi. Đã kiểm riêng tiến trình con và chạy lại toàn bộ phạm vi sau khi sửa môi trường.

```powershell
python -m pytest -q tests/test_agent_questions.py tests/test_agent_context.py
python -m eng01.architecture_check
python -m pytest -q --ignore=tests/test_db_integrity.py -k "not test_migration_declares_all_11_tables_and_p1_protection" -m "not integration"
```

Kết quả lần lượt 81 đạt, guard đạt, 658 đạt gồm 81 ca trên và 7 ca bị bỏ chọn. Bỏ riêng tệp DB và kiểm migration cần Alembic do môi trường thiếu thư viện. Không chạy V4–V7, DB thật hay đánh giá lại 32 câu KN. API phân tích không xuất P2 mới. ML tiếp tục hoãn.

## Thay đổi

- [questions.py](../src/eng01/agent/questions.py) → BANK và select_questions chọn thuộc tính còn thiếu, ghim câu và nguồn.
- [context.py](../src/eng01/agent/context.py) → reduce_session phát lại sự kiện, sửa và tính lại P2.
- [Kiểm thử chọn câu](../tests/test_agent_questions.py) và [kiểm thử phiên](../tests/test_agent_context.py) → đối chứng [V1–V3](../specs/010-agent-verification/tasks.md).
