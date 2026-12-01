> **Vị trí đặt file:** `docs/SECURITY.md`

# Security Baseline

> Bản giải thích tiếng Việt dùng cho bàn giao/báo cáo nằm tại [07-BAO-MAT.md](07-BAO-MAT.md).

## Authentication

JWT access/refresh token do Auth Service ký bằng RS256. Private key chỉ tồn tại
tại Auth Service và phải lấy từ secret/environment trong production. Auth expose
public JWKS tại `/.well-known/jwks.json`; Gateway và resource services chỉ nhận
public key qua `jwk-set-uri`. JWT gồm `sub`, `lecturerCode`, `role`, `facultyId`
khi có, `jti`, `iat`, `exp`; role/faculty lấy từ security snapshot đã đồng bộ.
Khóa tạm ở local có mã nhận diện theo dấu vân tay của khóa công khai. Khi Auth
khởi động lại và tạo khóa mới, JWT cấp trước đó hết hiệu lực. Production cần
cấu hình cặp khóa bền vững.

-   Login bằng `lecturerCode + password`.
-   JWT Access Token + Refresh Token.

### Phiên trình duyệt

Web gửi `POST` đến `/api/v1/auth/web/login`, `/api/v1/auth/web/refresh` và
`/api/v1/auth/web/logout`. Các yêu cầu gửi `X-HAU-Web-Auth: 1` và credentials.
Auth Service kiểm tra `Origin`
theo danh sách chính xác `WEB_AUTH_ALLOWED_ORIGINS`. Gateway phải cho phép
cùng origin qua `CORS_ALLOWED_ORIGINS` và cho phép header này trong preflight.
Hai biến nhận danh sách phân tách bằng dấu phẩy. Trên production, frontend và
API cần dùng HTTPS và cùng site để trình duyệt gửi cookie `SameSite=Strict`.

Refresh token chỉ nằm trong cookie host-only `HttpOnly; Secure; SameSite=Strict`
giới hạn tại `/api/v1/auth/web`. Web giữ access token trong bộ nhớ và dùng
Bearer cho API nghiệp vụ và WebSocket. Nếu chọn ghi nhớ, hạn cookie bám theo
hạn refresh token. Nếu bỏ chọn, trình duyệt quản lý cookie theo phiên. Làm mới
phiên thay refresh token một lần. Đăng xuất thu hồi refresh token, xóa cookie
và xóa phiên trong các tab cùng origin. Access token đã cấp hết hiệu lực theo
thời hạn của nó. Các phiên web lưu kiểu cũ cần đăng nhập lại sau khi cập nhật.

Luồng `/api/v1/auth/login`, `/refresh` và `/logout` dạng JSON của ứng dụng di
động giữ nguyên. Triển khai web và Gateway với Auth Service tương thích trước
khi chuyển lưu lượng. Dùng HTTPS hoặc địa chỉ loopback khi kiểm thử cookie
cục bộ và dùng nhất quán một hostname cho web và API.
-   BCrypt cho password.
-   Tài khoản mới ở `PENDING_APPROVAL`.
-   Chỉ tài khoản hợp lệ/ACTIVE mới được đăng nhập.
-   OTP quên mật khẩu có TTL và chỉ dùng một lần.

## Authorization

Role: `SYSTEM_ADMIN`, `SUBJECT_ADMIN`, `USER`.

Ngoài role, các nghiệp vụ chuyên môn phải kiểm tra Faculty Data Scope.
`SUBJECT_ADMIN` khoa A không được duyệt dữ liệu khoa B.

## Input/Output

-   Validate request bằng Jakarta Validation.
-   Business validation ở Application/Domain.
-   Không expose JPA Entity.
-   Không trả stacktrace.
-   Không tin `userId`, `role`, `facultyId` do client tự gửi nếu thông
    tin đó phải lấy từ identity đã xác thực.

## Secrets

Secret đi qua environment variables/config secret store. `.env` thật
không commit Git.

## Logging

Không log: - password; - OTP; - access/refresh token; - API key; - SMTP
password; - DB password.

Dùng correlation ID để trace thay vì dữ liệu nhạy cảm.
