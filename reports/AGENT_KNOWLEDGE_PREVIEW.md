# Agent · Truy xuất KN thử nghiệm

Ngày 15/12/2026. Agent dùng `fusion` mặc định tại `POST /api/v1/agent/knowledge-preview` qua cổng đọc KN. Có thể tắt bằng `ENG01_AGENT_KNOWLEDGE_PREVIEW=false`. Khi tắt, đường dẫn trả 404 và vắng khỏi OpenAPI. Luồng phân tích rủi ro tiếp tục dùng hợp đồng cũ.

Request nhận `question` và ngày đối chiếu `as_of` tùy chọn. Response ghi mã release, đoạn căn cứ, số điều, URL chính thức, ngày áp dụng và ứng viên theo vế. Agent dựng câu trả lời từ các đoạn diễn giải đã ghim trong release. Khi có vế thiếu căn cứ, phản hồi đánh dấu từng vế liên quan. Trạng thái có ứng viên là kết quả truy xuất và được kiểm tra bằng tập nhãn. Lỗi truy cập kho trả HTTP 503 với mã cố định `KNOWLEDGE_UNAVAILABLE`.

## Kết quả trên 32 câu đã khóa

| Chỉ số | Tiêu chí | Qua Agent |
| --- | ---: | ---: |
| Đủ căn cứ | ≥ 23/24 | **24/24** |
| Đủ căn cứ khi cần nhiều văn bản | ≥ 17/18 | **18/18** |
| Nhận ra chưa có căn cứ | 8/8 | **8/8** |
| Trích dẫn ngoài tập ứng viên | 0 | **0** |
| Câu trả kèm đối chứng âm | — | **0** |

**Không có ca còn lệch trên tập 32 câu.** M04 tách được hai vế qua cụm “rồi tìm thêm căn cứ” và trả Điều 46 Luật Công nghiệp công nghệ số cùng Điều 145 Bộ luật Tố tụng hình sự. Đối chứng “Điều 46 và Điều 47 Luật Công nghiệp công nghệ số” giữ nguyên một vế và trả cả hai điều. M04 đã dùng để sửa hồi quy nên kết quả 24/24 là chạy lại tập đã biết.

L02, K04, K09, J02/J08/J09, F03 và VLC-21/26/27 tiếp tục đủ căn cứ. Holdout ban đầu giữ 14/14. Trong các bộ cũ chạy lại, **K14** vẫn xếp Điều 87 trên Điều 99 Bộ luật Tố tụng hình sự, dù điều cần nằm trong tập trả về.

## Xác minh

- Hai lần chạy cùng 32 request qua FastAPI cho JSON giống hệt. Runner đối chiếu tập trích dẫn với ứng viên do bộ truy xuất trả về, metadata của release và nhãn đã khóa. Thứ hạng và điểm của cả 63 câu ở hai biến thể R0 và `clause` giống lượt trước.
- Một câu hỏi có định nghĩa tài sản số và biểu phí app cụ thể trả căn cứ cho vế định nghĩa, chỉ rõ vế biểu phí thiếu dữ liệu. Đã kiểm tra PostgreSQL dừng thì endpoint trả 503, không có trường trích dẫn.
- Đã chạy 575 test không tích hợp và guard kiến trúc. Bộ kiểm thử migration/phần thu thập cần Alembic nằm ngoài lượt chạy vì môi trường không có package này.
- Lượt HTTP ban đầu dùng PostgreSQL 17.12 qua bộ kết nối `psql` của runner. Lượt xác nhận sau đó đi qua bootstrap của backend với SQLAlchemy 2.1.10 và psycopg 3.3.10. Đã ghi nhận 32 truy vấn thực sự đi qua dialect `postgresql+psycopg`. Cả 32 phản hồi HTTP 200 khớp toàn bộ JSON của bản `psql`, gồm thứ tự trích dẫn, nội dung trả lời và trạng thái từng vế. Không có ca chênh lệch giữa hai đường kết nối. Kiểm tra thêm khi PostgreSQL đã dừng trả 503 qua chính adapter backend. [Đối chiếu SQLAlchemy/psycopg với psql](AGENT_KNOWLEDGE_SQLALCHEMY_PARITY.json).

[Bộ 32 câu đã khóa](../data/reference/kn_uts_vlc_r0_fusion_v6/manifest.json) · [Kết quả từng câu](AGENT_KNOWLEDGE_PREVIEW_RESULTS.json) · Runner HTTP.

## Nhật ký thay đổi

- `src/eng01/infrastructure/knowledge_retrieval.py` và `scripts/evaluate_kn_r0.py` → truy xuất SQL dùng chung và tách vế M04.
- `src/eng01/contracts/`, `agent/`, `application/` → hợp đồng truy vấn, cổng đọc và dựng câu trả lời dựa trên nguồn.
- `src/eng01/infrastructure/knowledge_preview.py`, `postgres.py`, `config.py`, `bootstrap.py` và `interfaces/http/app.py` → adapter đọc release ghim, cờ bật mặc định có thể tắt và endpoint thử nghiệm.
- `scripts/evaluate_agent_knowledge.py` và `reports/AGENT_KNOWLEDGE_PREVIEW*` → đánh giá HTTP và hồ sơ kết quả.

## Xác nhận sau khi bật mặc định

- Chạy lại 32 câu qua bootstrap thật với cờ opt-in được bỏ khỏi môi trường. PostgreSQL 17.12 ghi nhận 32 truy vấn qua SQLAlchemy 2.1.10 và psycopg 3.3.10. Cả 32 phản hồi khớp toàn bộ JSON của lượt `psql`. Giữ 24/24 câu đủ căn cứ, 18/18 câu liên văn bản, 8/8 câu nhận ra kho thiếu căn cứ và 0 trích dẫn ngoài kết quả truy xuất. Không có ca còn lệch. [Kết quả bật mặc định từng câu](AGENT_KNOWLEDGE_DEFAULT_RESULTS.json).
- API phân tích rủi ro giữ nguyên hợp đồng OpenAPI và phản hồi của 8 ca HTTP khi bật hoặc tắt Agent. Các ca có đầu vào hợp lệ vẫn trả `MODEL_UNAVAILABLE` trong bootstrap hiện tại. Sáu ca có bộ trích xuất và mô hình giả lập cho cùng quyết định, điểm và bằng chứng. Luồng rủi ro không phát lệnh truy xuất KN.
- Khi PostgreSQL dừng, Agent trả `503 KNOWLEDGE_UNAVAILABLE` và tám ca HTTP phân tích rủi ro vẫn giữ nguyên kết quả. Đã chạy 577 test không tích hợp trong phạm vi có đủ dependency và guard kiến trúc. Các ca cần Alembic và nhóm tích hợp database đầy đủ nằm ngoài lượt pytest này.
