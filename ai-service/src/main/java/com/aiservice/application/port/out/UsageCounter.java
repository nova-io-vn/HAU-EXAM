package com.aiservice.application.port.out;

import java.time.Duration;

public interface UsageCounter {
    long increment(String key, Duration window);
    Snapshot snapshot(String key);

    record Snapshot(long count, Duration remainingWindow) {}
}
