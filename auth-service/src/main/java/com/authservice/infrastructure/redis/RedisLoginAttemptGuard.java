package com.authservice.infrastructure.redis;

import com.authservice.application.port.out.LoginAttemptGuard;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

import java.time.Duration;

/**
 * Counts failed logins per lecturer code in a fixed window. Reaching the threshold blocks the code
 * until the window expires. Redis is temporary state only: losing it just resets the counters.
 */
@Component
public class RedisLoginAttemptGuard implements LoginAttemptGuard {
    private final StringRedisTemplate redis;
    private final int maxFailures;
    private final Duration window;

    public RedisLoginAttemptGuard(StringRedisTemplate redis,
                                  @Value("${auth.login.max-failures:10}") int maxFailures,
                                  @Value("${auth.login.lock-duration:PT15M}") Duration window) {
        this.redis = redis;
        this.maxFailures = Math.max(1, maxFailures);
        this.window = window;
    }

    private String key(String identity) { return "auth:login-fail:" + identity; }

    @Override
    public boolean isBlocked(String identity) {
        String value = redis.opsForValue().get(key(identity));
        return value != null && Long.parseLong(value) >= maxFailures;
    }

    @Override
    public void recordFailure(String identity) {
        String key = key(identity);
        Long failures = redis.opsForValue().increment(key);
        // The first failure opens the window; reaching the limit restarts it as the lock period.
        // A key left without a TTL (e.g. a crash between INCR and EXPIRE) also gets one here.
        Long ttl = redis.getExpire(key);
        if (failures != null && (failures == maxFailures || ttl == null || ttl < 0)) redis.expire(key, window);
    }

    @Override
    public void reset(String identity) { redis.delete(key(identity)); }
}
