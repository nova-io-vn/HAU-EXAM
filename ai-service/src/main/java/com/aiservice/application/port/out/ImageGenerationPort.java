package com.aiservice.application.port.out;

import java.util.Optional;

/** Draws an illustration with the configured AI provider (Gemini or OpenAI). */
public interface ImageGenerationPort {
    /** Empty when the configured provider cannot generate images. */
    Optional<GeneratedImage> generate(String prompt);

    record GeneratedImage(byte[] bytes, String mimeType) {
    }
}
