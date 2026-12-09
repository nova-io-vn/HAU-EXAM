package com.authservice.application.port.out;

import java.time.Instant;

public interface OtpStore {
    void save(String identity, String otpHash, Instant expiresAt);
    Verification verify(String identity, String otp);
    void markVerified(String identity, Instant expiresAt);
    boolean isVerified(String identity);
    void invalidate(String identity);

    /**
     * Reserves the right to send a new OTP. False while the identity is in its resend cooldown or
     * has reached the hourly limit; this stops OTP re-issue from resetting the attempt counter
     * indefinitely and stops email flooding.
     */
    boolean tryAcquireIssue(String identity);

    enum Verification { VALID, INVALID, EXPIRED, TOO_MANY_ATTEMPTS, NOT_FOUND }
}
