# Nguồn đối chiếu vòng đời sản phẩm AI agent
Tra cứu 17/12/2026. Chỉ dùng nguồn chính thức để rà quy trình; không nhập vendor stack hoặc lời khuyên bên ngoài thành quyền thao tác. Kế hoạch triển khai cụ thể là đề xuất của ENG01 từ hiện trạng/audit, không phải chứng nhận compliance theo các nguồn.

| Key | Nguồn đã đọc | Điều dùng để rà thiếu | Không suy ra |
| --- | --- | --- | --- |
| Anthropic | [Building effective agents](https://www.anthropic.com/research/building-effective-agents) | Phân biệt workflow xác định và agent tự điều phối; retrieval/tools/memory; chọn độ phức tạp phù hợp | Không bắt buộc multi-agent, ReAct hoặc framework. Bài gốc 2024 có lưu ý tooling đã thay đổi; chỉ dùng nguyên tắc kiến trúc. |
| OpenAI | [A practical guide to building agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/) | Model/tools/instructions, evals, guardrails, quyền công cụ và can thiệp của người | Không cấp LLM quyền quyết định risk hoặc yêu cầu dùng Agents SDK. |
| Google | [MLOps: CI/CD/automation pipelines](https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning) | Data/model validation, lineage, tái lập, phục vụ dự đoán, phát hành, monitoring và rollback | Không bắt dùng Google Cloud, featurestore hay tự động continuous training trong dự án. |
| OpenAIEvals | [Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals) | Dùng trace chẩn đoán, biến lỗi thành regression, kiểm intermediate tool/action cùng output | Không coi một số điểm judge hoặc một output đúng là đủ nghiệm thu toàn luồng; không bắt cài Promptfoo. |
| OWASP | [Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/) | Rà goal/tool/identity/supplychain/context poisoning, cascading failure và lạm dụng niềm tin | Không phải bằng chứng đã red-team; rủi ro không áp dụng vẫn cần ghi quyết định/phạm vi. |
| NIST | [AI 600-1: Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) | Quản trị, nhận diện/bối cảnh rủi ro, đo và quản lý xuyên vòng đời, human oversight và incident handling | Không tự nhận đạt chứng nhận/pháp lý hoặc áp một framework quản trị cồng kềnh. |

## Cách áp dụng
[48 yêu cầu vòng đời](../planning/AI_AGENT_LIFECYCLE.csv) và [12 quyết định có điều kiện](../planning/AI_AGENT_OPTIONAL_DECISIONS.csv) là checklist nội bộ để rà nguồn→block→test→evidence. Đây là tổng hợp cho bài toán ENG01, không có một checklist công khai nào bảo đảm bao phủ mọi sản phẩm/mọi thay đổi tương lai.

Giữ ràng buộc đã duyệt: CORE giữ risk; nguồn tham chiếu không xác minh vụ việc; bằng chứng người kể/mock/độc lập tách nhau; LLM không tự sửa P1/P2; không tự cài/chạy/gửi dữ liệu hoặc phát hành. Mọi đề xuất khác phải đi qua Decision Register/B00.
