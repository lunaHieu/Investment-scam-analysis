# KN embedding — B04 nội bộ
[Phương án được duyệt](planning/B04_APPROACH.md). Pipeline này tạo vector candidate; Agent mặc định vẫn dùng lexical/clause fusion đã có. Dense/hybrid/rerank và ngưỡng từ chối thuộc B05.

## Thành phần
- EmbeddingProfile pin model/revision/tokenizer/pooling/dimension/normalization/preprocess/prefix; Gemini có run_namespace vì API không cung cấp trọng số immutable. Local pin thêm hash toàn inventory model/tokenizer/config.
- EmbeddingDocument giữ text_kind, URL/locator/quyền/ngày/hash; chỉ PUBLIC_KN. Không có đường tự nhập hồ sơ người dùng vào index.
- build_vector_index gọi encoder port; VectorIndexBundle kiểm tập nguồn, đủ vector, profile, chiều, giá trị hữu hạn và L2. Không diễn giải cosine thành xác suất/risk.
- Gemini Embedding2:768 chiều, title/text và task search result/query, mỗi input một request. Không dùng taskType của001; không gộp nhiều đoạn vào một embedding.
- BGE-M3:CLS1024/L2/float32,4CPUthreads/batch1,512doc/256querytoken; không truncate. Worker môi trường riêng, offline, safe weights-only, ép dùng .bin đã pin; từ chối file loader không có trong inventory.
- Lỗi/timeout/protocol của worker làm provider đóng vĩnh viễn; không nhận phản hồi muộn cho request khác.

## Corpus và giới hạn
Dùng26 đoạn trong data/reference/kn_uts_vlc_v1, snapshot nguồn đã rà ngày15/12/2026. Chúng là tóm tắt biên tập có locator, không phải toàn văn hay bằng chứng vụ việc. MIT của dataset không tự là giấy phép cho mọi nội dung gốc. Nguồn mới/đoạn dài phải có quyền/locator và xử lý chunk trước khi encode; vượt budget thì từ chối, không tự cắt mất điều kiện.

Gemini có tokenizer quản lý phía provider; profile dùng trần8192UTF8bytes như giới hạn thận trọng, không gọi đó là512BGE tokens. Tài liệu/câu hỏi gốc dùng chung, định dạng theo từng model. Không suy khả năng ảnh/video từ việc chọn model hỗ trợ đa mô thức.

## Môi trường và lệnh
Chỉ môi trường riêng Windows x64/Python3.13 đã kiểm. Dùng requirements/embedding-b04.lock.txt với --require-hashes, --only-binary=:all:, index PyPI chính thức và cache trên E. Không cài vào môi trường runtime/Anti.

- Tải/kiểm10file BGE đúng revision: python scripts/prepare_bge_encoder.py <model_directory_on_E>
- BGE: python scripts/build_kn_index.py --provider bge --encoder-python <isolated_python> --model-directory <model_directory_on_E> --output <new_private_run_directory>
- Gemini: python scripts/build_kn_index.py --provider gemini --key-file <private_env_file> --output <new_private_run_directory>
- Resume bị ngắt: cùng lệnh/cùng output, thêm --resume. Không đổi profile/corpus/source code; không tái dùng checkpoint trái phiên bản.
- Đặt PYTHONPATH=src của đúng checkout khi kiểm hoặc gọi module.

File key riêng chứa GEMINI_API_KEY; không gửi key vào chat, Git hay log. Không có SDK/API generation mới. Chỉ public corpus và câu hỏi tổng hợp công khai được gửi trong benchmark này.

## Ngân sách, lỗi và checkpoint
≤256request/≤1.000.000UTF8inputbytes mỗi run có ghi ngân sách cộng dồn qua resume. Dành trước và ghi bền counters trước khi gửi request, kể cả khi Ctrl-C/crash. Trần dự toán owner đặt$1; không đổi billing. Request được dành ngân sách nhưng chưa gửi vẫn có thể được tính vào upper bound an toàn.

Checkpoint data-only có checksum/profile/input/source hashes; vector sai bị từ chối. Không tự retry/model-fallback. Resume phải được gọi rõ ràng và kiểm canary. Canary chỉ phát hiện drift quan sát được, không chứng minh mọi trọng số của API không thay đổi. Cache/model artifacts/logs ở private E, không commit weights/key.

## PostgreSQL và quyền phát hành
PostgresVectorIndex dùng các bảng knowledge_base/knowledge_releases/knowledge_active_release hiện có; không migration. Stage tạo DRAFT; role runtime không thấy DRAFT qua RLS. Offline preview dùng quyền DB phù hợp, không có HTTP endpoint cho client bật preview.

Giữ cơ chế reviewer/digest khi publish/rollback; chỉ diễn tập ở DB riêng. Mỗi search cần allowlist nguồn hiện hành từ server; nguồn bị thu hồi hoặc ngoài hiệu lực bị loại. Cổng quản trị nguồn/registry đầy đủ thuộc B08, không lấy frozenset trong test làm hệ thống quản trị đã hoàn thiện.

## Đánh giá và rollback
Tập mới24 câu khóa trước encode, gồm20 có điều khoản và4 cần dữ kiện ngoài corpus. Chạy thêm31 câu cũ để đối chiếu. Chỉ báo ranking/complete@3/recall@3/complete@20 và từng ca thiếu/hard-negative. B04 không có ngưỡng no-answer hay quyết định đủ bằng chứng; top3 không tự thành câu trả lời.

Tắt/không inject vector retriever thì luồng Agent hiện tại giữ nguyên. Đổi encoder/profile/source cần candidate/re-embed/review mới; không trộn hai không gian vector. Xem [báo cáo B04](../reports/B04_IMPLEMENTATION.md) để biết run/commit và giới hạn thật.

## Hợp đồng và vòng đời sau sửa Q1–Q3
Provider.encode_query trả EmbeddingQuery (embedding-query.1) gồm values và profile_sha256; search/score chỉ nhận DTO đúng profile. Vector trần hoặc khác revision/prefix/tokenizer/run_namespace bị từ chối dù cùng chiều. Profile là hợp đồng nội bộ, không phải chứng thực client.
queries.json mới chứa DTO, report khai báo queries_format. Cache vẫn lưu số dưới profile đã pin; consumer chỉ bọc lại sau kiểm checkpoint/profile. Không tự suy profile cho artifact raw bất kỳ.

EmbeddingRunLease khóa OS theo run trước mọi đọc resume hoặc tạo provider. File khóa sibling được giữ lại khi đóng để tránh race inode. Dùng context manager/close cho cache và lease; lease mượn chỉ được gắn một cache đang sống. Không cố xóa file khóa để chạy hai process cùng run. Worker bị ngắt ở startup/gửi/nhận đóng vĩnh viễn, phải tạo instance mới.

[Sửa và kiểm trên commit](../reports/B04_FIX_ACCEPTANCE.md): đã qua3.824kiểm không DB và140kiểm PostgreSQL/pgvector trên6499f2a. Crash test chờ OS nhả lock tối đa2giây; production vẫn từ chối ngay nếu không lấy được quyền run. Không coi lỗi phần mềm đã sửa là đã đạt chất lượng retrieval; BGE không dấu vẫn yếu, default index OFF.
