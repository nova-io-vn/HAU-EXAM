package com.aiservice.application;

import com.aiservice.application.port.out.UsageCounter;
import com.aiservice.application.service.AiUsagePolicy;
import com.aiservice.domain.exception.UsageLimitExceededException;
import org.junit.jupiter.api.Test;

import java.time.Duration;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class AiUsagePolicyTest {
    private final Map<String, Long> counts = new HashMap<>();
    private final UsageCounter counter = (key, window) -> counts.merge(key, 1L, Long::sum);

    @Test void allowsUpToTheLimitThenRejects() {
        AiUsagePolicy policy = new AiUsagePolicy(counter, 2, 5, 5);
        UUID user = UUID.randomUUID();
        policy.checkJob(user);
        policy.checkJob(user);
        assertThatThrownBy(() -> policy.checkJob(user)).isInstanceOf(UsageLimitExceededException.class);
    }

    @Test void countsEachUserAndFeatureSeparately() {
        AiUsagePolicy policy = new AiUsagePolicy(counter, 1, 1, 1);
        UUID first = UUID.randomUUID();
        policy.checkJob(first);
        assertThatCode(() -> policy.checkJob(UUID.randomUUID())).doesNotThrowAnyException();
        assertThatCode(() -> policy.checkChatMessage(first)).doesNotThrowAnyException();
        assertThatCode(() -> policy.checkHelpQuestion(first)).doesNotThrowAnyException();
    }

    @Test void staysAvailableWhenTheCounterFails() {
        UsageCounter broken = (String key, Duration window) -> { throw new IllegalStateException("redis down"); };
        AiUsagePolicy policy = new AiUsagePolicy(broken, 1, 1, 1);
        assertThatCode(() -> policy.checkJob(UUID.randomUUID())).doesNotThrowAnyException();
    }
}
