package com.aiservice.application.port.out;

import java.time.Duration;

/** Counts uses of a key inside a fixed time window. Temporary state only, never a source of truth. */
public interface UsageCounter {
    /** Adds one use and returns the count in the current window (the first use opens the window). */
    long increment(String key, Duration window);
}
