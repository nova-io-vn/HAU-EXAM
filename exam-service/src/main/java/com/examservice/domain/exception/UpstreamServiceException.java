package com.examservice.domain.exception;

/** A dependent service (Question/User Service) was unreachable or answered with an unusable response. */
public class UpstreamServiceException extends DomainException {
    public UpstreamServiceException(String message) {
        super(message);
    }
}
