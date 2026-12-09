package com.aiservice.domain.exception;

/** A user has used an AI feature more often than the configured limit allows. */
public class UsageLimitExceededException extends RuntimeException {
    public UsageLimitExceededException(String message) { super(message); }
}
