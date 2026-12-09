package com.notificationservice.application;

import com.notificationservice.application.dto.IncomingEvent;
import com.notificationservice.application.port.out.*;
import com.notificationservice.application.service.EventNotificationService;
import com.notificationservice.domain.repository.*;
import org.junit.jupiter.api.Test;
import java.time.Clock;
import java.util.*;
import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.*;

class EventNotificationServiceTest {
    @Test void questionApprovalIsStoredOnceWithoutAnImmediateEmail() {
        var repository = mock(NotificationRepository.class); var tokens = mock(DeviceTokenRepository.class); var inbox = mock(ProcessedEventStore.class); var ws = mock(RealtimeNotifier.class); var push = mock(PushProvider.class); var mail = mock(EmailSender.class); var contacts = mock(UserContactResolver.class);
        when(repository.save(any())).thenAnswer(invocation -> invocation.getArgument(0)); when(tokens.findActiveByUser(any())).thenReturn(List.of());
        UUID author = UUID.randomUUID(), eventId = UUID.randomUUID();
        var service = new EventNotificationService(repository, tokens, inbox, ws, push, mail, Clock.systemUTC(), contacts);
        var payload = Map.<String,Object>of("authorUserId", author.toString(), "questionId", UUID.randomUUID().toString(), "reviewComment", "Đã đạt");
        assertThat(service.handle(new IncomingEvent(eventId, "QUESTION_APPROVED", UUID.randomUUID(), payload))).isTrue();
        when(inbox.exists(eventId)).thenReturn(true);
        assertThat(service.handle(new IncomingEvent(eventId, "QUESTION_APPROVED", UUID.randomUUID(), payload))).isFalse();
        verify(repository, times(1)).save(any());
        verify(ws, times(1)).send(any());
        verifyNoInteractions(mail, contacts);
    }

    @Test void otpUsesEmailOnlyAndDuplicateIsSkipped() {
        var repository = mock(NotificationRepository.class); var tokens = mock(DeviceTokenRepository.class); var inbox = mock(ProcessedEventStore.class); var ws = mock(RealtimeNotifier.class); var push = mock(PushProvider.class); var mail = mock(EmailSender.class); var contacts = mock(UserContactResolver.class);
        UUID id = UUID.randomUUID(); var service = new EventNotificationService(repository, tokens, inbox, ws, push, mail, Clock.systemUTC(), contacts);
        var event = new IncomingEvent(id, "PASSWORD_RESET_OTP_REQUESTED", UUID.randomUUID(), Map.of("email", "u@hau.edu.vn", "otp", "123456"));
        assertThat(service.handle(event)).isTrue(); verify(mail).send(eq("u@hau.edu.vn"), startsWith("[HAU EXAM]"), contains("123456")); verifyNoInteractions(repository, tokens, ws, push);
        when(inbox.exists(id)).thenReturn(true); assertThat(service.handle(event)).isFalse(); verify(mail, times(1)).send(any(), any(), any());
    }

    @Test void questionApprovalPersistsBeforeRealtime() {
        var repository = mock(NotificationRepository.class); var tokens = mock(DeviceTokenRepository.class); var inbox = mock(ProcessedEventStore.class); var ws = mock(RealtimeNotifier.class); var push = mock(PushProvider.class); var mail = mock(EmailSender.class); var contacts = mock(UserContactResolver.class);
        when(repository.save(any())).thenAnswer(invocation -> invocation.getArgument(0)); when(tokens.findActiveByUser(any())).thenReturn(List.of()); var order = inOrder(repository, ws);
        var service = new EventNotificationService(repository, tokens, inbox, ws, push, mail, Clock.systemUTC(), contacts);
        service.handle(new IncomingEvent(UUID.randomUUID(), "QUESTION_APPROVED", UUID.randomUUID(), Map.of("createdBy", UUID.randomUUID().toString())));
        order.verify(repository).save(any()); order.verify(ws).send(any()); verifyNoInteractions(mail, push);
    }

    @Test void mapsAiAndUserRecipientsUsingTheirOwnContracts() {
        var repository = mock(NotificationRepository.class); var tokens = mock(DeviceTokenRepository.class); var inbox = mock(ProcessedEventStore.class); var ws = mock(RealtimeNotifier.class); var push = mock(PushProvider.class); var mail = mock(EmailSender.class); var contacts = mock(UserContactResolver.class);
        when(repository.save(any())).thenAnswer(invocation -> invocation.getArgument(0)); when(tokens.findActiveByUser(any())).thenReturn(List.of());
        var service = new EventNotificationService(repository, tokens, inbox, ws, push, mail, Clock.systemUTC(), contacts);
        UUID aiUser = UUID.randomUUID(), applicant = UUID.randomUUID();
        service.handle(new IncomingEvent(UUID.randomUUID(), "AI_GENERATION_COMPLETED", UUID.randomUUID(), Map.of("requestedBy", aiUser.toString())));
        service.handle(new IncomingEvent(UUID.randomUUID(), "USER_APPROVED", UUID.randomUUID(), Map.of("recipientUserId", applicant.toString())));
        var saved = org.mockito.ArgumentCaptor.forClass(com.notificationservice.domain.model.Notification.class);
        verify(repository, times(2)).save(saved.capture());
        assertThat(saved.getAllValues()).extracting(com.notificationservice.domain.model.Notification::getUserId)
                .containsExactly(aiUser, applicant);
    }

    @Test void assignmentCreatedPersistsHumanReadableNotificationForAssignee() {
        var repository = mock(NotificationRepository.class); var tokens = mock(DeviceTokenRepository.class); var inbox = mock(ProcessedEventStore.class); var ws = mock(RealtimeNotifier.class); var push = mock(PushProvider.class); var mail = mock(EmailSender.class); var contacts = mock(UserContactResolver.class);
        when(repository.save(any())).thenAnswer(invocation -> invocation.getArgument(0)); when(tokens.findActiveByUser(any())).thenReturn(List.of());
        var service = new EventNotificationService(repository, tokens, inbox, ws, push, mail, Clock.systemUTC(), contacts);
        UUID recipient = UUID.randomUUID(), assignment = UUID.randomUUID();

        assertThat(service.handle(new IncomingEvent(UUID.randomUUID(), "QUESTION_ASSIGNMENT_CREATED", UUID.randomUUID(), Map.of(
                "recipientUserId", recipient.toString(), "assignmentId", assignment.toString(),
                "requiredQuestionCount", 10, "subjectName", "Trí tuệ nhân tạo")))).isTrue();

        var saved = org.mockito.ArgumentCaptor.forClass(com.notificationservice.domain.model.Notification.class);
        verify(repository).save(saved.capture());
        assertThat(saved.getValue().getUserId()).isEqualTo(recipient);
        assertThat(saved.getValue().getContent()).isEqualTo("Bạn được giao biên soạn 10 câu hỏi môn Trí tuệ nhân tạo.");
        assertThat(saved.getValue().getReferenceId()).isEqualTo(assignment.toString());
        verify(ws).send(saved.getValue());
    }
    @Test void assignmentTelegramShowsNameAndCodeSeparatelyWithDetails() {
        var repository = mock(NotificationRepository.class); var tokens = mock(DeviceTokenRepository.class); var inbox = mock(ProcessedEventStore.class); var ws = mock(RealtimeNotifier.class); var push = mock(PushProvider.class); var mail = mock(EmailSender.class); var contacts = mock(UserContactResolver.class);
        var telegram = mock(com.notificationservice.application.service.TelegramNotificationService.class);
        when(repository.save(any())).thenAnswer(invocation -> invocation.getArgument(0)); when(tokens.findActiveByUser(any())).thenReturn(List.of());
        UUID recipient = UUID.randomUUID(), admin = UUID.randomUUID();
        when(telegram.enabled(recipient)).thenReturn(true);
        when(telegram.preferences(recipient)).thenReturn(new com.notificationservice.application.service.TelegramNotificationService.PreferenceInput(true,true,true,false,true,true,true,true,true,true));
        when(contacts.resolve(admin)).thenReturn(new com.notificationservice.application.dto.UserContact(admin, "C130124", "Đinh Quốc Bảo", null, "CNTT", "SUBJECT_ADMIN", null));
        var service = new EventNotificationService(repository, tokens, inbox, ws, push, mail, Clock.systemUTC(), contacts, null, telegram);

        service.handle(new IncomingEvent(UUID.randomUUID(), "QUESTION_ASSIGNMENT_CREATED", UUID.randomUUID(), Map.of(
                "recipientUserId", recipient.toString(), "assignmentId", UUID.randomUUID().toString(), "assignedBy", admin.toString(),
                "requiredQuestionCount", 10, "requiredEasy", 4, "requiredMedium", 4, "requiredHard", 2,
                "subjectCode", "TTNT", "subjectName", "Trí tuệ nhân tạo", "deadline", "2026-12-20")));

        var text = org.mockito.ArgumentCaptor.forClass(String.class);
        verify(telegram).send(eq(recipient), text.capture());
        assertThat(text.getValue())
                .contains("Người giao: Đinh Quốc Bảo (C130124)")
                .doesNotContain("Đinh Quốc BảoC130124")
                .contains("Môn học: TTNT · Trí tuệ nhân tạo")
                .contains("Số câu: 10 (Dễ 4 · Trung bình 4 · Khó 2)")
                .contains("Hạn hoàn thành: 20/12/2026")
                .contains("https://exam.nova.io.vn/question-assignments");
    }

    @Test void telegramChannelSwitchedOffSendsNothingButKeepsTheInAppNotification() {
        var repository = mock(NotificationRepository.class); var tokens = mock(DeviceTokenRepository.class); var inbox = mock(ProcessedEventStore.class); var ws = mock(RealtimeNotifier.class); var push = mock(PushProvider.class); var mail = mock(EmailSender.class); var contacts = mock(UserContactResolver.class);
        var telegram = mock(com.notificationservice.application.service.TelegramNotificationService.class);
        var channels = mock(ChannelPreferenceStore.class);
        when(repository.save(any())).thenAnswer(invocation -> invocation.getArgument(0)); when(tokens.findActiveByUser(any())).thenReturn(List.of());
        UUID recipient = UUID.randomUUID();
        when(channels.get(recipient)).thenReturn(new com.notificationservice.application.dto.ChannelPreferences(true, false));
        var service = new EventNotificationService(repository, tokens, inbox, ws, push, mail, Clock.systemUTC(), contacts, null, telegram);
        service.setChannelPreferences(channels);

        service.handle(new IncomingEvent(UUID.randomUUID(), "QUESTION_ASSIGNMENT_CREATED", UUID.randomUUID(), Map.of(
                "recipientUserId", recipient.toString(), "assignmentId", UUID.randomUUID().toString(),
                "requiredQuestionCount", 5, "subjectName", "Mạng máy tính")));

        verify(repository).save(any());
        verify(telegram, never()).send(any(), any());
    }
}
