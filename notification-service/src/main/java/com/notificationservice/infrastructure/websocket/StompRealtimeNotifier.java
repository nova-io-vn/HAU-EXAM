package com.notificationservice.infrastructure.websocket;import com.notificationservice.application.port.out.RealtimeNotifier;import com.notificationservice.domain.model.Notification;import com.notificationservice.presentation.response.NotificationResponse;import org.springframework.messaging.simp.SimpMessagingTemplate;import org.springframework.stereotype.Component;
@Component public class StompRealtimeNotifier implements RealtimeNotifier{private final SimpMessagingTemplate template;public StompRealtimeNotifier(SimpMessagingTemplate t){template=t;}public void send(Notification n){template.convertAndSendToUser(n.getUserId().toString(),"/queue/notifications",NotificationResponse.from(n));}public void aiJob(java.util.UUID userId, String type, String jobId) {
 template.convertAndSendToUser(userId.toString(), "/queue/ai-jobs", java.util.Map.of(
     "type", type, "referenceType", "AI_JOB", "referenceId", jobId));
}}
