package com.notificationservice.presentation.advice;

import com.notificationservice.application.exception.EmailDeliveryException;
import com.notificationservice.application.exception.EmailSettingsException;
import com.notificationservice.domain.exception.*;
import com.notificationservice.presentation.response.ApiErrorResponse;
import jakarta.servlet.http.HttpServletRequest;
import org.slf4j.*;
import org.springframework.http.*;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.*;

@RestControllerAdvice
public class GlobalExceptionHandler {
    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);
    /** A missing record looked up by id (e.g. repository.findById(id).orElseThrow()) is a 404, not a server error. */
    @ExceptionHandler(java.util.NoSuchElementException.class)
    ResponseEntity<ApiErrorResponse> notFound(java.util.NoSuchElementException e, HttpServletRequest r) { return response(HttpStatus.NOT_FOUND, "RESOURCE_NOT_FOUND", "Resource not found", r); }

    @ExceptionHandler(DomainException.class)
    ResponseEntity<ApiErrorResponse> domain(DomainException e, HttpServletRequest r) { HttpStatus s = e instanceof NotificationNotFoundException ? HttpStatus.NOT_FOUND : e instanceof ForbiddenNotificationAccessException ? HttpStatus.FORBIDDEN : HttpStatus.BAD_REQUEST; return response(s, e.getCode(), e.getMessage(), r); }
    @ExceptionHandler(EmailSettingsException.class)
    ResponseEntity<ApiErrorResponse> settings(EmailSettingsException e, HttpServletRequest r) { return response(HttpStatus.BAD_REQUEST, e.getCode(), e.getMessage(), r); }
    @ExceptionHandler(EmailDeliveryException.class)
    ResponseEntity<ApiErrorResponse> email(EmailDeliveryException e, HttpServletRequest r) { String message = switch (e.getCode()) { case "EMAIL_DELIVERY_DISABLED" -> "Gửi email đang bị tắt."; case "SMTP_CONFIGURATION_INVALID" -> e.getMessage(); case "SMTP_CREDENTIAL_DECRYPTION_FAILED" -> "Không thể đọc thông tin xác thực SMTP đã lưu."; case "SMTP_CONNECTION_FAILED" -> "Không thể kết nối tới máy chủ SMTP. Hãy kiểm tra host, cổng và chế độ bảo mật."; case "SMTP_AUTHENTICATION_FAILED" -> "SMTP từ chối thông tin đăng nhập. Hãy kiểm tra tài khoản và mật khẩu ứng dụng."; case "SMTP_TLS_FAILED" -> "Không thể thiết lập kết nối TLS với máy chủ SMTP."; default -> "Không thể gửi email kiểm tra."; }; HttpStatus status = switch (e.getCode()) { case "EMAIL_DELIVERY_DISABLED", "SMTP_CONFIGURATION_INVALID", "SMTP_CREDENTIAL_DECRYPTION_FAILED" -> HttpStatus.BAD_REQUEST; default -> HttpStatus.BAD_GATEWAY; }; return response(status, e.getCode(), message, r); }
    @ExceptionHandler({MethodArgumentNotValidException.class, IllegalArgumentException.class})
    ResponseEntity<ApiErrorResponse> bad(Exception e, HttpServletRequest r) {
        if (e instanceof IllegalArgumentException && e.getMessage() != null) {
            switch (e.getMessage()) {
                case "Image storage is not configured", "Could not upload support image", "Upload failed":
                    return response(HttpStatus.BAD_GATEWAY, "CHAT_IMAGE_UPLOAD_FAILED", "Không lưu được tệp. Vui lòng thử lại hoặc báo quản trị viên kiểm tra kho ảnh.", r);
                case "Unsupported image type", "Image signature is invalid":
                    return response(HttpStatus.BAD_REQUEST, "CHAT_IMAGE_TYPE", "Tệp không hợp lệ. Chọn PNG, JPEG, WebP, PDF, Word, Excel, PowerPoint, TXT hoặc MD.", r);
                case "Image size is invalid":
                    return response(HttpStatus.BAD_REQUEST, "CHAT_IMAGE_SIZE", "Tệp trống hoặc vượt giới hạn dung lượng.", r);
            }
        }
        return response(HttpStatus.BAD_REQUEST, "VALIDATION_ERROR", "Cấu hình hoặc yêu cầu chưa hợp lệ.", r); }
    @ExceptionHandler(AccessDeniedException.class)
    ResponseEntity<ApiErrorResponse> accessDenied(HttpServletRequest r) { return response(HttpStatus.FORBIDDEN, "FORBIDDEN", "This operation is not allowed", r); }
    /** Malformed or unsupported requests are the client's fault: answer 4xx instead of a 500. */
    @ExceptionHandler({org.springframework.http.converter.HttpMessageNotReadableException.class,
            org.springframework.web.method.annotation.MethodArgumentTypeMismatchException.class,
            org.springframework.web.bind.MissingServletRequestParameterException.class,
            org.springframework.web.bind.MissingRequestHeaderException.class,
            org.springframework.web.multipart.support.MissingServletRequestPartException.class,
            org.springframework.web.multipart.MultipartException.class,
            org.springframework.web.HttpRequestMethodNotSupportedException.class,
            org.springframework.web.HttpMediaTypeNotSupportedException.class,
            org.springframework.web.servlet.resource.NoResourceFoundException.class})
    ResponseEntity<ApiErrorResponse> clientError(Exception e, jakarta.servlet.http.HttpServletRequest req) {
        HttpStatus status; String code; String message;
        if (e instanceof org.springframework.web.multipart.MaxUploadSizeExceededException) {
            status = HttpStatus.valueOf(413); code = "FILE_TOO_LARGE"; message = "Uploaded file is too large";
        } else if (e instanceof org.springframework.web.HttpRequestMethodNotSupportedException) {
            status = HttpStatus.METHOD_NOT_ALLOWED; code = "METHOD_NOT_ALLOWED"; message = "HTTP method is not supported for this endpoint";
        } else if (e instanceof org.springframework.web.HttpMediaTypeNotSupportedException) {
            status = HttpStatus.UNSUPPORTED_MEDIA_TYPE; code = "UNSUPPORTED_MEDIA_TYPE"; message = "Content type is not supported";
        } else if (e instanceof org.springframework.web.servlet.resource.NoResourceFoundException) {
            status = HttpStatus.NOT_FOUND; code = "RESOURCE_NOT_FOUND"; message = "Resource not found";
        } else {
            status = HttpStatus.BAD_REQUEST; code = "INVALID_REQUEST"; message = "Request is malformed or missing a required value";
        }
        return response(status, code, message, req);
    }

    @ExceptionHandler(Exception.class)
    ResponseEntity<ApiErrorResponse> unexpected(Exception e, HttpServletRequest r) { log.error("Unexpected notification service error", e); return response(HttpStatus.INTERNAL_SERVER_ERROR, "INTERNAL_ERROR", "An unexpected error occurred", r); }
    private ResponseEntity<ApiErrorResponse> response(HttpStatus s, String c, String m, HttpServletRequest r) { return ResponseEntity.status(s).body(ApiErrorResponse.of(c, m, r.getRequestURI(), r.getHeader("X-Correlation-Id"))); }
}
