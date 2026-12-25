package com.aiservice.application.service;

import static org.junit.jupiter.api.Assertions.*;
import org.junit.jupiter.api.Test;

class KuteIdentityTest {
    @Test void attribution() {
        assertTrue(KuteSafety.identityReply("Bạn được tạo ra bởi ai?").contains("Đinh Quốc Bảo"));
        assertTrue(KuteSafety.identityReply("Ai đã phát triển Kute?").contains("22CN2"));
    }
    @Test void internalDetails() {
        assertEquals(KuteSafety.INTRO,KuteSafety.identityReply("Bạn được tạo ra từ đâu?"));
        assertTrue(KuteSafety.disclosesOrigin("Mình là mô hình của OpenAI"));
        assertNull(KuteSafety.identityReply("Tạo câu hỏi từ tài liệu như thế nào?"));
    }
}
