package com.aiservice.application.service;

import com.aiservice.application.port.out.JobQuotaSettings;
import com.aiservice.application.port.out.UsageCounter;
import com.aiservice.domain.exception.UsageLimitExceededException;
import com.aiservice.domain.model.JobQuota;
import com.aiservice.domain.model.JobQuota.Period;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.time.Clock;
import java.time.DayOfWeek;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.time.temporal.TemporalAdjusters;
import java.util.UUID;

@Service
public class AiUsagePolicy {
    private static final Logger log = LoggerFactory.getLogger(AiUsagePolicy.class);
    private static final Duration HOUR = Duration.ofHours(1);
    private static final ZoneId QUOTA_ZONE = ZoneId.of("Asia/Ho_Chi_Minh");

    private final UsageCounter counter;
    private final JobQuotaSettings settings;
    private final Clock clock;
    private final int jobsPerHour;
    private final int chatMessagesPerHour;
    private final int helpQuestionsPerHour;

    public AiUsagePolicy(UsageCounter counter, JobQuotaSettings settings, Clock clock,
                         @Value("${ai.usage.jobs-per-hour:30}") int jobsPerHour,
                         @Value("${ai.usage.chat-messages-per-hour:120}") int chatMessagesPerHour,
                         @Value("${ai.usage.help-questions-per-hour:120}") int helpQuestionsPerHour) {
        this.counter = counter;
        this.settings = settings;
        this.clock = clock;
        this.jobsPerHour = jobsPerHour;
        this.chatMessagesPerHour = chatMessagesPerHour;
        this.helpQuestionsPerHour = helpQuestionsPerHour;
    }

    public JobQuota quota() {
        return settings.find().orElseGet(() -> new JobQuota(jobsPerHour, Period.HOUR));
    }

    public JobQuota saveQuota(JobQuota quota, UUID actor) {
        if (quota.limit() < 1 || quota.limit() > 100_000 || quota.period() == null) {
            throw new IllegalArgumentException("Invalid job quota");
        }
        settings.save(quota, actor, clock.instant());
        return quota;
    }

    public QuotaStatus status(UUID user) {
        JobQuota quota = quota();
        if (quota.limit() <= 0) return new QuotaStatus(quota, null, null);
        Instant now = clock.instant();
        Window window = window(user, quota.period(), now);
        try {
            var snapshot = counter.snapshot(window.key());
            Instant resetsAt = window.endsAt();
            if (quota.period() == Period.HOUR && !snapshot.remainingWindow().isZero()) {
                resetsAt = now.plus(snapshot.remainingWindow());
            }
            return new QuotaStatus(quota, Math.max(0, quota.limit() - snapshot.count()), resetsAt);
        } catch (RuntimeException ex) {
            log.warn("AI usage snapshot unavailable; errorType={}", ex.getClass().getSimpleName());
            return new QuotaStatus(quota, null, null);
        }
    }

    public void checkJob(UUID user) {
        JobQuota quota = quota();
        if (quota.limit() <= 0) return;
        Instant now = clock.instant();
        Window window = window(user, quota.period(), now);
        check("jobs", window.key(), window.endsAt() == null ? HOUR : Duration.between(now, window.endsAt()), quota.limit());
    }

    public void checkChatMessage(UUID user) { check("chat", "ai:usage:chat:" + user, HOUR, chatMessagesPerHour); }
    public void checkHelpQuestion(UUID user) { check("help", "ai:usage:help:" + user, HOUR, helpQuestionsPerHour); }

    private Window window(UUID user, Period period, Instant now) {
        String prefix = "ai:usage:jobs:" + user;
        if (period == Period.HOUR) return new Window(prefix, null);
        LocalDate today = now.atZone(QUOTA_ZONE).toLocalDate();
        LocalDate start = switch (period) {
            case DAY -> today;
            case WEEK -> today.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY));
            case MONTH -> today.withDayOfMonth(1);
            case HOUR -> throw new IllegalStateException();
        };
        LocalDate end = switch (period) {
            case DAY -> start.plusDays(1);
            case WEEK -> start.plusWeeks(1);
            case MONTH -> start.plusMonths(1);
            case HOUR -> throw new IllegalStateException();
        };
        return new Window(prefix + ":" + period + ":" + start, end.atStartOfDay(QUOTA_ZONE).toInstant());
    }

    private void check(String feature, String key, Duration window, int limit) {
        if (limit <= 0) return;
        long used;
        try {
            used = counter.increment(key, window);
        } catch (RuntimeException ex) {
            log.warn("AI usage counter unavailable; feature={} errorType={}", feature, ex.getClass().getSimpleName());
            return;
        }
        if (used > limit) throw new UsageLimitExceededException("AI usage limit reached. Try again later");
    }

    private record Window(String key, Instant endsAt) {}
    public record QuotaStatus(JobQuota quota, Long remaining, Instant resetsAt) {}
}
