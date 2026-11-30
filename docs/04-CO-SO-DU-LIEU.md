# Cơ sở dữ liệu

Docker Compose khởi tạo sáu database nghiệp vụ trên một PostgreSQL server. Mỗi dịch vụ quản lý database của mình. Eureka và Gateway không có database nghiệp vụ. Tham chiếu xuyên dịch vụ sử dụng định danh logic.

| Service | Database | Số bảng | Migration mới nhất trong repo |
|---|---|---:|---|
| [Auth](../auth-service/docs/DATABASE.md) | `auth_db` | 3 | V5 |
| [User](../user-service/docs/DATABASE.md) | `user_db` | 7 | V10 |
| [Question](../question-service/docs/DATABASE.md) | `question_db` | 11 | V9 |
| [Exam](../exam-service/docs/DATABASE.md) | `exam_db` | 7 | V4 |
| [Ai](../ai-service/docs/DATABASE.md) | `ai_db` | 12 | V12 |
| [Notification](../notification-service/docs/DATABASE.md) | `notification_db` | 13 | V12 |

Tổng cộng **53 bảng** theo migration trong repo, chưa tính bảng tạm và lịch sử Flyway. Cần đối chiếu phiên bản migration ở từng môi trường chạy. Khi lược đồ thay đổi, tạo migration mới để giữ nguyên lịch sử Flyway.
