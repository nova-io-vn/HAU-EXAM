package com.aiservice.application;

import static org.junit.jupiter.api.Assertions.*;

import com.aiservice.application.port.out.*;
import com.aiservice.application.service.QuestionImageService;
import com.aiservice.domain.model.*;
import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.util.*;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

class QuestionImageServiceTest {
    private final ObjectMapper mapper = new ObjectMapper();
    private final List<String> uploads = new ArrayList<>();
    private final List<String> prompts = new ArrayList<>();
    private Optional<ImageGenerationPort.GeneratedImage> drawn = Optional.of(new ImageGenerationPort.GeneratedImage(new byte[]{1, 2, 3}, "image/png"));

    private final QuestionImageStoragePort store = (bytes, mime, name) -> {
        uploads.add(name);
        return new QuestionImageStoragePort.StoredQuestionImage("https://res.cloudinary.com/demo/" + name, "hau-exam/ai-questions/" + name);
    };
    private final ImageGenerationPort generator = prompt -> {
        prompts.add(prompt);
        return drawn;
    };
    private final StoragePort storage = new StoragePort() {
            public void deleteAfterCommit(String key) { throw new UnsupportedOperationException(); }
        public StoredFile store(String name, InputStream data) { throw new UnsupportedOperationException(); }
        public InputStream read(String key) { return new ByteArrayInputStream(new byte[]{9}); }
    };
    private final SourceImage img1 = new SourceImage("IMG1", new byte[]{7, 7}, "image/jpeg", 4, 800, 600);

    private QuestionImageService service(int maxGenerated) {
        DocumentImageExtractor extractor = (name, type, data, max) -> List.of(img1);
        return new QuestionImageService(extractor, storage, generator, store, mapper, 8, maxGenerated);
    }

    private static String question(String extra) {
        return "{\"question\":\"Q\",\"options\":[{\"label\":\"A\",\"content\":\"a\"},{\"label\":\"B\",\"content\":\"b\"}],"
                + "\"correctAnswer\":\"A\",\"difficulty\":\"EASY\",\"explanation\":\"e\"" + extra + "}";
    }

    @Test
    void modeFallsBackToIncludeImagesFlag() {
        assertEquals(ImageMode.DOCUMENT, QuestionImageService.mode("{\"imageMode\":\"DOCUMENT\"}"));
        assertEquals(ImageMode.AUTO, QuestionImageService.mode("{\"includeImages\":true}"));
        assertEquals(ImageMode.NONE, QuestionImageService.mode("{}"));
        assertEquals(ImageMode.NONE, QuestionImageService.mode("{\"imageMode\":\"BOGUS\"}"));
    }

    @Test
    void documentImageIsUploadedOnceAndAttachedWithPage() {
        String json = "[" + question(",\"imageRef\":\"IMG1\"") + "," + question(",\"imageRef\":\"IMG1\"") + "]";
        JsonNode result = mapper.readTree(service(5).attach(json, ImageMode.DOCUMENT, List.of(img1), UUID.randomUUID()));
        assertEquals(1, uploads.size(), "the same document image is stored once");
        for (JsonNode q : result) {
            assertTrue(q.get("imageUrl").asText().startsWith("https://res.cloudinary.com/"));
            assertEquals("DOCUMENT", q.get("imageSource").asText());
            assertEquals(4, q.get("imagePage").asInt());
            assertFalse(q.has("imageRef"));
        }
    }

    @Test
    void modelInventedUrlsAreAlwaysRemoved() {
        String json = "[" + question(",\"imageUrl\":\"https://evil.example/x.png\",\"storageKey\":\"x\"").replace(
                "{\"label\":\"A\",\"content\":\"a\"}", "{\"label\":\"A\",\"content\":\"a\",\"imageUrl\":\"https://evil.example/o.png\"}") + "]";
        JsonNode q = mapper.readTree(service(5).attach(json, ImageMode.NONE, List.of(), UUID.randomUUID())).get(0);
        assertFalse(q.has("imageUrl"));
        assertFalse(q.has("storageKey"));
        assertFalse(q.get("options").get(0).has("imageUrl"));
        assertTrue(uploads.isEmpty());
    }

    @Test
    void unknownImageRefIsIgnoredAndDocumentModeNeverDraws() {
        String json = "[" + question(",\"imageRef\":\"IMG9\",\"imagePrompt\":\"a graph\"") + "]";
        JsonNode q = mapper.readTree(service(5).attach(json, ImageMode.DOCUMENT, List.of(img1), UUID.randomUUID())).get(0);
        assertFalse(q.has("imageUrl"));
        assertTrue(prompts.isEmpty());
    }

    @Test
    void generatedImagesRespectThePerJobLimit() {
        String json = "[" + question(",\"imagePrompt\":\"triangle ABC\"") + "," + question(",\"imagePrompt\":\"bar chart\"") + "]";
        JsonNode result = mapper.readTree(service(1).attach(json, ImageMode.GENERATE, List.of(), UUID.randomUUID()));
        assertEquals("GENERATED", result.get(0).get("imageSource").asText());
        assertEquals("triangle ABC", result.get(0).get("imagePrompt").asText());
        assertFalse(result.get(1).has("imageUrl"));
        assertTrue(result.get(1).get("imageNote").asText().contains("giới hạn"));
        assertEquals(1, prompts.size());
    }

    @Test
    void imageFailureKeepsTheQuestion() {
        drawn = Optional.empty();
        String json = "[" + question(",\"imagePrompt\":\"plan view\"") + "]";
        JsonNode q = mapper.readTree(service(5).attach(json, ImageMode.AUTO, List.of(), UUID.randomUUID())).get(0);
        assertEquals("Q", q.get("question").asText());
        assertFalse(q.has("imageUrl"));
        assertTrue(q.has("imageNote"));
    }

    @Test
    void documentImagesNeedVisionAndADocumentMode() {
        var document = new DocumentMetadata(UUID.randomUUID(), UUID.randomUUID(), "giao-trinh.pdf", "application/pdf", 10, "k", "c", java.time.Instant.now());
        assertEquals(1, service(5).documentImages(document, ImageMode.AUTO, true).size());
        assertTrue(service(5).documentImages(document, ImageMode.AUTO, false).isEmpty());
        assertTrue(service(5).documentImages(document, ImageMode.GENERATE, true).isEmpty());
    }

    @Test
    void instructionsListOnlyTheAllowedFields() {
        String docOnly = service(5).instructions(ImageMode.DOCUMENT, List.of(img1));
        assertTrue(docOnly.contains("IMG1") && docOnly.contains("imageRef"));
        assertFalse(docOnly.contains("imagePrompt\" to"));
        assertTrue(service(5).instructions(ImageMode.GENERATE, List.of()).contains("imagePrompt"));
        assertEquals("", service(5).instructions(ImageMode.DOCUMENT, List.of()));
        assertEquals("", service(5).instructions(ImageMode.NONE, List.of(img1)));
    }
}
