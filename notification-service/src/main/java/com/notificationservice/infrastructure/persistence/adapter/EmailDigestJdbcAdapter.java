package com.notificationservice.infrastructure.persistence.adapter;

import com.notificationservice.application.port.out.EmailDigestStore;
import com.notificationservice.domain.model.NotificationType;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

@Repository
public class EmailDigestJdbcAdapter implements EmailDigestStore {
    private final JdbcClient jdbc;

    public EmailDigestJdbcAdapter(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public List<UnreadCount> unreadCounts(Instant from, Instant until, LocalDate digestDate, Set<NotificationType> types) {
        return jdbc.sql("""
                SELECT n.user_id, n.type, COUNT(*) AS total
                FROM notifications n
                WHERE n.is_read = FALSE AND n.created_at >= :from AND n.created_at < :until
                  AND n.type IN (:types)
                  AND NOT EXISTS (
                    SELECT 1 FROM notification_email_digests d
                    WHERE d.user_id = n.user_id AND d.digest_date = :digestDate
                  )
                GROUP BY n.user_id, n.type
                """)
                .param("from", from.atOffset(ZoneOffset.UTC))
                .param("until", until.atOffset(ZoneOffset.UTC))
                .param("types", types.stream().map(Enum::name).toList())
                .param("digestDate", digestDate)
                .query((rs, row) -> new UnreadCount(rs.getObject("user_id", UUID.class),
                        NotificationType.valueOf(rs.getString("type")), rs.getLong("total")))
                .list();
    }

    @Override
    public boolean claim(UUID userId, LocalDate digestDate) {
        return jdbc.sql("""
                INSERT INTO notification_email_digests (user_id, digest_date)
                VALUES (:userId, :digestDate)
                ON CONFLICT DO NOTHING
                """)
                .param("userId", userId)
                .param("digestDate", digestDate)
                .update() == 1;
    }
}
