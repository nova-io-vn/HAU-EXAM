# 7. Redis

Redis không thay thế PostgreSQL làm source of truth.

| Service | Sử dụng đã thấy trong source |
|---|---|
| Auth | OTP reset password (TTL 5 phút, đếm lần nhập), cooldown gửi OTP, đếm đăng nhập sai theo mã giảng viên |
| Gateway | Redis rate limiter |
| AI | Đếm lượt dùng AI theo người dùng (cửa sổ 1 giờ); job chính vẫn lưu PostgreSQL |
| Các service khác | Không ghi nhận cache nghiệp vụ chung nếu source không có adapter tương ứng |

OTP có TTL. Cache/rate limit nếu bật phải có TTL/eviction phù hợp. Không lưu password plaintext, token nhạy cảm hoặc OTP trong log.
