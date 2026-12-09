package com.userservice.presentation.advice;

import com.userservice.domain.exception.*;
import com.userservice.application.exception.ImageUploadException;
import com.userservice.application.exception.WebAnalyticsException;
import com.userservice.presentation.response.*;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.ConstraintViolationException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.*;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.*;
import java.util.List;

@RestControllerAdvice
public class GlobalExceptionHandler {
    private static final Logger log=LoggerFactory.getLogger(GlobalExceptionHandler.class);
    @ExceptionHandler(MethodArgumentNotValidException.class)
    ResponseEntity<ApiErrorResponse> validation(MethodArgumentNotValidException ex,HttpServletRequest req){var errors=ex.getBindingResult().getFieldErrors().stream().map(e->new FieldValidationError(e.getField(),e.getDefaultMessage())).toList();return error(HttpStatus.BAD_REQUEST,"VALIDATION_ERROR","Request validation failed",errors,req);}
    @ExceptionHandler(ConstraintViolationException.class)
    ResponseEntity<ApiErrorResponse> constraint(ConstraintViolationException ex,HttpServletRequest req){var errors=ex.getConstraintViolations().stream().map(e->new FieldValidationError(e.getPropertyPath().toString(),e.getMessage())).toList();return error(HttpStatus.BAD_REQUEST,"VALIDATION_ERROR","Request validation failed",errors,req);}
    @ExceptionHandler(DomainException.class)
    ResponseEntity<ApiErrorResponse> domain(DomainException ex,HttpServletRequest req){HttpStatus status=switch(ex){case UserNotFoundException ignored->HttpStatus.NOT_FOUND;case ForbiddenOperationException ignored->HttpStatus.FORBIDDEN;case DuplicateUserException ignored->HttpStatus.CONFLICT;default->HttpStatus.BAD_REQUEST;};return error(status,ex.getCode(),ex.getMessage(),List.of(),req);}
    @ExceptionHandler(IllegalArgumentException.class)
    ResponseEntity<ApiErrorResponse> invalid(IllegalArgumentException ex,HttpServletRequest req){return error(HttpStatus.BAD_REQUEST,"INVALID_REQUEST","Invalid request",List.of(),req);}
    @ExceptionHandler(ImageUploadException.class)
    ResponseEntity<ApiErrorResponse> image(ImageUploadException ex,HttpServletRequest req){return error(HttpStatus.BAD_REQUEST,"IMAGE_UPLOAD_FAILED",ex.getMessage(),List.of(),req);}
    @ExceptionHandler(WebAnalyticsException.class)
    ResponseEntity<ApiErrorResponse> analytics(WebAnalyticsException ex,HttpServletRequest req){log.warn("Vercel Web Analytics request failed: {}",ex.getCause()==null?ex.getClass().getSimpleName():ex.getCause().getClass().getSimpleName());return error(HttpStatus.BAD_GATEWAY,"WEB_ANALYTICS_UNAVAILABLE",ex.getMessage(),List.of(),req);}
    @ExceptionHandler(AccessDeniedException.class)
    ResponseEntity<ApiErrorResponse> accessDenied(HttpServletRequest req){return error(HttpStatus.FORBIDDEN,"FORBIDDEN","This operation is not allowed",List.of(),req);}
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
        return error(status, code, message, java.util.List.of(), req);
    }

    @ExceptionHandler(Exception.class)
    ResponseEntity<ApiErrorResponse> unexpected(Exception ex,HttpServletRequest req){log.error("Unexpected user service error",ex);return error(HttpStatus.INTERNAL_SERVER_ERROR,"INTERNAL_ERROR","An unexpected error occurred",List.of(),req);}
    private ResponseEntity<ApiErrorResponse> error(HttpStatus s,String code,String msg,List<FieldValidationError> errors,HttpServletRequest req){return ResponseEntity.status(s).body(ApiErrorResponse.of(code,msg,req.getRequestURI(),req.getHeader("X-Correlation-Id"),errors));}
}
