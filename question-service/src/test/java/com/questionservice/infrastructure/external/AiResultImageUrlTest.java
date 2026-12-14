package com.questionservice.infrastructure.external;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;
import tools.jackson.databind.ObjectMapper;

class AiResultImageUrlTest {
    private final ObjectMapper mapper = new ObjectMapper();

    private String url(String json) {
        return AiResultRestClient.optionalImageUrl(mapper.readTree(json));
    }

    @Test
    void acceptsStoredImageWithStorageKey() {
        assertEquals("https://res.cloudinary.com/demo/image/upload/a.jpg",
                url("{\"imageUrl\":\"https://res.cloudinary.com/demo/image/upload/a.jpg\",\"storageKey\":\"hau-exam/ai-questions/a\"}"));
    }

    @Test
    void rejectsUrlsWithoutStorageKeyOrWebScheme() {
        assertNull(url("{\"imageUrl\":\"https://res.cloudinary.com/demo/a.jpg\"}"));
        assertNull(url("{\"imageUrl\":\"javascript:alert(1)\",\"storageKey\":\"k\"}"));
        assertNull(url("{\"imageUrl\":\"data:image/png;base64,AAAA\",\"storageKey\":\"k\"}"));
        assertNull(url("{\"imageUrl\":\"not a url\",\"storageKey\":\"k\"}"));
        assertNull(url("{}"));
    }
}
