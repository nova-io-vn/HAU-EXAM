package com.aiservice.infrastructure.redis;

import com.aiservice.application.port.out.UsageCounter;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

import java.time.Duration;

@Component
public class RedisUsageCounter implements UsageCounter {
    private final StringRedisTemplate redis;

    public RedisUsageCounter(StringRedisTemplate redis) { this.redis = redis; }

    @Override
    public long increment(String key, Duration window) {
        Long count = redis.opsForValue().increment(key);
        Long ttl = redis.getExpire(key);
        // The first use opens the window; a key that somehow lost its TTL gets one again.
        if (count != null && (count == 1 || ttl == null || ttl < 0)) redis.expire(key, window);
        return count == null ? 0 : count;
    }
}
