# Kiểm thử HAU Exam

| Phạm vi | Lệnh kiểm tra |
|---|---|
| Backend | `mvn clean verify` ở thư mục gốc |
| Web | `npm test`, `npm run lint`, `npm run build` trong `hau-exam/` |
| Web E2E | `npm run test:e2e` trong `hau-exam/`. Playwright dùng fixture tại ranh giới Gateway. |
| Mobile | `npm run typecheck`, `npm run lint`, `npm run validate:export` trong `hau-exam-app/` |

Khi báo cáo kết quả, ghi phiên bản mã nguồn, môi trường, lệnh và kết quả thực tế. Kiểm tra liên dịch vụ, SMTP, nhà cung cấp AI, WebSocket và push trên thiết bị cần minh chứng riêng từ môi trường chạy. Xem [báo cáo QA lịch sử](QA_REPORT_2026-10-28.md).
