package com.authservice.application.port.out;

/**
 * Per-account brute-force protection. The gateway limits requests per IP; this limits failed
 * password checks per lecturer code, so guessing from many IPs is still bounded.
 */
public interface LoginAttemptGuard {
    /** True while the identity is temporarily blocked after too many failed logins. */
    boolean isBlocked(String identity);

    /** Records a failed password check and blocks the identity once the threshold is reached. */
    void recordFailure(String identity);

    /** Clears the failure counter after a successful login or password reset. */
    void reset(String identity);
}
