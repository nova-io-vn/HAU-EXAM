package com.examservice.presentation.advice;

import com.examservice.domain.exception.ForbiddenException;
import com.examservice.domain.exception.InsufficientQuestionsException;
import com.examservice.domain.exception.InvalidMatrixException;
import com.examservice.domain.exception.NotFoundException;
import com.examservice.presentation.response.ApiResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.core.NestedExceptionUtils;
import org.springframework.http.HttpStatus;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class GlobalExceptionHandler {
    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    @ExceptionHandler(NotFoundException.class)
    @ResponseStatus(HttpStatus.NOT_FOUND)
    ApiResponse<Void> notFound(Exception error) {
        return err("RESOURCE_NOT_FOUND", error.getMessage());
    }

    @ExceptionHandler({ForbiddenException.class, AccessDeniedException.class})
    @ResponseStatus(HttpStatus.FORBIDDEN)
    ApiResponse<Void> forbidden(Exception error) {
        return err("FORBIDDEN", error.getMessage());
    }

    @ExceptionHandler(InsufficientQuestionsException.class)
    @ResponseStatus(HttpStatus.UNPROCESSABLE_ENTITY)
    ApiResponse<Void> insufficient(Exception error) {
        return err("INSUFFICIENT_APPROVED_QUESTIONS", error.getMessage());
    }

    @ExceptionHandler({InvalidMatrixException.class, IllegalArgumentException.class, MethodArgumentNotValidException.class})
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    ApiResponse<Void> bad(Exception error) {
        return err("INVALID_EXAM_MATRIX",
                error instanceof MethodArgumentNotValidException ? "Request validation failed" : error.getMessage());
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    ApiResponse<Void> unreadable() {
        return err("INVALID_EXAM_MATRIX", "Request body is invalid");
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
