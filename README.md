# HAU Exam

Hệ thống hỗ trợ Đại học Kiến trúc Hà Nội biên soạn, tạo sinh và xét duyệt câu hỏi trắc nghiệm, quản lý cấu trúc kiến thức, phân công, độ bao phủ và sinh bộ đề theo ma trận. Bộ đề được xuất PDF để sử dụng ngoài hệ thống.

- [Tài liệu kỹ thuật](docs/README.md)
- [Website React/Vite](https://github.com/nova-io-vn/hau-exam-web)
- [Ứng dụng React Native/Expo](https://github.com/nova-io-vn/hau-exam-app)
- [Quy tắc phát triển và ranh giới kiến trúc](AGENTS.md)

## Chạy môi trường phát triển

Backend dùng Java 21, Spring Boot và Maven. Docker Compose định nghĩa tám dịch vụ Spring, website và ba thành phần hạ tầng PostgreSQL, Redis, RabbitMQ.

1. Clone repository web vào thư mục `hau-exam` bên dưới repository này để Docker Compose tìm được mã nguồn web.
2. Tạo `.env` từ `.env.example` và điền cấu hình phát triển. Giữ `.env` ngoài Git.
3. Chạy `docker compose config --quiet` để kiểm tra cấu hình, rồi chạy `docker compose up -d --build`.
4. Kiểm tra bằng `docker compose ps`. Mặc định Gateway dùng `http://localhost:8080`.
5. Chạy `docker compose down` để dừng và giữ volume.

Xem [hướng dẫn Docker](docs/09-DOCKER-DEPLOYMENT.md) và [quy trình kiểm thử](docs/10-KIEM-THU.md).
