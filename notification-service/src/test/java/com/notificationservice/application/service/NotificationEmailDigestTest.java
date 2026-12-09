package com.notificationservice.application.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

import com.notificationservice.application.dto.UserContact;
import com.notificationservice.application.port.out.EmailDigestStore;
import com.notificationservice.application.port.out.EmailDigestStore.UnreadCount;
import com.notificationservice.application.port.out.EmailSender;
import com.notificationservice.application.port.out.UserContactResolver;
import com.notificationservice.domain.model.EmailSecurity;
import com.notificationservice.domain.model.NotificationType;
import com.notificationservice.presentation.response.EmailSettingsResponse;
import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;

class NotificationEmailDigestTest {
    private static final Instant NOW = Instant.parse("2026-12-01T10:00:00Z");
    private final EmailDigestStore store = mock(EmailDigestStore.class);
    private final UserContactResolver contacts = mock(UserContactResolver.class);
    private final EmailSettingsService settings = mock(EmailSettingsService.class);
    private final EmailSender email = mock(EmailSender.class);
    private final NotificationEmailDigest digest = new NotificationEmailDigest(store, contacts, settings, email,
            Clock.fixed(NOW, ZoneOffset.UTC), "Asia/Ho_Chi_Minh", "https://example.test/");

    @Test
    void combinesUnreadNotificationsAndDoesNotSendTwiceForTheSameDay() {
        UUID user = UUID.randomUUID();
        LocalDate date = LocalDate.parse("2026-12-01");
        when(settings.get()).thenReturn(settings(true));
        when(contacts.resolve(user)).thenReturn(new UserContact(user, null, null, "user@example.test", null, null, null));
        when(store.unreadCounts(eq(NOW.minusSeconds(86400)), eq(NOW), eq(date),
                argThat(types -> !types.contains(NotificationType.AI_JOB_PROCESSING)
                        && !types.contains(NotificationType.PASSWORD_RESET_OTP))))
                .thenReturn(List.of(new UnreadCount(user, NotificationType.QUESTION_APPROVED, 2),
                        new UnreadCount(user, NotificationType.QUESTION_SUBMITTED, 1),
                        new UnreadCount(user, NotificationType.AI_GENERATION_COMPLETED, 4)));
        when(store.claim(user, date)).thenReturn(true, false);

        digest.sendDaily();
        digest.sendDaily();

        var content = ArgumentCaptor.forClass(String.class);
        verify(email).send(eq("user@example.test"), eq("[HAU EXAM] Tổng hợp thông báo"), content.capture());
        assertThat(content.getValue()).contains("7 thông báo chưa đọc", "Câu hỏi và kiểm duyệt: 3",
                "Kết quả tác vụ AI: 4", "https://example.test/notifications");
    }

    @Test
    void disabledEmailSkipsDigest() {
        when(settings.get()).thenReturn(settings(false));
        digest.sendDaily();
        verifyNoInteractions(store, contacts, email);
    }

    @Test
    void skipsUsersWhoSwitchedEmailOff() {
        UUID user = UUID.randomUUID();
        when(settings.get()).thenReturn(settings(true));
        when(store.unreadCounts(any(), any(), any(), any()))
                .thenReturn(List.of(new UnreadCount(user, NotificationType.QUESTION_APPROVED, 3)));
        var channels = mock(com.notificationservice.application.port.out.ChannelPreferenceStore.class);
        when(channels.get(user)).thenReturn(new com.notificationservice.application.dto.ChannelPreferences(false, true));
        digest.setChannelPreferences(channels);

        digest.sendDaily();

        verifyNoInteractions(email);
        verify(store, never()).claim(any(), any());
    }

    private static EmailSettingsResponse settings(boolean enabled) {
        return new EmailSettingsResponse("", 587, "", false, "", "", EmailSecurity.STARTTLS, enabled);
    }
}
