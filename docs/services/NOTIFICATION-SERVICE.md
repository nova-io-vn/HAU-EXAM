# Notification Service

## 1. Mục đích

Trung tâm tiếp nhận domain event và delivery notification: lưu in-app, WebSocket/STOMP, email SMTP, scheduled notification và device token/push adapter.

## 2. Domain/database

Package `com.notificationservice`; database `notification_db`; migrations tạo notifications, scheduled notifications/processed events và device tokens. Notification có userId, type, content, reference, read state.

## 3. API chính

`GET /api/v1/notifications`, `/unread-count`, `POST /api/v1/notifications/{id}/read`, `POST /api/v1/notifications/read-all`; `POST/DELETE /api/v1/notifications/devices` cho device token; `GET/PUT /api/v1/notifications/channels` (body `{ "email": boolean, "telegram": boolean }`, mọi role đã đăng nhập) để mỗi tài khoản bật/tắt kênh email và Telegram; scheduled notification controller. Support chat dùng `/api/v1/support/conversations/**`, danh sách admin dùng `/api/v1/admin/support/conversations`; tên/avatar người tham gia được frontend lấy qua projection của User Service, không truy cập chéo DB. WebSocket endpoint `/ws`, user destination `/user/queue/notifications`.

## 4. Event/recipient semantics

Consume event từ auth, user, question, AI và exam. `QUESTION_*` nhận recipient từ `createdBy`; `AI_*` từ `requestedBy`; registration/user approval từ `recipientUserId`; OTP dùng email delivery. Event version được kiểm tra và xử lý idempotent.

## 5. Scheduled/push/config

Email nghiệp vụ được gửi theo bản tổng hợp lúc 17:00 (giờ Việt Nam). Mỗi tài khoản nhận tối đa một bản trong ngày, chỉ khi có thông báo thuộc nhóm tổng hợp còn chưa đọc trong 24 giờ qua. Email có số lượng theo nhóm và liên kết tới trang Thông báo. OTP, kết quả xét duyệt tài khoản, phản hồi liên hệ và email kiểm tra SMTP được gửi theo yêu cầu tương ứng.

Bật/tắt kênh (bảng `notification_channel_preferences`, migration `V14`, mặc định bật cả hai): tắt email chỉ bỏ qua bản tổng hợp hằng ngày, không ảnh hưởng OTP, kết quả duyệt tài khoản và phản hồi liên hệ; tắt Telegram thì không gửi Telegram nhưng thông báo trong ứng dụng/WebSocket vẫn được lưu và gửi. Nếu không đọc được cấu hình kênh, hệ thống coi như kênh đang bật.

Có thể chỉnh lịch bằng `NOTIFICATION_EMAIL_DIGEST_CRON` và múi giờ bằng `NOTIFICATION_EMAIL_DIGEST_TIMEZONE`. Đặt cron thành `-` để tắt bản tổng hợp. Trạng thái gửi được chặn trùng theo tài khoản và ngày trong PostgreSQL.

Scheduled audience resolve qua User Service REST, không truy cập user DB; empty audience/failure chuyển FAILED. Expo push adapter và device-token API có trong source, nhưng provider thật/OS permission chưa live test. SMTP, WebSocket origin, User Service URL và internal token lấy từ profile/env. Port `8086`.
