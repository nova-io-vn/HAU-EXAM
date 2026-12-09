# Kiểm thử HAU Exam

| Phạm vi | Lệnh kiểm tra |
|---|---|
| Backend | `mvn clean verify` ở thư mục gốc |
| Web | `npm test`, `npm run lint`, `npm run build` trong `hau-exam/` |
| Web E2E | `npm run test:e2e` trong `hau-exam/`. Playwright dùng fixture tại ranh giới Gateway. |
| Mobile | `npm run typecheck`, `npm run lint`, `npm run validate:export` trong `hau-exam-app/` |

Exam Service có test cho bố cục PDF (tiêu đề, chữ ký Trưởng khoa, ký tự đặc biệt, nhiều trang, ảnh câu hỏi/phương án, lỗi nguồn dữ liệu) và cho bộ tải ảnh an toàn `HttpExamImageAdapter`: `mvn -pl exam-service test`.

Khi báo cáo kết quả, ghi phiên bản mã nguồn, môi trường, lệnh và kết quả thực tế. Kiểm tra liên dịch vụ, SMTP, nhà cung cấp AI, WebSocket và push trên thiết bị cần minh chứng riêng từ môi trường chạy. Xem [báo cáo QA lịch sử](QA_REPORT_2026-10-28.md).
