package com.aiservice.application.port.out;

import com.aiservice.domain.model.SourceImage;
import java.util.List;

public interface AiProvider {
    String generateQuestions(String sourceText, String requestJson);

    /**
     * Generates questions while letting a vision-capable model look at document images.
     * Providers without vision ignore the images.
     */
    default String generateQuestions(String sourceText, String requestJson, List<SourceImage> images) {
        return generateQuestions(sourceText, requestJson);
    }

    /** Whether the configured provider can read images sent with the prompt. */
    default boolean supportsVision() {
        return false;
    }

    String analyze(String sourceText, String requestJson);
    String chat(String sourceText, String requestJson);
    String systemHelp(String roleKnowledge, String requestJson);
}
