package com.aiservice.application.service;

import com.aiservice.application.port.out.*;
import com.aiservice.domain.model.*;
import java.util.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import tools.jackson.databind.*;
import tools.jackson.databind.node.*;

/**
 * Illustrations for AI-generated questions.
 * <ul>
 *   <li>Document images: pictures extracted from the source document are shown to a vision model as
 *       IMG1..IMGn; a question that needs one answers with {@code imageRef}.</li>
 *   <li>Generated images: a question that needs a figure the document lacks answers with
 *       {@code imagePrompt}, which an image model draws.</li>
 * </ul>
 * Images are stored through Question Service, and the stored URL is written into the result. URLs the
 * model writes itself are always discarded. A failed image never fails the job: the question is kept
 * without it and carries an {@code imageNote}. Every AI question still goes through human review.
 */
@Service
public class QuestionImageService {
    private static final Logger log = LoggerFactory.getLogger(QuestionImageService.class);
    public static final String DOCUMENT = "DOCUMENT";
    public static final String GENERATED = "GENERATED";
    private static final int MAX_PROMPT_CHARS = 1500;

    private final DocumentImageExtractor extractor;
    private final StoragePort storage;
    private final ImageGenerationPort generator;
    private final QuestionImageStoragePort imageStore;
    private final ObjectMapper mapper;
    private final int maxDocumentImages;
    private final int maxGeneratedImages;

    public QuestionImageService(DocumentImageExtractor extractor, StoragePort storage, ImageGenerationPort generator,
                                QuestionImageStoragePort imageStore, ObjectMapper mapper,
                                @Value("${ai.image.max-document-images:8}") int maxDocumentImages,
                                @Value("${ai.image.max-generated-per-job:5}") int maxGeneratedImages) {
        this.extractor = extractor;
        this.storage = storage;
        this.generator = generator;
        this.imageStore = imageStore;
        this.mapper = mapper;
        this.maxDocumentImages = maxDocumentImages;
        this.maxGeneratedImages = maxGeneratedImages;
    }

    /** The image mode stored in a generation request; the older includeImages flag means AUTO. */
    public static ImageMode mode(String requestJson) {
        try {
            JsonNode request = new ObjectMapper().readTree(requestJson);
            String value = request.path("imageMode").asText("");
            if (!value.isBlank()) return ImageMode.valueOf(value);
            return request.path("includeImages").asBoolean(false) ? ImageMode.AUTO : ImageMode.NONE;
        } catch (RuntimeException e) {
            return ImageMode.NONE;
        }
    }

    /** Pictures of the source document that the model may cite; empty when the mode or provider cannot use them. */
    public List<SourceImage> documentImages(DocumentMetadata document, ImageMode mode, boolean visionProvider) {
        if (document == null || !mode.usesDocument() || !visionProvider) return List.of();
        try (var data = storage.read(document.storageKey())) {
            return extractor.extract(document.originalName(), document.contentType(), data, maxDocumentImages);
        } catch (Exception e) {
            log.warn("Document images unavailable; documentId={} errorType={}", document.id(), e.getClass().getSimpleName());
            return List.of();
        }
    }

    /** Extra request text that tells the model which image fields it may return. Empty for NONE. */
    public String instructions(ImageMode mode, List<SourceImage> images) {
        if (mode == ImageMode.NONE) return "";
        boolean refs = mode.usesDocument() && !images.isEmpty();
        boolean draw = mode.usesGeneration();
        if (!refs && !draw) return "";
        var text = new StringBuilder("\nIMAGES:\n");
        if (refs) {
            text.append("- ").append(images.size()).append(" picture(s) from the source document are attached, labelled ");
            text.append(String.join(", ", images.stream().map(SourceImage::ref).toList())).append(".\n");
            text.append("- When a question is about something shown in one of them (diagram, chart, drawing, table, photo), set \"imageRef\" to its label, e.g. \"IMG1\". The question must refer to the picture and be answerable with it. Do not cite decorative or unrelated pictures.\n");
        }
        if (draw) {
            text.append("- Only when a question truly needs a figure").append(refs ? " that none of the attached pictures shows" : "")
                .append(" (diagram, graph, geometric figure, plan or sketch), set \"imagePrompt\" to a precise English description of a clean, simple educational illustration on a white background. The figure must not reveal the correct answer and must not contain the answer options or long text. Most questions need no figure.\n");
        }
        if (refs && draw) text.append("- Prefer imageRef over imagePrompt.\n");
        text.append("- Never output imageUrl or storageKey.\n");
        return text.toString();
    }

    /** Resolves imageRef / imagePrompt of a validated question array into stored image URLs. */
    public String attach(String validatedQuestions, ImageMode mode, List<SourceImage> images, UUID jobId) {
        ArrayNode questions = (ArrayNode) mapper.readTree(validatedQuestions);
        Map<String, SourceImage> byRef = new HashMap<>();
        for (SourceImage image : images) byRef.put(image.ref(), image);
        Map<String, QuestionImageStoragePort.StoredQuestionImage> uploaded = new HashMap<>();
        int generated = 0;
        int index = 0;
        for (JsonNode node : questions) {
            ObjectNode question = (ObjectNode) node;
            index++;
            String ref = text(question, "imageRef");
            String prompt = text(question, "imagePrompt");
            clearImageFields(question);
            if (mode == ImageMode.NONE) continue;
            try {
                if (ref != null && mode.usesDocument() && byRef.containsKey(ref)) {
                    SourceImage image = byRef.get(ref);
                    var stored = uploaded.computeIfAbsent(ref, key -> imageStore.upload(image.bytes(), image.mimeType(), fileName(jobId, key, image.mimeType())));
                    setImage(question, stored, DOCUMENT);
                    if (image.page() != null) question.put("imagePage", image.page());
                } else if (prompt != null && mode.usesGeneration()) {
                    if (generated >= maxGeneratedImages) {
                        question.put("imageNote", "Đã đạt giới hạn " + maxGeneratedImages + " ảnh AI tạo cho mỗi tác vụ.");
                        continue;
                    }
                    String safePrompt = prompt.length() > MAX_PROMPT_CHARS ? prompt.substring(0, MAX_PROMPT_CHARS) : prompt;
                    var picture = generator.generate(safePrompt);
                    if (picture.isEmpty()) {
                        question.put("imageNote", "Nhà cung cấp AI hiện tại không hỗ trợ tạo ảnh.");
                        continue;
                    }
                    generated++;
                    var stored = imageStore.upload(picture.get().bytes(), picture.get().mimeType(),
                            fileName(jobId, "gen" + index, picture.get().mimeType()));
                    setImage(question, stored, GENERATED);
                    question.put("imagePrompt", safePrompt);
                }
            } catch (RuntimeException e) {
                log.warn("Question image skipped; jobId={} question={} errorType={}", jobId, index, e.getClass().getSimpleName());
                question.put("imageNote", "Không thể gắn ảnh minh họa; câu hỏi được giữ lại không kèm ảnh.");
            }
        }
        return mapper.writeValueAsString(questions);
    }

    private static void setImage(ObjectNode question, QuestionImageStoragePort.StoredQuestionImage stored, String source) {
        question.put("imageUrl", stored.url());
        question.put("storageKey", stored.storageKey());
        question.put("imageSource", source);
    }

    /** Drops every image field the model produced, so only URLs stored by this service survive. */
    private static void clearImageFields(ObjectNode question) {
        question.remove(List.of("imageRef", "imagePrompt", "imageUrl", "storageKey", "imageSource", "imagePage", "imageNote", "requiresImage"));
        JsonNode options = question.get("options");
        if (options != null && options.isArray())
            for (JsonNode option : options) if (option instanceof ObjectNode o) o.remove(List.of("imageUrl", "storageKey"));
    }

    private static String text(JsonNode node, String field) {
        JsonNode value = node.get(field);
        return value != null && value.isTextual() && !value.asText().isBlank() ? value.asText().trim() : null;
    }

    private static String fileName(UUID jobId, String key, String mimeType) {
        return "ai-" + jobId + "-" + key.toLowerCase(Locale.ROOT) + ("image/png".equals(mimeType) ? ".png" : ".jpg");
    }
}
