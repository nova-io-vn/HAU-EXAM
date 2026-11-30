# Cơ sở dữ liệu Ai Service

AI Service lưu metadata học liệu, tác vụ, kết quả JSON, hội thoại, cơ sở tri thức và trace tạo sinh. Cột `ai_knowledge_chunks.embedding` có kiểu TEXT.

PostgreSQL `ai_db` có 12 bảng theo migration hiện tại.

| Bảng | Migration tạo bảng |
|---|---|
| `documents` | V2 |
| `ai_jobs` | V2 |
| `ai_results` | V2 |
| `processed_events` | V2 |
| `ai_chat_conversations` | V4 |
| `ai_chat_messages` | V4 |
| `ai_chat_attachments` | V4 |
| `ai_settings` | V5 |
| `ai_knowledge_documents` | V6 |
| `ai_knowledge_chunks` | V6 |
| `textbook_structure_drafts` | V10 |
| `ai_generation_traces` | V12 |

Xem [migration](../src/main/resources/db/migration/) để tra cứu cột, khóa, chỉ mục và thay đổi lược đồ. Định danh xuyên dịch vụ là tham chiếu logic.
