package com.notificationservice;

import static org.assertj.core.api.Assertions.assertThat;

import com.notificationservice.application.port.out.EmailDigestStore;
import com.notificationservice.application.port.out.EmailDigestStore.UnreadCount;
import com.notificationservice.domain.model.Notification;
import com.notificationservice.domain.model.NotificationType;
import com.notificationservice.domain.repository.NotificationRepository;
import java.time.Instant;
import java.time.LocalDate;
import java.util.Set;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest
@ActiveProfiles("test")
class NotificationServiceApplicationTests {
    @Autowired
    private NotificationRepository notifications;

    @Autowired
    private EmailDigestStore digests;

    @Autowired
    private jakarta.persistence.EntityManager entityManager;

    @Test
    @Transactional
    void digestCountsOnlyEligibleUnreadEventsAndClaimsEachDayOnce() {
        UUID user = UUID.randomUUID();
        var end = Instant.parse("2026-12-01T10:00:00Z");
        var start = end.minusSeconds(86400);
        var today = LocalDate.parse("2026-12-01");
        var types = Set.of(NotificationType.QUESTION_APPROVED, NotificationType.SYSTEM);
        save(user, NotificationType.QUESTION_APPROVED, start);
        save(user, NotificationType.QUESTION_APPROVED, end.minusSeconds(2));
        save(user, NotificationType.QUESTION_APPROVED, start.minusSeconds(1));
        save(user, NotificationType.SYSTEM, end);
        save(user, NotificationType.AI_JOB_PROCESSING, end.minusSeconds(2));
        notifications.save(Notification.unread(user, NotificationType.SYSTEM, "Title", "Details", null, null,
                end.minusSeconds(2)).markRead(end.minusSeconds(1)));
        entityManager.flush();

        assertThat(digests.unreadCounts(start, end, today, types))
                .containsExactly(new UnreadCount(user, NotificationType.QUESTION_APPROVED, 2));
        assertThat(digests.claim(user, today)).isTrue();
        assertThat(digests.claim(user, today)).isFalse();
        assertThat(digests.unreadCounts(start, end, today, types)).isEmpty();
        assertThat(digests.claim(user, today.plusDays(1))).isTrue();
    }

    private void save(UUID user, NotificationType type, Instant at) {
        notifications.save(Notification.unread(user, type, "Title", "Details", null, null, at));
    }
}
