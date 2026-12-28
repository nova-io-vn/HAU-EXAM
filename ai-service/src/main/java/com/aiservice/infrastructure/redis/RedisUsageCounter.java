package com.aiservice.infrastructure.redis;

import com.aiservice.application.port.out.UsageCounter;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.DefaultRedisScript;
import org.springframework.stereotype.Component;

import java.time.Duration;
import java.util.List;

@Component
public class RedisUsageCounter implements UsageCounter {
    private static final DefaultRedisScript<Long> INCREMENT = new DefaultRedisScript<>("""
            local count = redis.call('INCR', KEYS[1])
            if count == 1 or redis.call('PTTL', KEYS[1]) < 0 then
                redis.call('PEXPIRE', KEYS[1], ARGV[1])
            end
            return count
            """, Long.class);

    private static final DefaultRedisScript<String> SNAPSHOT = new DefaultRedisScript<>("""
            local count = redis.call('GET', KEYS[1]) or '0'
            return count .. ':' .. redis.call('PTTL', KEYS[1])
            """, String.class);

    private final StringRedisTemplate redis;

    public RedisUsageCounter(StringRedisTemplate redis) { this.redis = redis; }

    @Override
    public long increment(String key, Duration window) {
        Long count = redis.execute(INCREMENT, List.of(key), Long.toString(Math.max(1, window.toMillis())));
        if (count == null) throw new IllegalStateException("Redis did not return a usage count");
        return count;
    }

    @Override
    public Snapshot snapshot(String key) {
        String result = redis.execute(SNAPSHOT, List.of(key));
        if (result == null) throw new IllegalStateException("Redis did not return a usage snapshot");
        String[] parts = result.split(":", 2);
        return new Snapshot(Long.parseLong(parts[0]), Duration.ofMillis(Math.max(0, Long.parseLong(parts[1]))));
    }
}
