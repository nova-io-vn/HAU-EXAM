# Cơ sở dữ liệu Question Service

Question Service lưu cây kiến thức, phân công, câu hỏi và lịch sử xử lý. Độ phủ được tính khi truy vấn từ câu hỏi đã duyệt.

PostgreSQL `question_db` có 11 bảng theo migration hiện tại.

| Bảng | Migration tạo bảng |
|---|---|
| `subjects` | V2 |
| `chapters` | V2 |
| `topics` | V2 |
| `questions` | V2 |
| `question_options` | V2 |
| `question_review_history` | V2 |
| `processed_events` | V2 |
| `subject_lecturer_assignments` | V3 |
| `subject_faculty_scopes` | V4 |
| `knowledge_items` | V5 |
| `question_assignments` | V6 |

Xem [migration](../src/main/resources/db/migration/) để tra cứu cột, khóa, chỉ mục và thay đổi lược đồ. Định danh xuyên dịch vụ là tham chiếu logic.
