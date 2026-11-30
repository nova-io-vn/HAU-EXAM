# Cơ sở dữ liệu Auth Service

Auth lưu thông tin đăng nhập, mật khẩu băm BCrypt, refresh token đã băm và sự kiện đã xử lý. OTP đặt lại mật khẩu được lưu trong Redis với TTL.

PostgreSQL `auth_db` có 3 bảng theo migration hiện tại.

| Bảng | Migration tạo bảng |
|---|---|
| `auth_accounts` | V2 |
| `refresh_tokens` | V3 |
| `auth_processed_events` | V4 |

Xem [migration](../src/main/resources/db/migration/) để tra cứu cột, khóa, chỉ mục và thay đổi lược đồ. Định danh xuyên dịch vụ là tham chiếu logic.
