package com.aiservice.application;

import com.aiservice.application.port.out.JobQuotaSettings;
import com.aiservice.application.port.out.UsageCounter;
import com.aiservice.application.service.AiUsagePolicy;
import com.aiservice.domain.exception.UsageLimitExceededException;
import com.aiservice.domain.model.JobQuota;
import org.junit.jupiter.api.Test;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

class AiUsagePolicyTest {
    private final Map<String, Long> counts = new HashMap<>();
    private final UsageCounter counter = new UsageCounter() {
        @Override public long increment(String key, Duration window) {
            return counts.merge(key, 1L, Long::sum);
        }
        @Override public Snapshot snapshot(String key) {
            return new Snapshot(counts.getOrDefault(key, 0L), Duration.ofMinutes(37));
        }
    };
    private final JobQuotaSettings settings = mock(JobQuotaSettings.class);
    private final Clock clock = Clock.fixed(Instant.parse("2026-12-31T16:00:00Z"), ZoneOffset.UTC);

    @Test void allowsUpToTheLimitThenRejects() {
        AiUsagePolicy policy = new AiUsagePolicy(counter, settings, clock, 2, 5, 5);
        UUID user = UUID.randomUUID();
        policy.checkJob(user);
        policy.checkJob(user);
        assertThatThrownBy(() -> policy.checkJob(user)).isInstanceOf(UsageLimitExceededException.class);
        assertThat(policy.status(user).remaining()).isZero();
        assertThat(policy.status(user).resetsAt()).isEqualTo(Instant.parse("2026-12-31T16:37:00Z"));
    }

    @Test void countsEachUserAndFeatureSeparately() {
        AiUsagePolicy policy = new AiUsagePolicy(counter, settings, clock, 1, 1, 1);
        UUID first = UUID.randomUUID();
        policy.checkJob(first);
        assertThatCode(() -> policy.checkJob(UUID.randomUUID())).doesNotThrowAnyException();
        assertThatCode(() -> policy.checkChatMessage(first)).doesNotThrowAnyException();
        assertThatCode(() -> policy.checkHelpQuestion(first)).doesNotThrowAnyException();
    }

    @Test void readsNewQuotaWithoutRestartAndUsesVietnamCalendarBoundaries() {
        AiUsagePolicy policy = new AiUsagePolicy(counter, settings, clock, 30, 1, 1);
        UUID user = UUID.randomUUID();
        when(settings.find()).thenReturn(Optional.of(new JobQuota(2, JobQuota.Period.DAY)));
        policy.checkJob(user);
        assertThat(policy.status(user).remaining()).isEqualTo(1L);
        assertThat(policy.status(user).resetsAt()).isEqualTo(Instant.parse("2026-12-31T17:00:00Z"));

        when(settings.find()).thenReturn(Optional.of(new JobQuota(3, JobQuota.Period.WEEK)));
        policy.checkJob(user);
        assertThat(policy.status(user).remaining()).isEqualTo(2L);
        assertThat(policy.status(user).resetsAt()).isEqualTo(Instant.parse("2027-01-03T17:00:00Z"));

        when(settings.find()).thenReturn(Optional.of(new JobQuota(3, JobQuota.Period.MONTH)));
        policy.checkJob(user);
        assertThat(policy.status(user).remaining()).isEqualTo(2L);
        assertThat(policy.status(user).resetsAt()).isEqualTo(Instant.parse("2026-12-31T17:00:00Z"));
        AiUsagePolicy nextMonth = new AiUsagePolicy(counter, settings,
                Clock.offset(clock, Duration.ofHours(1)), 30, 1, 1);
        assertThat(nextMonth.status(user).remaining()).isEqualTo(3L);
    }

    @Test void staysAvailableWhenTheCounterFailsAndDoesNotShowAnInventedBalance() {
        UsageCounter broken = mock(UsageCounter.class);
        when(broken.increment(anyString(), any())).thenThrow(new IllegalStateException("redis down"));
        when(broken.snapshot(anyString())).thenThrow(new IllegalStateException("redis down"));
        AiUsagePolicy policy = new AiUsagePolicy(broken, settings, clock, 1, 1, 1);
        UUID user = UUID.randomUUID();
        assertThatCode(() -> policy.checkJob(user)).doesNotThrowAnyException();
        assertThat(policy.status(user).remaining()).isNull();
    }
}