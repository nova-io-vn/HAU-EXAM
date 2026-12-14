package com.aiservice.domain.model;

/**
 * An image taken from a source document (or produced by an image model) that may illustrate a question.
 * {@code ref} is the stable label shown to the language model, for example {@code IMG3}.
 */
public record SourceImage(String ref, byte[] bytes, String mimeType, Integer page, int width, int height) {
    public SourceImage {
        if (ref == null || ref.isBlank()) throw new IllegalArgumentException("Image ref is required");
        if (bytes == null || bytes.length == 0) throw new IllegalArgumentException("Image bytes are required");
        if (!"image/png".equals(mimeType) && !"image/jpeg".equals(mimeType))
            throw new IllegalArgumentException("Only PNG or JPEG images are supported");
    }
}
