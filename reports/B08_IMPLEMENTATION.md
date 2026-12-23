# B08 · Tích hợp backend

**B08_SOFTWARE_VERIFIED** trên nhánh `feature/b08-backend-integration`, ngày 21/12/2026. Mốc trước triển khai `04e5a42`, khóa ca `c102c3a`, mã chạy `ea02df4`, kiểm bổ sung chỉ thay test `1f02f3f`. Không gọi dịch vụ ngoài. Luật, classifier, dense index, LLM, quản trị và xử lý lô mặc định tắt.

## Kết quả theo hạng mục

| Task | Hành vi kiểm được | Ca khóa |
|---|---|---|
| B08.01 | [Ma trận API](B08_API_MAPPING.md), capability theo cấu hình thực và tình trạng phụ thuộc. Dùng RuntimeDescriptor cho phát triển khi thiếu SHA bản build. Chỉ nhận manifest phát hành đã đối chiếu quyền và digest. | 001–012 |
| B08.02 | Gắn hồ sơ với release trước lần ghi CORE đầu. Kiểm chủ thể, khoản và phiên bản khi ghi. Đọc snapshot cũ tương thích, chặn ghi lệch release. HIGH qua Agent, MEDIUM khi ML tắt qua Agent với ML NOT_RUN. | 013–024 |
| B08.03 | Migration 0016. Tách lập và duyệt, kiểm revision và digest trong PostgreSQL. Sửa phải duyệt lại. Thu hồi nguồn có hiệu lực cả khi tắt API quản trị. Kiểm lại quyền lúc ghi CORE, giữ tham chiếu lịch sử riêng với trạng thái quyền hiện tại. Công bố không bật runtime. | 025–036 |
| B08.04 | Migration 0017. Hàng đợi PostgreSQL, giới hạn 100 dòng và 1.000.000 byte, hai lô hoạt động mỗi chủ và mười lô toàn hệ thống. Một worker, khóa chống trùng, hủy và phục hồi, xuất CSV theo quyền. Worker dùng intake và CORE với giải thích tắt. | 037–048 |
| B08.05 | Trace theo mã yêu cầu, thời gian thực, mã dừng hữu hạn, cùng bộ lọc khi xem và xuất. Dữ liệu gốc hết hạn sau 10 phút, trace 7 ngày, metadata lô và liên kết release 30 ngày, audit phê duyệt 90 ngày. B08-057 khôi phục bản sao trên DB riêng và xác nhận dữ liệu hết hạn bị chặn trước dọn dẹp. | 049–060 |
| B08.06 | Ghim schema phía nhận. Giữ xác suất P1 đã hiệu chuẩn, tách score luật, giữ P2 nội bộ. Kiểm UTF-16, bỏ vị trí sai kèm cảnh báo, ABSTAINED có điểm trống. Không yêu cầu LLM. | 061–072 |

## Kiểm trên commit

[Chi tiết máy đọc](B08_VERIFICATION.json) · [72 kết quả và quan sát](B08_CASE_RESULTS.csv) · [Giao thức và kết quả đo](B08_LATENCY_RESULTS.json) · [1.000 lần đo](B08_LATENCY_CASES.csv)

- Từ git archive ea02df4, pytest ngoài tích hợp đạt 4.749 trong 41,60 giây. Bỏ qua ba ca thiếu bundle M1 và một ca thiếu dữ liệu xử lý cục bộ. Hai cảnh báo FutureWarning của sklearn. Chạy lại với -rs cho cùng số lượng.
- PostgreSQL 17.12 và pgvector 1.0.0 trên Docker riêng đạt 251 trong 81,51 giây, gồm 72/72 ca phần mềm đã khóa. Bỏ qua 14 ca B05 cần cấu hình thực nghiệm và một ca B07 live. Không bỏ qua B08. Đã kiểm hạ về 0015, nâng lại 0017 và khôi phục bằng pg_dump. Container kiểm thử đã được dọn.
- Architecture PASS. TypeScript, 15 kiểm thử frontend và build đạt. Xuất lại 39 tệp JSON khớp commit sau chuẩn hóa xuống dòng. Schema model cũ và migration đến 0015 giữ nguyên.
- Bổ sung 1f02f3f kiểm lại 7/7 ca batch PostgreSQL, gồm sáu ca đã chạy. Đối chứng mới so digest trạng thái intake và các trường kết quả theo khoản giữa xử lý đơn và lô sau thu hồi lease. Worker cũ không thể ghi đè. Hai hồ sơ khác request_id có thể cùng mã asm-1 vì số phiên bản thuộc từng hồ sơ.
- Đo API nội bộ trên Windows, 12 CPU logic, PostgreSQL thật, 7 loại yêu cầu, đồng thời 2, làm nóng 20 lượt. 100 cụm × 10 lượt, 1.000 lần bootstrap theo cụm, seed 20261221. p95 **49,28 ms**, cận trên một phía 95% **50,48 ms**, tối đa 147,20 ms. Ngưỡng 500 ms. Không mất trace hoặc sai mã HTTP, kể cả 100 lỗi 422 dự kiến. Phạm vi không tính suy luận mô hình, chờ lô hay độ trễ triển khai production.

## Sai lệch đã xử lý

1. Lần đầu 71/72. B08-018 gửi hai lệnh trên lượt đã hoàn tất nên cả hai xung đột. Dùng trạng thái đầu hợp lệ cho phép đúng một lệnh ghi thắng. Giữ nguyên nhãn, hash và hành vi chạy.
2. Kiểm hồi quy FIN phát hiện thay đổi tệp đã ghim. Tách health ra module riêng, trả services.py về đúng bản gốc. Không cập nhật hash để bỏ qua lỗi.
3. Review độc lập đến 1b2f08d ghi nhận một lỗi quan trọng, không có lỗi nghiêm trọng hoặc lỗi nhỏ được báo. Worker chậm có thể kéo dài hạn dữ liệu gốc. Hai đối chứng tái hiện lỗi trước b819029. Giờ DB kiểm lease, chủ, nội dung và hạn gốc trong giao dịch, giới hạn hạn trước khi tạo nguồn, hủy ghi nếu đã hết hạn.
4. Bản b819029 có một trace không xác nhận được do hạn riêng 100 ms và một test dọn dữ liệu giả định hàng đợi toàn cục trống. bb7d4e9 dùng chung hạn tuyệt đối của handler và trace, giữ tối đa 3 giây cho giải thích. Benchmark tự hủy lô của nó. Giữ validator, prompt và ngưỡng đo. 7cac883 bổ sung tra trace theo ID và mã dừng.
5. Test retention trung gian cố sửa tuổi bản ghi cha bất biến. ea02df4 dùng thời điểm tạo riêng của liên kết release, có chỉ mục và giữ các ràng buộc cũ.

## Giới hạn và bàn giao

Không còn ca lệch trong 72 ca tác giả xây dựng. Các ca chỉ xác nhận hành vi phần mềm. Chưa có bằng chứng chất lượng mô hình hay vận hành production. Số đã giữ chỗ B07 vẫn là 18 count, 18 generate và 59.400 microUSD. Không mở quyền kích hoạt. MFI_LIVE_NOT_RUN, còn INT-03 và phần nhận thật CAS-08. B09 tiếp theo cần duyệt phương án UI người dùng. B10 đảm nhiệm dashboard, B11–B12 tiếp tục kiểm toàn hệ thống và vận hành.
