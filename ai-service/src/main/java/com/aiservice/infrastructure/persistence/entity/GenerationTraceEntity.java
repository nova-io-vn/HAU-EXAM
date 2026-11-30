package com.aiservice.infrastructure.persistence.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "ai_generation_traces")
public class GenerationTraceEntity {
    @Id
    @Column(name = "job_id")
    public UUID jobId;
    @Column(name = "context_mode", nullable = false, length = 30)
    public String contextMode;
    @Column(name = "retrieval_method", nullable = false, length = 80)
    public String retrievalMethod;
    @Column(nullable = false, length = 40)
    public String provider;
    @Column(nullable = false, length = 160)
    public String model;
    @Column(name = "chunk_size", nullable = false)
    public int chunkSize;
    @Column(name = "chunk_overlap", nullable = false)
    public int chunkOverlap;
    @Column(name = "top_k", nullable = false)
    public int topK;
    @Column(name = "total_chunks", nullable = false)
    public int totalChunks;
    @Column(name = "retrieved_chunk_count", nullable = false)
    public int retrievedChunkCount;
    @Column(name = "source_characters", nullable = false)
    public int sourceCharacters;
    @Column(name = "context_characters", nullable = false)
    public int contextCharacters;
    @Column(name = "retrieved_chunks_json", nullable = false, columnDefinition = "text")
    public String retrievedChunksJson;
    @Column(name = "created_at", nullable = false)
    public Instant createdAt;
}
