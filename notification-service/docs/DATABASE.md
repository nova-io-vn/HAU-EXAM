# Cơ sở dữ liệu Notification Service

Notification Service lưu thông báo, lịch gửi, đăng ký thiết bị, liên hệ, SMTP, chat và Telegram. Tệp đính kèm được tham chiếu qua URL. Mật khẩu SMTP và token bot được mã hóa.

PostgreSQL `notification_db` có 13 bảng theo migration hiện tại.

| Bảng | Migration tạo bảng |
|---|---|
| `notifications` | V2 |
| `scheduled_notifications` | V2 |
| `processed_events` | V2 |
| `device_tokens` | V3 |
| `contact_requests` | V4 |
| `email_settings` | V5 |
| `support_conversations` | V6 |
| `support_messages` | V6 |
| `support_attachments` | V6 |
| `telegram_bot_settings` | V9 |
| `telegram_connections` | V9 |
| `telegram_link_tokens` | V9 |
| `telegram_preferences` | V9 |

Xem [migration](../src/main/resources/db/migration/) để tra cứu cột, khóa, chỉ mục và thay đổi lược đồ. Định danh xuyên dịch vụ là tham chiếu logic.
