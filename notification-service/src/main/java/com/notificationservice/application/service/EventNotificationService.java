package com.notificationservice.application.service;

import com.notificationservice.application.dto.IncomingEvent;
import com.notificationservice.application.dto.Recipient;
import com.notificationservice.application.dto.UserContact;
import com.notificationservice.application.port.in.EventNotificationUseCase;
import com.notificationservice.application.port.out.*;
import com.notificationservice.domain.model.*;
import com.notificationservice.domain.repository.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.time.Clock;
import java.time.Instant;
import java.util.*;

@Service
public class EventNotificationService implements EventNotificationUseCase {
    private final NotificationRepository notifications;
    private final DeviceTokenRepository deviceTokens;
    private final ProcessedEventStore inbox;
    private final RealtimeNotifier realtime;
    private final PushProvider push;
    private final EmailSender email;
    private final Clock clock;
    private final UserContactResolver contacts;
    private final AudienceResolver audience;
    private final TelegramNotificationService telegram;
    private final EmailTemplateRenderer renderer;
    private ChannelPreferenceStore channels;
    private static final java.time.ZoneId VIETNAM = java.time.ZoneId.of("Asia/Ho_Chi_Minh");
    private static final java.time.format.DateTimeFormatter DEADLINE = java.time.format.DateTimeFormatter.ofPattern("HH:mm 'ngày' dd/MM/yyyy");

    public EventNotificationService(NotificationRepository n, DeviceTokenRepository d, ProcessedEventStore i,
                                    RealtimeNotifier r, PushProvider p, EmailSender e, Clock c, UserContactResolver u) {
        this(n, d, i, r, p, e, c, u, null, null, new EmailTemplateRenderer());
    }
    public EventNotificationService(NotificationRepository n, DeviceTokenRepository d, ProcessedEventStore i,
                                    RealtimeNotifier r, PushProvider p, EmailSender e, Clock c, UserContactResolver u,
                                    AudienceResolver a, TelegramNotificationService t) {
        this(n, d, i, r, p, e, c, u, a, t, new EmailTemplateRenderer());
    }
    @Autowired
    public EventNotificationService(NotificationRepository n, DeviceTokenRepository d, ProcessedEventStore i,
                                    RealtimeNotifier r, PushProvider p, EmailSender e, Clock c, UserContactResolver u,
                                    AudienceResolver a, TelegramNotificationService t, EmailTemplateRenderer x) {
        notifications=n; deviceTokens=d; inbox=i; realtime=r; push=p; email=e; clock=c; contacts=u; audience=a; telegram=t; renderer=x;
    }

    /** Optional so the narrower constructors used by tests keep working; absent means every channel is on. */
    @Autowired(required = false)
    public void setChannelPreferences(ChannelPreferenceStore store) { this.channels = store; }

    @Transactional
    public boolean handle(IncomingEvent event) {
        if (inbox.exists(event.eventId())) return false;
        NotificationType type = type(event.eventType());
        Map<String,Object> payload = event.payload() == null ? Map.of() : event.payload();

        if (event.eventType().startsWith("QUESTIONS_BULK_")) {
            fanoutBulkReview(type, payload);
            inbox.record(event.eventId(), event.eventType(), Instant.now(clock));
            return true;
        }

        if (type == NotificationType.USER_LOGIN_SUCCESS) {
            // Successful logins remain an audit/security event; they are never fanout notifications by default.
            inbox.record(event.eventId(), event.eventType(), Instant.now(clock));
            return true;
        }
        if (type == NotificationType.PASSWORD_RESET_OTP) {
            email.send(required(payload,"email"), "[HAU EXAM] Mã xác thực đặt lại mật khẩu",
                    renderer.render(string(payload,"fullName"), "Đặt lại mật khẩu", otpBody(payload), "Mở HAU EXAM", website()));
            inbox.record(event.eventId(), event.eventType(), Instant.now(clock));
            return true;
        }
        if (type == NotificationType.AI_JOB_CREATED || type == NotificationType.AI_JOB_PROCESSING
                || type == NotificationType.AI_GENERATION_COMPLETED || type == NotificationType.AI_GENERATION_FAILED) {
            publishAiProgress(type, payload);
            if (type == NotificationType.AI_JOB_CREATED || type == NotificationType.AI_JOB_PROCESSING) {
                inbox.record(event.eventId(), event.eventType(), Instant.now(clock));
                return true;
            }
        }
        if (type == NotificationType.NEW_USER_REGISTERED || type == NotificationType.QUESTION_SUBMITTED || type == NotificationType.AI_GENERATION_COMPLETED || type == NotificationType.AI_GENERATION_FAILED) {
            fanout(type, payload);
            inbox.record(event.eventId(), event.eventType(), Instant.now(clock));
            return true;
        }
        UUID recipient = recipient(type, payload);
        deliver(recipient, type, payload);
        if ((type == NotificationType.USER_APPROVED || type == NotificationType.USER_REJECTED) && payload.get("email") != null) {
            email.send(string(payload,"email"), title(type), renderer.render(string(payload,"fullName"), title(type), content(type,payload), "Đăng nhập HAU EXAM", website()+"/login"));
        }
        inbox.record(event.eventId(), event.eventType(), Instant.now(clock));
        return true;
    }

    private void publishAiProgress(NotificationType type, Map<String,Object> payload) {
        String jobId = string(payload, "jobId");
        if (jobId == null) return;
        Set<UUID> recipients = new LinkedHashSet<>();
        String owner = string(payload, "requestedBy");
        if (owner != null) recipients.add(UUID.fromString(owner));
        if (audience != null) {
            audience.resolve("SYSTEM_ADMIN", null).forEach(person -> recipients.add(person.userId()));
            String faculty = string(payload, "facultyId");
            if (faculty != null) {
                audience.resolve("SUBJECT_ADMIN", faculty).forEach(person -> recipients.add(person.userId()));
            }
        }
        recipients.forEach(user -> realtime.aiJob(user, type.name(), jobId));
    }

    private void fanout(NotificationType type, Map<String,Object> p) {
        String role = type == NotificationType.QUESTION_SUBMITTED || type == NotificationType.AI_JOB_CREATED || type == NotificationType.AI_JOB_PROCESSING || type == NotificationType.AI_GENERATION_COMPLETED || type == NotificationType.AI_GENERATION_FAILED ? "SUBJECT_ADMIN" : "SYSTEM_ADMIN";
        String faculty = role.equals("SUBJECT_ADMIN") ? string(p,"facultyId") : null;
        if (audience != null) {
            for (Recipient r : audience.resolve(role, faculty)) {
                deliver(r.userId(), type, p);
            }
        }
        if (type == NotificationType.AI_JOB_CREATED || type == NotificationType.AI_JOB_PROCESSING || type == NotificationType.AI_GENERATION_COMPLETED || type == NotificationType.AI_GENERATION_FAILED) {
            String owner = string(p, "requestedBy"); if (owner != null) deliver(UUID.fromString(owner), type, p);
        }
    }

    private void fanoutBulkReview(NotificationType type, Map<String,Object> p) {
        Object raw = p.get("authorUserIds");
        if (!(raw instanceof Collection<?> authors)) return;
        Set<String> unique = new LinkedHashSet<>();
        authors.forEach(author -> { if (author != null) unique.add(String.valueOf(author)); });
        for (String author : unique) deliver(UUID.fromString(author), type, p);
    }

    private void deliver(UUID user, NotificationType type, Map<String,Object> p) {
        Notification n = notifications.save(Notification.unread(user, type, title(type), content(type,p), referenceId(type,p), referenceType(type,p), Instant.now(clock)));
        realtime.send(n);
        deviceTokens.findActiveByUser(user).forEach(t -> { if (push.send(t,n) == PushProvider.PushResult.INVALID_TOKEN) deviceTokens.save(t.deactivate(Instant.now(clock))); });
        if (telegram != null && telegramChannelOn(user) && telegram.enabled(user) && telegramAllowed(user,type)) try { telegram.send(user, telegramBody(type,p)); } catch (Exception ignored) { }
    }
    private boolean telegramChannelOn(UUID user) {
        if (channels == null) return true;
        try { return channels.get(user).telegram(); } catch (RuntimeException ex) { return true; }
    }
    private boolean telegramAllowed(UUID u, NotificationType t) {
        var p = telegram.preferences(u);
        return switch (t) {
            case NEW_USER_REGISTERED -> p.newUsers();
            case QUESTION_SUBMITTED -> p.questionPending();
            case USER_APPROVED, USER_REJECTED, USER_ROLE_CHANGED, USER_FACULTY_CHANGED, USER_STATUS_CHANGED -> p.actionable();
            case QUESTION_ASSIGNMENT_CREATED -> p.assignments() == null || p.assignments();
            case QUESTION_APPROVED, QUESTION_REJECTED, QUESTION_REVISION_REQUESTED -> p.reviewResults() == null || p.reviewResults();
            case AI_GENERATION_COMPLETED, AI_GENERATION_FAILED -> p.aiResults() == null || p.aiResults();
            default -> p.systemEvents();
        };
    }
    private UUID recipient(NotificationType t, Map<String,Object> p) {
        String field = switch (t) {
            case USER_APPROVED, USER_REJECTED, USER_ROLE_CHANGED, USER_FACULTY_CHANGED, USER_STATUS_CHANGED -> "recipientUserId";
            case QUESTION_APPROVED, QUESTION_REJECTED, QUESTION_REVISION_REQUESTED -> p.containsKey("authorUserId") ? "authorUserId" : "createdBy";
            case QUESTION_ASSIGNMENT_CREATED -> "recipientUserId";
            case AI_GENERATION_COMPLETED, AI_GENERATION_FAILED -> "requestedBy";
            case EXAM_GENERATED -> p.containsKey("requestedBy") ? "requestedBy" : "createdBy";
            default -> throw new IllegalArgumentException("No recipient contract");
        };
        return UUID.fromString(required(p, field));
    }
    private NotificationType type(String x) { return switch (x) {
        case "PASSWORD_RESET_OTP_REQUESTED" -> NotificationType.PASSWORD_RESET_OTP;
        case "USER_REGISTRATION_REQUESTED", "ACCOUNT_REGISTERED", "ACCOUNT_PENDING_APPROVAL" -> NotificationType.NEW_USER_REGISTERED;
        case "USER_LOGIN_SUCCESS" -> NotificationType.USER_LOGIN_SUCCESS;
        case "USER_APPROVED", "ACCOUNT_APPROVED" -> NotificationType.USER_APPROVED;
        case "USER_REJECTED", "ACCOUNT_REJECTED" -> NotificationType.USER_REJECTED;
        case "USER_ROLE_CHANGED" -> NotificationType.USER_ROLE_CHANGED;
        case "USER_FACULTY_CHANGED" -> NotificationType.USER_FACULTY_CHANGED;
        case "USER_STATUS_CHANGED" -> NotificationType.USER_STATUS_CHANGED;
        case "QUESTION_SUBMITTED", "QUESTION_SUBMITTED_FOR_REVIEW", "QUESTIONS_SUBMITTED_FOR_REVIEW", "QUESTIONS_BULK_SUBMITTED" -> NotificationType.QUESTION_SUBMITTED;
        case "QUESTION_APPROVED", "QUESTIONS_BULK_APPROVED" -> NotificationType.QUESTION_APPROVED;
        case "QUESTION_REJECTED", "QUESTIONS_BULK_REJECTED" -> NotificationType.QUESTION_REJECTED;
        case "QUESTION_REVISION_REQUESTED", "QUESTIONS_BULK_NEED_REVISION" -> NotificationType.QUESTION_REVISION_REQUESTED;
        case "QUESTION_ASSIGNMENT_CREATED" -> NotificationType.QUESTION_ASSIGNMENT_CREATED;
        case "AI_GENERATION_COMPLETED" -> NotificationType.AI_GENERATION_COMPLETED;
        case "AI_GENERATION_FAILED" -> NotificationType.AI_GENERATION_FAILED;
        case "AI_JOB_CREATED" -> NotificationType.AI_JOB_CREATED;
        case "AI_JOB_PROCESSING" -> NotificationType.AI_JOB_PROCESSING;
        case "AI_JOB_FAILED" -> NotificationType.AI_GENERATION_FAILED;
        case "EXAM_GENERATED" -> NotificationType.EXAM_GENERATED;
        default -> throw new IllegalArgumentException("Unsupported event type");
    };}
    private String title(NotificationType t) { return switch (t) {
        case NEW_USER_REGISTERED -> "Người dùng mới đăng ký";
        case USER_LOGIN_SUCCESS -> "Đăng nhập mới";
        case USER_APPROVED -> "[HAU EXAM] Tài khoản của bạn đã được phê duyệt";
        case USER_REJECTED -> "[HAU EXAM] Thông báo đăng ký tài khoản";
        case USER_ROLE_CHANGED -> "Vai trò tài khoản đã được cập nhật";
        case USER_FACULTY_CHANGED -> "Khoa của tài khoản đã được cập nhật";
        case USER_STATUS_CHANGED -> "Trạng thái tài khoản đã được cập nhật";
        case QUESTION_SUBMITTED -> "Câu hỏi mới đang chờ phê duyệt";
        case QUESTION_APPROVED -> "[HAU EXAM] Câu hỏi của bạn đã được phê duyệt";
        case QUESTION_REJECTED -> "[HAU EXAM] Câu hỏi của bạn đã bị từ chối";
        case QUESTION_REVISION_REQUESTED -> "[HAU EXAM] Câu hỏi cần chỉnh sửa";
        case QUESTION_ASSIGNMENT_CREATED -> "Công việc biên soạn mới";
        case AI_JOB_CREATED -> "Tiến trình AI mới";
        case AI_JOB_PROCESSING -> "Tiến trình AI đang xử lý";
        case AI_GENERATION_COMPLETED -> "Tiến trình AI đã hoàn tất";
        case AI_GENERATION_FAILED -> "Tiến trình AI thất bại";
        case PASSWORD_RESET_OTP -> "[HAU EXAM] Mã xác thực đặt lại mật khẩu";
        default -> "HAU EXAM - Thông báo hệ thống";
    };}
    private String content(NotificationType t, Map<String,Object> p) { String person=person(displayName(p), string(p,"lecturerCode")); return switch(t) {
        case NEW_USER_REGISTERED -> person+" đã đăng ký tài khoản và đang chờ phê duyệt.";
        case QUESTION_SUBMITTED -> person+" vừa gửi "+(p.get("questionCount") == null ? "một câu hỏi" : string(p,"questionCount")+" câu hỏi")+" chờ phê duyệt.";
        case QUESTION_ASSIGNMENT_CREATED -> "Bạn được giao biên soạn "+string(p,"requiredQuestionCount")+" câu hỏi môn "+subject(p)+deadlineSuffix(p)+".";
        case QUESTION_APPROVED -> "Câu hỏi “"+safePreview(p)+"” đã được phê duyệt.";
        case QUESTION_REJECTED -> "Câu hỏi “"+safePreview(p)+"” đã bị từ chối."+reviewReason(p);
        case QUESTION_REVISION_REQUESTED -> "Câu hỏi “"+safePreview(p)+"” cần chỉnh sửa."+reviewReason(p);
        case AI_JOB_CREATED -> "Một tiến trình AI mới đã được tạo.";
        case AI_JOB_PROCESSING -> "Tiến trình AI đang được xử lý.";
        case AI_GENERATION_COMPLETED -> "Tiến trình AI đã hoàn tất.";
        case AI_GENERATION_FAILED -> "Tiến trình AI thất bại. Vui lòng mở chi tiết để xem lý do an toàn.";
        case USER_APPROVED -> "Xin chào "+greeting(p)+", tài khoản HAU EXAM của bạn đã được quản trị viên phê duyệt.";
        case USER_REJECTED -> "Xin chào "+greeting(p)+", yêu cầu đăng ký tài khoản HAU EXAM chưa được chấp thuận.";
        default -> string(p,"message") == null ? title(t) : string(p,"message");
    };}
    /** Plain text (no parse mode), so names and question text need no escaping. */
    String telegramBody(NotificationType t, Map<String,Object> p) {
        StringBuilder b = new StringBuilder("🔔 HAU EXAM · ").append(title(t).replace("[HAU EXAM] ", "")).append("\n━━━━━━━━━━━━\n\n").append(content(t,p));
        List<String> details = telegramDetails(t, p);
        if (!details.isEmpty()) { b.append("\n"); details.forEach(line -> b.append("\n").append(line)); }
        return b.append("\n\n👉 Xem chi tiết: ").append(website()).append(link(t,p)).toString();
    }
    private List<String> telegramDetails(NotificationType t, Map<String,Object> p) {
        List<String> lines = new ArrayList<>();
        switch (t) {
            case QUESTION_ASSIGNMENT_CREATED -> {
                lines.add("📘 Môn học: "+subject(p));
                String split = difficultySplit(p);
                lines.add("📝 Số câu: "+string(p,"requiredQuestionCount")+(split.isEmpty() ? "" : " ("+split+")"));
                String due = deadline(p); if (due != null) lines.add("⏰ Hạn hoàn thành: "+due);
                String by = assigner(p); if (by != null) lines.add("👤 Người giao: "+by);
            }
            case QUESTION_SUBMITTED, NEW_USER_REGISTERED -> lines.add("👤 Giảng viên: "+person(displayName(p), string(p,"lecturerCode")));
            default -> { }
        }
        return lines;
    }
    /** Path on the website that opens the related screen. */
    private String link(NotificationType t, Map<String,Object> p) {
        String id = referenceId(t,p);
        return switch (t) {
            case QUESTION_ASSIGNMENT_CREATED -> "/question-assignments";
            case NEW_USER_REGISTERED -> "/admin/users";
            case QUESTION_SUBMITTED -> "/review";
            case QUESTION_APPROVED, QUESTION_REJECTED, QUESTION_REVISION_REQUESTED -> id == null ? "/questions/mine" : "/questions/"+id;
            case AI_JOB_CREATED, AI_JOB_PROCESSING, AI_GENERATION_COMPLETED, AI_GENERATION_FAILED -> id == null ? "/ai/jobs" : "/ai/jobs/"+id;
            case EXAM_GENERATED -> "/exams";
            default -> "/notifications";
        };
    }
    /** "Đinh Quốc Bảo (C130124)": the name and the lecturer code never run together. */
    static String person(String name, String code) {
        boolean hasName = name != null && !name.isBlank(), hasCode = code != null && !code.isBlank();
        if (hasName && hasCode) return name.trim()+" ("+code.trim()+")";
        if (hasName) return name.trim();
        return hasCode ? "Giảng viên "+code.trim() : "Một giảng viên";
    }
    private String greeting(Map<String,Object> p) { String name = displayName(p); return name == null || name.isBlank() ? "bạn" : name; }
    private String subject(Map<String,Object> p) {
        String code = string(p,"subjectCode"), name = string(p,"subjectName");
        if (code != null && !code.isBlank() && name != null && !name.isBlank()) return code+" · "+name;
        return name != null && !name.isBlank() ? name : (code == null ? "được phân công" : code);
    }
    private String difficultySplit(Map<String,Object> p) {
        List<String> parts = new ArrayList<>();
        addCount(parts, "Dễ", string(p,"requiredEasy")); addCount(parts, "Trung bình", string(p,"requiredMedium")); addCount(parts, "Khó", string(p,"requiredHard"));
        return String.join(" · ", parts);
    }
    private static void addCount(List<String> parts, String label, String value) { if (value != null && !"0".equals(value) && !"null".equals(value)) parts.add(label+" "+value); }
    private String deadline(Map<String,Object> p) {
        String raw = string(p,"deadline");
        if (raw == null || raw.isBlank()) return null;
        // Assignments carry a date only (2026-12-20); other events may carry an instant.
        try { return java.time.LocalDate.parse(raw).format(java.time.format.DateTimeFormatter.ofPattern("dd/MM/yyyy")); }
        catch (java.time.format.DateTimeParseException notADate) { }
        try { return DEADLINE.format(Instant.parse(raw).atZone(VIETNAM)); }
        catch (java.time.format.DateTimeParseException ex) {
            try { return DEADLINE.format(java.time.OffsetDateTime.parse(raw).atZoneSameInstant(VIETNAM)); }
            catch (java.time.format.DateTimeParseException ignored) { return raw; }
        }
    }
    private String deadlineSuffix(Map<String,Object> p) { String due = deadline(p); return due == null ? "" : ", hạn "+due; }
    private String assigner(Map<String,Object> p) {
        String id = string(p,"assignedBy");
        if (id == null || contacts == null) return null;
        try { UserContact c = contacts.resolve(UUID.fromString(id)); return c == null ? null : person(c.fullName(), c.lecturerCode()); }
        catch (RuntimeException ex) { return null; }
    }
    private String otpBody(Map<String,Object> p) { return "Chúng tôi nhận được yêu cầu đặt lại mật khẩu cho tài khoản HAU EXAM của bạn.\n\nMã xác thực:  "+required(p,"otp")+"\n\nMã có hiệu lực trong 5 phút. Nếu bạn không thực hiện yêu cầu này, hãy bỏ qua email."; }
    private String safePreview(Map<String,Object> p) { String value=string(p,"questionPreview"); return value==null||value.isBlank()?"Nội dung câu hỏi":value; }
    private String reviewReason(Map<String,Object> p) { String reason=string(p,"reviewComment"); return reason==null||reason.isBlank()?"":" Lý do: "+reason; }
    private boolean isQuestionReview(NotificationType t) { return t==NotificationType.QUESTION_APPROVED || t==NotificationType.QUESTION_REJECTED || t==NotificationType.QUESTION_REVISION_REQUESTED; }
    private String referenceId(NotificationType t, Map<String,Object> p) { if (t==NotificationType.NEW_USER_REGISTERED) return null; if (t==NotificationType.QUESTION_ASSIGNMENT_CREATED) return string(p,"assignmentId"); if (t==NotificationType.AI_JOB_CREATED || t==NotificationType.AI_JOB_PROCESSING || t==NotificationType.AI_GENERATION_COMPLETED || t==NotificationType.AI_GENERATION_FAILED) return string(p,"jobId"); return string(p,"questionId"); }
    private String referenceType(NotificationType t, Map<String,Object> p) { if (t==NotificationType.NEW_USER_REGISTERED) return "PENDING_USERS"; if (t==NotificationType.QUESTION_ASSIGNMENT_CREATED) return "QUESTION_ASSIGNMENT"; if (t==NotificationType.AI_JOB_CREATED || t==NotificationType.AI_JOB_PROCESSING || t==NotificationType.AI_GENERATION_COMPLETED || t==NotificationType.AI_GENERATION_FAILED) return "AI_JOB"; return t==NotificationType.QUESTION_SUBMITTED || isQuestionReview(t) ? "QUESTION" : null; }
    private String website() { return "https://exam.nova.io.vn"; }
    private String displayName(Map<String,Object> p) {
        String name = string(p, "fullName");
        if (name != null && !name.isBlank()) return name;
        String actor = string(p, "actorUserId");
        if (actor != null && contacts != null) {
            try { UserContact contact = contacts.resolve(UUID.fromString(actor)); if (contact != null) return contact.fullName(); }
            catch (IllegalArgumentException ignored) { }
        }
        return null;
    }
    private String required(Map<String,Object> p,String k){String v=string(p,k);if(v==null||v.isBlank())throw new IllegalArgumentException("Missing event field: "+k);return v;}
    private String string(Map<String,Object> p,String k){Object v=p.get(k);return v==null?null:String.valueOf(v);}
}
