package com.aiservice.application.service;

import com.aiservice.application.port.out.UsageCounter;
import com.aiservice.domain.exception.UsageLimitExceededException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.util.UUID;

/**
 * Per-user limits on calls that reach the paid AI provider. The gateway limits requests per IP;
 * this bounds what one account can spend, whichever IPs it uses.
 */
@Service
public class AiUsagePolicy {
    private static final Logger log = LoggerFactory.getLogger(AiUsagePolicy.class);
    private static final Duration WINDOW = Duration.ofHours(1);

    private final UsageCounter counter;
    private final int jobsPerHour;
    private final int chatMessagesPerHour;
    private final int helpQuestionsPerHour;

    public AiUsagePolicy(UsageCounter counter,
                         @Value("${ai.usage.jobs-per-hour:30}") int jobsPerHour,
                         @Value("${ai.usage.chat-messages-per-hour:120}") int chatMessagesPerHour,
                         @Value("${ai.usage.help-questions-per-hour:120}") int helpQuestionsPerHour) {
        this.counter = counter;
        this.jobsPerHour = jobsPerHour;
        this.chatMessagesPerHour = chatMessagesPerHour;
        this.helpQuestionsPerHour = helpQuestionsPerHour;
    }

    /** Question generation, analysis and document chat jobs. */
    public void checkJob(UUID user) { check("jobs", user, jobsPerHour); }

    public void checkChatMessage(UUID user) { check("chat", user, chatMessagesPerHour); }

    /** Kute system help. */
    public void checkHelpQuestion(UUID user) { check("help", user, helpQuestionsPerHour); }

    private void check(String feature, UUID user, int limit) {
        if (user == null || limit <= 0) return;
        long used;
        try {
            used = counter.increment("ai:usage:" + feature + ":" + user, WINDOW);
        } catch (RuntimeException ex) {
            // Redis is only a guard here: if it is down, keep the feature available and say so in the logs.
            log.warn("AI usage counter unavailable; feature={} errorType={}", feature, ex.getClass().getSimpleName());
            return;
        }
        if (used > limit) throw new UsageLimitExceededException("AI usage limit reached. Try again later");
    }
}
