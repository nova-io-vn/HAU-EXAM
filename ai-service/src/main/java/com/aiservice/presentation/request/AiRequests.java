package com.aiservice.presentation.request;

import jakarta.validation.constraints.*;

import java.util.UUID;

public final class AiRequests {
    private AiRequests() {
    }

    public enum OutputLanguage { VI, EN }

    public enum ContextMode { NO_CONTEXT, FULL_DOCUMENT, RAG, EVIDENCE_RAG, BM25_RAG, AUDITED_RAG, COVERAGE_RAG }

    public record GenerateRequest(UUID documentId, @Min(1) @Max(100) int count, String difficulty,
                                  UUID topicId, @NotNull UUID subjectId, @NotNull UUID chapterId, OutputLanguage language,
                                  Boolean includeImages, @Size(max = 10000) String description,
                                  @Size(max = 10000) String additionalRequirements, ContextMode contextMode,
                                  @Size(max = 2000) String retrievalQuery,
                                  @Min(1) @Max(20) Integer retrievalTopK,
                                  @Min(100) @Max(2000) Integer chunkSize,
                                  @Min(0) @Max(500) Integer chunkOverlap,
                                  com.aiservice.domain.model.ImageMode imageMode) {
        public OutputLanguage languageOrDefault() { return language == null ? OutputLanguage.VI : language; }
        public boolean includeImagesOrDefault() { return Boolean.TRUE.equals(includeImages); }
        /** NONE, DOCUMENT, GENERATE or AUTO; the older includeImages=true means AUTO. */
        public com.aiservice.domain.model.ImageMode imageModeOrDefault() {
            if (imageMode != null) return imageMode;
            return includeImagesOrDefault() ? com.aiservice.domain.model.ImageMode.AUTO : com.aiservice.domain.model.ImageMode.NONE;
        }
        public ContextMode contextModeOrDefault() {
            return contextMode == null ? (documentId == null ? ContextMode.NO_CONTEXT : ContextMode.FULL_DOCUMENT) : contextMode;
        }

        @AssertTrue(message = "RAG requires a source document and retrieval query")
        public boolean isResearchContextValid() {
            ContextMode mode = contextModeOrDefault();
            if (mode == ContextMode.AUDITED_RAG && count > 3) return false;
            if (mode == ContextMode.NO_CONTEXT) return true;
            if (documentId == null) return false;
            if ((mode != ContextMode.FULL_DOCUMENT) && (retrievalQuery == null || retrievalQuery.isBlank())
                    && (description == null || description.isBlank())
                    && (additionalRequirements == null || additionalRequirements.isBlank())) return false;
            int size = chunkSize == null ? 500 : chunkSize;
            int overlap = chunkOverlap == null ? 80 : chunkOverlap;
            return overlap < size;
        }
    }

    public record AnalyzeRequest(@NotNull UUID documentId, @NotBlank String analysisType) {
    }

    public record ChatRequest(UUID documentId, @NotBlank @Size(max = 4000) String message) {
    }
}
