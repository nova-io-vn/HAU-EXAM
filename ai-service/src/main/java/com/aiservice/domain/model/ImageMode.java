package com.aiservice.domain.model;

/** How a question-generation job may attach illustrations to generated questions. */
public enum ImageMode {
    /** No images. */
    NONE,
    /** Only images extracted from the source document. */
    DOCUMENT,
    /** Only images drawn by an image-generation model. */
    GENERATE,
    /** Prefer document images; draw one only when the document has none that fits. */
    AUTO;

    public boolean usesDocument() { return this == DOCUMENT || this == AUTO; }
    public boolean usesGeneration() { return this == GENERATE || this == AUTO; }
}
