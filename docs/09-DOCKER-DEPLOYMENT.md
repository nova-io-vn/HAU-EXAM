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
- Exam Service gọi Question Service và User Service qua Eureka (`http://question-service`, `http://user-service`). Có thể ghi đè bằng `EXAM_QUESTION_SERVICE_URL`, `EXAM_USER_SERVICE_URL`. Không đặt `localhost` vì RestClient `@LoadBalanced` coi host là tên service.
- Image Exam Service cài `fonts-liberation` và `fonts-dejavu-core` để PDF hiển thị đủ tiếng Việt. Ảnh trong đề chỉ được tải từ host trong thuộc tính `exam.pdf.image-hosts` (biến môi trường `EXAM_PDF_IMAGEHOSTS`, mặc định `res.cloudinary.com`), qua HTTPS, tối đa 10 MB và 15 giây mỗi ảnh.
- Môi trường phát triển có thể dùng nhóm biến `BOOTSTRAP_ADMIN_*` để khởi tạo Quản trị viên hệ thống. Xem `.env.example` để biết tên biến.
