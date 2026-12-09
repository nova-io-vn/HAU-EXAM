package com.examservice.presentation.advice;

import com.examservice.domain.exception.DomainException;
import com.examservice.domain.exception.ExamExportException;
import com.examservice.domain.exception.ForbiddenException;
import com.examservice.domain.exception.InsufficientQuestionsException;
import com.examservice.domain.exception.InvalidMatrixException;
import com.examservice.domain.exception.NotFoundException;
import com.examservice.domain.exception.UpstreamServiceException;
import com.examservice.presentation.response.ApiResponse;
import java.util.LinkedHashMap;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.core.NestedExceptionUtils;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.web.HttpRequestMethodNotSupportedException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.servlet.resource.NoResourceFoundException;

@RestControllerAdvice
public class GlobalExceptionHandler {
    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    @ExceptionHandler({NotFoundException.class, NoResourceFoundException.class})
    @ResponseStatus(HttpStatus.NOT_FOUND)
    ApiResponse<Void> notFound(Exception error) {
        return err("RESOURCE_NOT_FOUND", error instanceof NotFoundException ? error.getMessage() : "Resource not found");
    }

    @ExceptionHandler({ForbiddenException.class, AccessDeniedException.class})
    @ResponseStatus(HttpStatus.FORBIDDEN)
    ApiResponse<Void> forbidden(Exception error) {
        return err("FORBIDDEN", error.getMessage());
    }

    @ExceptionHandler(ExamExportException.class)
    ResponseEntity<ApiResponse<Void>> export(ExamExportException error) {
        HttpStatus status = switch (error.reason()) {
            case SOURCE_UNAVAILABLE -> HttpStatus.BAD_GATEWAY;
            case INVALID_DATA -> HttpStatus.UNPROCESSABLE_ENTITY;
            case RENDER_FAILED -> HttpStatus.INTERNAL_SERVER_ERROR;
        };
        String code = switch (error.reason()) {
            case SOURCE_UNAVAILABLE -> "EXAM_EXPORT_SOURCE_UNAVAILABLE";
            case INVALID_DATA -> "EXAM_EXPORT_INVALID_DATA";
            case RENDER_FAILED -> "EXAM_EXPORT_FAILED";
        };
        return ResponseEntity.status(status).body(err(code, error.getMessage()));
    }

    @ExceptionHandler(UpstreamServiceException.class)
    @ResponseStatus(HttpStatus.BAD_GATEWAY)
    ApiResponse<Void> upstream(UpstreamServiceException error) {
        log.warn("Dependent service failure: {}", error.getMessage());
        return err("UPSTREAM_SERVICE_UNAVAILABLE", error.getMessage());
    }

    @ExceptionHandler(InsufficientQuestionsException.class)
    @ResponseStatus(HttpStatus.UNPROCESSABLE_ENTITY)
    ApiResponse<Void> insufficient(Exception error) {
        return err("INSUFFICIENT_APPROVED_QUESTIONS", error.getMessage());
    }

    @ExceptionHandler(InvalidMatrixException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    ApiResponse<Void> invalidMatrix(InvalidMatrixException error) {
        return err("INVALID_EXAM_MATRIX", error.getMessage());
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    ApiResponse<Map<String, String>> validation(MethodArgumentNotValidException error) {
        Map<String, String> errors = new LinkedHashMap<>();
        error.getBindingResult().getFieldErrors().forEach(field -> errors.putIfAbsent(field.getField(), field.getDefaultMessage()));
        return new ApiResponse<>(false, "VALIDATION_ERROR", "Request validation failed", errors);
    }

    @ExceptionHandler(IllegalArgumentException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    ApiResponse<Void> invalidRequest(IllegalArgumentException error) {
        return err("INVALID_REQUEST", error.getMessage());
    }

    @ExceptionHandler({MissingServletRequestParameterException.class, MethodArgumentTypeMismatchException.class})
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    ApiResponse<Void> invalidParameter(Exception error) {
        String name = error instanceof MissingServletRequestParameterException missing ? missing.getParameterName()
                : ((MethodArgumentTypeMismatchException) error).getName();
        return err("INVALID_REQUEST", "Invalid request parameter: " + name);
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    ApiResponse<Void> unreadable() {
        return err("INVALID_REQUEST", "Request body is invalid");
    }

    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    @ResponseStatus(HttpStatus.METHOD_NOT_ALLOWED)
    ApiResponse<Void> methodNotAllowed() {
        return err("METHOD_NOT_ALLOWED", "HTTP method is not supported for this endpoint");
    }

    /** Remaining business rule violations that have no dedicated exception type. */
    @ExceptionHandler(DomainException.class)
    @ResponseStatus(HttpStatus.UNPROCESSABLE_ENTITY)
    ApiResponse<Void> domain(DomainException error) {
        return err("BUSINESS_RULE_VIOLATION", error.getMessage());
    }

    @ExceptionHandler(Exception.class)
    @ResponseStatus(HttpStatus.INTERNAL_SERVER_ERROR)
    ApiResponse<Void> unknown(Exception error) {
        Throwable cause = NestedExceptionUtils.getMostSpecificCause(error);
        StackTraceElement[] trace = cause.getStackTrace();
        log.error("Unexpected exam request failure: type={}, cause={}, location={}",
                error.getClass().getSimpleName(), cause.getClass().getSimpleName(),
                trace.length == 0 ? null : trace[0]);
        return err("INTERNAL_ERROR", "Unexpected server error");
    }

    private ApiResponse<Void> err(String code, String message) {
        return new ApiResponse<>(false, code, message, null);
    }
}
