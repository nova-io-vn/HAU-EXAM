package com.notificationservice.application.port.out;

import com.notificationservice.domain.model.NotificationType;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.Set;
import java.util.UUID;

public interface EmailDigestStore {
    List<UnreadCount> unreadCounts(Instant from, Instant until, LocalDate digestDate, Set<NotificationType> types);

    boolean claim(UUID userId, LocalDate digestDate);

    record UnreadCount(UUID userId, NotificationType type, long count) {}
}
