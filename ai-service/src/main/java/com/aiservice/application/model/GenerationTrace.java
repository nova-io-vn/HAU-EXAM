package com.aiservice.application.model;

import com.aiservice.domain.model.GenerationContextMode;
import java.time.Instant;
import java.util.List;
import java.util.UUID;

public record GenerationTrace(
        UUID jobId,
        GenerationContextMode contextMode,
        String retrievalMethod,
        String provider,
        String model,
        int chunkSize,
        int chunkOverlap,
        int topK,
        int totalChunks,
        int retrievedChunkCount,
        int sourceCharacters,
        int contextCharacters,
        List<RetrievedChunk> retrievedChunks,
        Instant createdAt) {

    public GenerationTrace {
        retrievedChunks = retrievedChunks == null ? List.of() : List.copyOf(retrievedChunks);
    }

    public record RetrievedChunk(int index, double score, int characters) { }
}
