# Mẫu báo cáo bắt buộc sau từng task

Lưu tại `reports/local/tasks/<ID>/REPORT.md`. Đính kèm tệp bằng chứng theo tên trong thẻ. Không chỉ ghi log rồi im lặng. Gửi ngay bản tóm tắt trong chat và cập nhật HANDOFF trước khi bắt đầu task kế tiếp.

## Báo cáo chi tiết

- Mã task, tên, người phụ trách theo vai trò, thời điểm, nhánh, HEAD đầu và commit đã kiểm.
- Trạng thái chọn một trong DONE, REUSED, PARTIAL hoặc BLOCKED. DONE khi đầu ra và kiểm bắt buộc của task đã đạt. REUSED khi xác minh lại đầu ra đã tồn tại. PARTIAL khi còn thiếu một phần. BLOCKED khi không thể đi tiếp task đó.
- Đầu vào và phiên bản, phạm vi quyền, tiêu chí cần đạt, việc thực hiện và phần ngoài phạm vi.
- Mỗi thay đổi ghi file → symbol → tác động. Nêu quyết định tự chọn và điểm khác kế hoạch.
- Với mỗi lệnh kiểm ghi thư mục chạy, lệnh đã ẩn bí mật, exit code, số pass, fail, skip, deselect và đường dẫn log. Thiếu kiểm ghi CHƯA CHẠY kèm nguyên nhân.
- Mỗi ca lệch ghi ID, kỳ vọng, thực tế, nguyên nhân đã xác minh hoặc giả thuyết chưa kiểm, cách tái hiện, thay đổi và kết quả sau sửa. Không xóa lỗi đầu chỉ vì lượt cuối đạt.
- Với đánh giá AI ghi nguồn, quyền, digest, split, số nhóm độc lập, nhãn sơ bộ hay đã review, metric, mẫu số, khoảng tin cậy, ngưỡng khóa, độ trễ và chi phí nếu có.
- Trạng thái cờ mặc định, tài nguyên đã dọn, thay đổi chưa commit, giới hạn chất lượng, task bị ảnh hưởng và mã tiếp theo đủ điều kiện.
- Nếu task không có thay đổi code thì ghi rõ. Nếu không đo được, không điền 0 thay cho thiếu dữ liệu.

## Đoạn gửi ngay trong chat

```text
[ID] [trạng thái] Tên task
Đã bàn giao … tại …, commit đã kiểm …
Đã kiểm … đạt, … lỗi, … bỏ qua. Bằng chứng …
Ca lệch hoặc phần chưa kiểm … Nguyên nhân … Tác động …
Các cờ mặc định … Việc tiếp theo … Phụ thuộc còn thiếu …
```

Ví dụ giả định cho một task bị chặn một phần

> [B05.10] PARTIAL — Thử reranker
> Đã kiểm adapter bằng fixture. Chưa đo R3 thật vì chưa có quyền tải snapshot. Chưa có kết luận cải thiện xếp hạng. Ghi rõ các test thực chạy trong báo cáo. B05.11 có thể đo R0–R2 nếu đã đủ quyền. Cờ mặc định giữ tắt.

## Chốt block

Gửi thêm bảng từng mã task, tình trạng, SHA, bằng chứng, ca lệch, người tiếp nhận và quyết định còn thiếu. Không gọi cả block hoàn tất khi còn tiêu chí bắt buộc chưa kiểm. Nếu model tiếp quản giữa chừng, giữ nguyên báo cáo và thêm mục kiểm lại theo commit mới.
