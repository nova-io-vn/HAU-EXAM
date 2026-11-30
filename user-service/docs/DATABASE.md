# Cơ sở dữ liệu User Service

User Service sở hữu hồ sơ, khoa và vai trò. Vai trò nằm trực tiếp trên hồ sơ. Mã khoa được tham chiếu qua `user_profiles.faculty_id`.

PostgreSQL `user_db` có 7 bảng theo migration hiện tại.

| Bảng | Migration tạo bảng |
|---|---|
| `user_profiles` | V2 |
| `processed_events` | V2 |
| `faculties` | V3 |
| `user_onboarding_states` | V6 |
| `cloudinary_settings` | V7 |
| `vercel_analytics_settings` | V8 |
| `system_branding` | V9 |

Xem [migration](../src/main/resources/db/migration/) để tra cứu cột, khóa, chỉ mục và thay đổi lược đồ. Định danh xuyên dịch vụ là tham chiếu logic.
