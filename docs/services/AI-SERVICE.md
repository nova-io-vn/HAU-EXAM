# AI Service

## 1. Mục đích

Upload document, lưu AI job, gọi provider, tạo structured question result và chatbot. Không có deployable AI Worker riêng.

## 2. Domain/database

Package `com.aiservice`; database `ai_db`; [migrations V1–V12](../../ai-service/docs/DATABASE.md). Job có `PENDING`, `PROCESSING`, `COMPLETED`, `FAILED`, `CANCELLED`, `RETRIED`, requestedBy, document/context và resultReference.

## 3. API chính

`POST/GET /api/v1/documents`, `/api/v1/documents/{id}`; `POST /api/v1/ai/generate/questions`, `/api/v1/ai/analyze`, `/api/v1/chat`; `GET /api/v1/ai/jobs/{id}`. Yêu cầu tạo câu hỏi cần `subjectId` và `chapterId`. Tài liệu thuộc quyền sở hữu của giảng viên là bắt buộc với các chế độ dùng học liệu. `topicId` là tùy chọn. SYSTEM_ADMIN quản lý kho tri thức trợ lý qua `GET/POST /api/v1/admin/ai-policy/documents`, `PATCH /{id}?enabled=...`, `POST /{id}/reprocess` và `DELETE /{id}`; response tài liệu có `chunkCount` để giao diện theo dõi kết quả lập chỉ mục. Internal result endpoint nằm trong `AiWorkspaceController` và yêu cầu internal token. Chi tiết request/response phải đối chiếu controller tương ứng.

`POST /api/v1/ai/system-help` nhận `message` và `previousQuestion` tùy chọn (câu hỏi trước của người dùng, tối đa 1000 ký tự). Trợ lý dùng quy tắc xác thực cục bộ cho quyền duyệt câu hỏi, trạng thái đăng ký và hướng dẫn tạo câu hỏi; khi AI provider lỗi, fallback không suy đoán nội dung thiếu nguồn. SYSTEM_ADMIN có thể cấu hình `OPENAI`, `GEMINI` hoặc `MISTRAL` cùng model được hỗ trợ qua `/api/v1/admin/ai-settings`; key được mã hóa ở backend và không đưa vào source/YAML.

## 4. Async/event

Request generation trả job theo pattern 202; consumer xử lý `ai.generation.requested` và publish `ai.generation.completed`/`failed`. Completion payload gồm jobId, requestedBy, facultyId, subjectId, chapterId, topicId, resultReference. Retry phân loại malformed/non-retryable/retryable và có DLQ.

## 5. Security/config/test

JWT bảo vệ API người dùng. Internal result endpoint yêu cầu `X-Internal-Service-Token`; token bắt buộc trong Docker/prod. Provider mặc định dùng `AI_API_KEY`; khi SYSTEM_ADMIN lưu cấu hình Gemini trong DB, runtime dùng key/model đã lưu. Trợ lý hướng dẫn hệ thống có fallback theo role khi provider tạm thời lỗi. Storage mặc định local profile. Port `8085`.

Xem [các chế độ tạo sinh](../08-AI.md) và [API AI](../../ai-service/docs/API.md).

Ảnh minh họa câu hỏi AI (`imageMode`: trích ảnh tài liệu hoặc tạo ảnh bằng Gemini/OpenAI): xem [08-AI.md](../08-AI.md#ảnh-minh-họa-cho-câu-hỏi-ai).
