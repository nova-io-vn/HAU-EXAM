package com.aiservice.presentation.advice;

import com.aiservice.domain.exception.*;
import com.aiservice.presentation.response.ApiResponse;
import org.springframework.http.*;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.web.server.ResponseStatusException;

@RestControllerAdvice
public class GlobalExceptionHandler {
    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);
    @ExceptionHandler(NotFoundException.class)
    @ResponseStatus(HttpStatus.NOT_FOUND)
    ApiResponse<Void> notFound(Exception e) {
        return err("RESOURCE_NOT_FOUND", e.getMessage());
    }
    @ExceptionHandler(ForbiddenException.class)
    @ResponseStatus(HttpStatus.FORBIDDEN)
    ApiResponse<Void> forbidden(ForbiddenException e) { return err(e.code(), e.getMessage()); }

    @ExceptionHandler(UsageLimitExceededException.class)
    @ResponseStatus(HttpStatus.TOO_MANY_REQUESTS)
    ApiResponse<Void> usageLimit(UsageLimitExceededException e) { return err("AI_USAGE_LIMIT_EXCEEDED", e.getMessage()); }

    @ExceptionHandler(AccessDeniedException.class)
    @ResponseStatus(HttpStatus.FORBIDDEN)
    ApiResponse<Void> accessDenied() { return err("FORBIDDEN", "This operation is not allowed"); }

    @ExceptionHandler({UnsupportedDocumentException.class, InvalidAiOutputException.class, IllegalArgumentException.class, MethodArgumentNotValidException.class})
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    ApiResponse<Void> bad(Exception e) {
        return err("VALIDATION_ERROR", e instanceof MethodArgumentNotValidException ? "Request validation failed" : e.getMessage());
    }
@ExceptionHandler(ResponseStatusException.class)
public ResponseEntity<ApiResponse<Void>> responseStatus(ResponseStatusException e) {
    return ResponseEntity.status(e.getStatusCode())
            .body(err("HTTP_ERROR", e.getReason() == null ? "Request failed" : e.getReason()));
}
    @ExceptionHandler(InvalidJobTransitionException.class)
    @ResponseStatus(HttpStatus.CONFLICT)
    ApiResponse<Void> conflict(Exception e) {
        return err("INVALID_JOB_TRANSITION", e.getMessage());
    }

    @ExceptionHandler(org.springframework.dao.PessimisticLockingFailureException.class)
    @ResponseStatus(HttpStatus.CONFLICT)
    ApiResponse<Void> busyJob() {
        return err("AI_JOB_BUSY", "Tác vụ đang được xử lý. Hãy cập nhật trạng thái rồi thử lại.");
    }

    @ExceptionHandler(ProviderException.class)
    @ResponseStatus(HttpStatus.BAD_GATEWAY)
    ApiResponse<Void> provider(ProviderException e) {
        log.warn("AI provider request failed; retryable={} errorType={}", e.retryable(), e.getClass().getSimpleName());
        return err("AI_PROVIDER_UNAVAILABLE", "AI provider is temporarily unavailable");
    }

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
    ResponseEntity<ApiResponse<Void>> clientError(Exception e, jakarta.servlet.http.HttpServletRequest req) {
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
        return ResponseEntity.status(status).body(err(code, message));
    }

    @ExceptionHandler(Exception.class)
    @ResponseStatus(HttpStatus.INTERNAL_SERVER_ERROR)
    ApiResponse<Void> unknown(Exception e) {
        log.error("Unexpected AI service error; errorType={}", e.getClass().getSimpleName(), e);
        return err("INTERNAL_ERROR", "Unexpected server error");
    }

    private ApiResponse<Void> err(String c, String m) {
        return new ApiResponse<>(false, c, m, null);
    }
}
