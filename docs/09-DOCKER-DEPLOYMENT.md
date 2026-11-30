# Docker và triển khai

`docker-compose.yml` định nghĩa 12 thành phần gồm Web, tám dịch vụ Spring và PostgreSQL, Redis, RabbitMQ. Ứng dụng mobile chạy riêng và kết nối Gateway. Tên miền website của dự án là `exam.nova.io.vn`. Cấu hình Compose mô tả môi trường trong repo.

Các container dùng mạng `hau-exam-network` và kết nối theo tên service. Backend dùng profile `docker`. Các volume `postgres_data`, `rabbitmq_data` và `ai_documents` phục vụ lưu dữ liệu.

Tạo `.env` từ `.env.example` và dùng cấu hình riêng cho môi trường phát triển.

```powershell
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose down
```

Giữ bí mật khi cấp cấu hình runtime, bao gồm tài khoản bootstrap, khóa JWT, mật khẩu hạ tầng và khóa tích hợp. Dùng `docker compose ps` và health check để xác nhận dịch vụ đang chạy.

## Tích hợp và khởi tạo tài khoản

- Docker Compose cấp cấu hình Cloudinary cho User, Question và Notification. Các biến `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` thuộc backend.
- User Service dùng `VERCEL_ANALYTICS_TOKEN`, `VERCEL_ANALYTICS_PROJECT_ID` và `VERCEL_ANALYTICS_TEAM_ID` tùy chọn để đọc số liệu truy cập. Giữ token ở backend.
- Môi trường phát triển có thể dùng nhóm biến `BOOTSTRAP_ADMIN_*` để khởi tạo Quản trị viên hệ thống. Xem `.env.example` để biết tên biến.
