package com.authservice.infrastructure.redis;

import com.authservice.application.port.out.OtpStore;
import com.authservice.application.port.out.PasswordHasher;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;
import java.time.Duration;
import java.time.Instant;
import java.util.Map;

@Component
public class RedisOtpStore implements OtpStore {
    private static final int MAX_ATTEMPTS = 5;
    private static final Duration RESEND_COOLDOWN = Duration.ofSeconds(60);
    private static final Duration ISSUE_WINDOW = Duration.ofHours(1);
    private static final int MAX_ISSUES_PER_WINDOW = 5;
    private static final String HASH = "hash";
    private static final String ATTEMPTS = "attempts";

    private final StringRedisTemplate redis;
    private final PasswordHasher hasher;
    public RedisOtpStore(StringRedisTemplate redis, PasswordHasher hasher) { this.redis = redis; this.hasher = hasher; }
    private String key(String identity) { return "auth:otp:PASSWORD_RESET:" + identity; }

    public void save(String identity, String otpHash, Instant expiresAt) {
        String key = key(identity); redis.opsForHash().putAll(key, Map.of(HASH, otpHash, ATTEMPTS, "0", "verified", "false"));
        redis.expireAt(key, expiresAt);
    }

    public Verification verify(String identity, String otp) {
        String key = key(identity);
        Object hash = redis.opsForHash().get(key, HASH);
        if (hash == null) return Verification.NOT_FOUND;
        Long ttl = redis.getExpire(key);
        if (ttl != null && ttl <= 0) return Verification.EXPIRED;
        // Count the attempt atomically before checking, so parallel guesses cannot exceed the limit.
        Long attempts = redis.opsForHash().increment(key, ATTEMPTS, 1);
        if (attempts > MAX_ATTEMPTS) return Verification.TOO_MANY_ATTEMPTS;
        return hasher.matches(otp, String.valueOf(hash)) ? Verification.VALID : Verification.INVALID;
    }

    public void markVerified(String identity, Instant expiresAt) { redis.opsForHash().put(key(identity), "verified", "true"); redis.expireAt(key(identity), expiresAt); }
    public boolean isVerified(String identity) { return "true".equals(redis.opsForHash().get(key(identity), "verified")); }
    public void invalidate(String identity) { redis.delete(key(identity)); }

    public boolean tryAcquireIssue(String identity) {
        Boolean outsideCooldown = redis.opsForValue().setIfAbsent("auth:otp:cooldown:" + identity, "1", RESEND_COOLDOWN);
        if (!Boolean.TRUE.equals(outsideCooldown)) return false;
        String countKey = "auth:otp:issued:" + identity;
        Long issued = redis.opsForValue().increment(countKey);
        Long ttl = redis.getExpire(countKey);
        if (issued != null && (issued == 1 || ttl == null || ttl < 0)) redis.expire(countKey, ISSUE_WINDOW);
        return issued != null && issued <= MAX_ISSUES_PER_WINDOW;
    }
}
