# 8. Bảo mật

Auth ký access token bằng RS256 và công bố public key qua `/.well-known/jwks.json`. Gateway và resource service xác thực bằng JWKS. Claim chính gồm `sub`, `lecturerCode`, `role`, `facultyId` nếu có, `jti`, `iat`, `exp`.

Ba role hợp lệ là `SYSTEM_ADMIN`, `SUBJECT_ADMIN`, `USER`. Role trong token lấy từ security snapshot đã đồng bộ, không phải giá trị do client gửi.

Gateway chỉ xác thực token và route; Question Service kiểm tra nghiệp vụ. SUBJECT_ADMIN của `CNTT` không được approve question thuộc khoa Kiến trúc; trường hợp này trả 403.

Các biện pháp khác: BCrypt, OTP Redis có TTL, request/domain validation, Gateway rate limit, `INTERNAL_SERVICE_TOKEN` cho internal API, secret qua environment/profile và global exception handler không trả stack trace. Không log password, access token, refresh token hoặc OTP.

## Giới hạn tần suất và chống dò

| Lớp | Phạm vi | Giới hạn mặc định | Mã lỗi |
|---|---|---|---|
| Gateway | Mọi API, theo địa chỉ client | 50 req/s, burst 100 | HTTP 429 |
| Gateway | Đăng nhập, quên/đặt lại mật khẩu, OTP | 2 req/s, burst 5 | HTTP 429 |
| Gateway | Đăng ký, form liên hệ công khai | 3 lần liền, sau đó khoảng 1 lần/phút | HTTP 429 |
| Auth | Đăng nhập sai theo mã giảng viên (Redis `auth:login-fail:*`) | 10 lần sai thì khóa 15 phút | `TOO_MANY_LOGIN_ATTEMPTS` (429) |
| Auth | Gửi OTP theo mã giảng viên | Cách nhau 60 giây, tối đa 5 lần/giờ; vượt thì im lặng không gửi | Luôn trả `OTP_REQUESTED` |
| Auth | Nhập OTP | 5 lần cho mỗi mã, đếm nguyên tử trên Redis | `INVALID_OTP` |
| AI | Theo người dùng, cửa sổ 1 giờ (Redis `ai:usage:*`) | 30 job, 120 tin nhắn chat, 120 câu hỏi Kute | `AI_USAGE_LIMIT_EXCEEDED` (429) |

Các giá trị chỉnh được qua `AUTH_RATE_*`, `PUBLIC_FORM_RATE_*`, `auth.login.max-failures`, `auth.login.lock-duration`, `ai.usage.*`.

Đăng nhập kiểm tra mật khẩu trước khi báo trạng thái tài khoản (chờ duyệt, từ chối, khóa), và vẫn chạy BCrypt với một hash giả khi mã giảng viên không tồn tại, để phản hồi và thời gian phản hồi không tiết lộ tài khoản nào tồn tại.

Rate limit của Gateway lấy địa chỉ từ kết nối TCP. Nếu triển khai sau reverse proxy hoặc CDN, mọi client sẽ chung địa chỉ của proxy; khi đó cần cấu hình chuyển tiếp địa chỉ thật (chỉ tin header `X-Forwarded-For` từ proxy của mình).

## Lỗi phía client

Các service trả 4xx thay vì 500 cho yêu cầu sai: JSON hỏng, sai kiểu tham số, thiếu tham số/part/header (`INVALID_REQUEST`, 400), sai method (405), sai content type (415), đường dẫn không tồn tại (404) và file vượt giới hạn upload (`FILE_TOO_LARGE`, 413).

## Upload ảnh

Question và User Service chỉ nhận JPEG, PNG, WebP (User thêm GIF), tối đa 5 MB, và kiểm tra chữ ký đầu file khớp với loại khai báo, để file SVG/HTML/PDF đổi tên thành ảnh bị từ chối trước khi lên Cloudinary.

## Cổng hạ tầng

Docker Compose chỉ publish PostgreSQL, Redis, RabbitMQ (kể cả trang quản trị 15672) và Eureka trên `INFRA_BIND_ADDRESS` (mặc định `127.0.0.1`). Eureka không có xác thực; nếu mở ra Internet, bên ngoài có thể đăng ký instance giả và nhận request đăng nhập.

Discrepancy tài liệu: root `AGENTS.md` còn một ví dụ tên `JWT_SECRET` ở phần hướng dẫn cũ; runtime source dùng RS256 key variables, không dùng biến đó.
# Bootstrap tài khoản quản trị ban đầu

Tài khoản quản trị hệ thống ban đầu được bootstrap từ biến môi trường khi triển
khai lần đầu. Password chỉ đi qua cấu hình runtime và được hash bằng password
encoder hiện tại; không hard-code vào Java/YAML, không log password/hash/token.
Auth Service phát event sang User Service để tạo profile, không truy cập chéo
database. Cơ chế kiểm tra theo lecturerCode/email và userId giúp restart hoặc
redelivery không tạo duplicate. Production phải cấp secret riêng và chỉ bật
bootstrap khi deployment cần cơ chế khởi tạo này.
