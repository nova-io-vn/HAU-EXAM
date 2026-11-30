# Cơ sở dữ liệu Exam Service

Exam Service lưu ma trận, bộ đề và thứ tự câu hỏi, phương án theo phiên bản. Dữ liệu từ Question Service được tham chiếu bằng định danh.

PostgreSQL `exam_db` có 7 bảng theo migration hiện tại.

| Bảng | Migration tạo bảng |
|---|---|
| `exam_matrices` | V2 |
| `exam_matrix_rules` | V2 |
| `exam_templates` | V2 |
| `exams` | V2 |
| `exam_versions` | V2 |
| `exam_question_references` | V2 |
| `exam_version_options` | V4 |

Xem [migration](../src/main/resources/db/migration/) để tra cứu cột, khóa, chỉ mục và thay đổi lược đồ. Định danh xuyên dịch vụ là tham chiếu logic.
