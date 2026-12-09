package com.notificationservice.application.service;

import com.notificationservice.application.port.out.EmailDigestStore;
import com.notificationservice.application.port.out.EmailSender;
import com.notificationservice.application.port.out.UserContactResolver;
import com.notificationservice.domain.model.NotificationType;
import java.time.Clock;
import java.time.LocalDate;
import java.time.ZoneId;
import java.time.temporal.ChronoUnit;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

@Service
public class NotificationEmailDigest {
    private static final Logger log = LoggerFactory.getLogger(NotificationEmailDigest.class);
    private static final String SUBJECT = "[HAU EXAM] Tổng hợp thông báo";
    private static final Map<NotificationType, Category> CATEGORIES = Map.ofEntries(
            Map.entry(NotificationType.NEW_USER_REGISTERED, Category.ACCOUNTS),
            Map.entry(NotificationType.USER_ROLE_CHANGED, Category.ACCOUNTS),
            Map.entry(NotificationType.USER_FACULTY_CHANGED, Category.ACCOUNTS),
            Map.entry(NotificationType.USER_STATUS_CHANGED, Category.ACCOUNTS),
            Map.entry(NotificationType.QUESTION_ASSIGNMENT_CREATED, Category.ASSIGNMENTS),
            Map.entry(NotificationType.QUESTION_SUBMITTED, Category.REVIEWS),
            Map.entry(NotificationType.QUESTION_APPROVED, Category.REVIEWS),
            Map.entry(NotificationType.QUESTION_REJECTED, Category.REVIEWS),
            Map.entry(NotificationType.QUESTION_REVISION_REQUESTED, Category.REVIEWS),
            Map.entry(NotificationType.AI_GENERATION_COMPLETED, Category.AI),
            Map.entry(NotificationType.AI_GENERATION_FAILED, Category.AI),
            Map.entry(NotificationType.EXAM_GENERATED, Category.EXAMS),
            Map.entry(NotificationType.SYSTEM, Category.SYSTEM));

    private final EmailDigestStore store;
    private final UserContactResolver contacts;
    private final EmailSettingsService settings;
    private final EmailSender email;
    private final Clock clock;
    private final ZoneId zone;
    private final String notificationsUrl;
    private com.notificationservice.application.port.out.ChannelPreferenceStore channels;

    public NotificationEmailDigest(EmailDigestStore store, UserContactResolver contacts,
            EmailSettingsService settings, EmailSender email, Clock clock,
            @Value("${notification.digest-timezone}") String timezone,
            @Value("${notification.website-url}") String websiteUrl) {
        this.store = store;
        this.contacts = contacts;
        this.settings = settings;
        this.email = email;
        this.clock = clock;
        this.zone = ZoneId.of(timezone);
        this.notificationsUrl = websiteUrl.replaceAll("/+$", "") + "/notifications";
    }

    /** Users who switched email off get no digest. Optional so tests can build the digest without it. */
    @org.springframework.beans.factory.annotation.Autowired(required = false)
    void setChannelPreferences(com.notificationservice.application.port.out.ChannelPreferenceStore store) { this.channels = store; }

    @Scheduled(cron = "${notification.digest-cron}", zone = "${notification.digest-timezone}")
    public void sendDaily() {
        if (!settings.get().enabled()) return;

        var until = clock.instant().atZone(zone).truncatedTo(ChronoUnit.SECONDS);
        var date = until.toLocalDate();
        Map<UUID, EnumMap<Category, Long>> recipients = new HashMap<>();
        for (var unread : store.unreadCounts(until.minusDays(1).toInstant(), until.toInstant(), date, CATEGORIES.keySet())) {
            recipients.computeIfAbsent(unread.userId(), id -> new EnumMap<>(Category.class))
                    .merge(CATEGORIES.get(unread.type()), unread.count(), Long::sum);
        }
        recipients.forEach((user, counts) -> send(user, date, counts));
    }

    private void send(UUID user, LocalDate date, EnumMap<Category, Long> counts) {
        try {
            if (channels != null && !channels.get(user).email()) return;
            var contact = contacts.resolve(user);
            if (contact == null || contact.email() == null || contact.email().isBlank() || !store.claim(user, date)) return;

            long total = counts.values().stream().mapToLong(Long::longValue).sum();
            var body = new StringBuilder("Bạn có ").append(total)
                    .append(" thông báo chưa đọc trong ngày qua.\n\n");
            counts.forEach((category, count) -> body.append("• ").append(category.label)
                    .append(": ").append(count).append('\n'));
            body.append("\nXem chi tiết trên HAU EXAM:\n").append(notificationsUrl);
            email.send(contact.email(), SUBJECT, body.toString());
        } catch (RuntimeException exception) {
            // Keep the claim after an SMTP error: acceptance can be unknown after a connection drops.
            log.warn("Daily email digest failed; userId={} digestDate={} errorType={}",
                    user, date, exception.getClass().getSimpleName());
        }
    }

    private enum Category {
        ACCOUNTS("Tài khoản"), ASSIGNMENTS("Công việc được giao"), REVIEWS("Câu hỏi và kiểm duyệt"),
        AI("Kết quả tác vụ AI"), EXAMS("Đề thi"), SYSTEM("Thông báo hệ thống");

        private final String label;

        Category(String label) {
            this.label = label;
        }
    }
}
