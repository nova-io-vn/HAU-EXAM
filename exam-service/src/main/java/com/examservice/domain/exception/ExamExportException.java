package com.examservice.domain.exception;

/** Failure while exporting a persisted exam version. The message is safe to show to the user. */
public class ExamExportException extends DomainException {
    public enum Reason { SOURCE_UNAVAILABLE, INVALID_DATA, RENDER_FAILED }

    private final Reason reason;

    public ExamExportException(Reason reason, String message) {
        super(message);
        this.reason = reason;
    }

    public Reason reason() {
        return reason;
    }
}
