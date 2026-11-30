package com.aiservice.infrastructure.persistence.adapter;

import com.aiservice.application.model.GenerationTrace;
import com.aiservice.application.model.GenerationTrace.RetrievedChunk;
import com.aiservice.application.port.out.GenerationTraceRepository;
import com.aiservice.domain.model.GenerationContextMode;
import com.aiservice.infrastructure.persistence.entity.GenerationTraceEntity;
import com.aiservice.infrastructure.persistence.repository.GenerationTraceJpaRepository;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import org.springframework.stereotype.Component;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.ObjectMapper;

@Component
public class GenerationTracePersistenceAdapter implements GenerationTraceRepository {
    private final GenerationTraceJpaRepository repository;
    private final ObjectMapper mapper;

    public GenerationTracePersistenceAdapter(GenerationTraceJpaRepository repository, ObjectMapper mapper) {
        this.repository = repository;
        this.mapper = mapper;
    }

    @Override
    public void save(GenerationTrace trace) {
        GenerationTraceEntity entity = new GenerationTraceEntity();
        entity.jobId = trace.jobId();
        entity.contextMode = trace.contextMode().name();
        entity.retrievalMethod = trace.retrievalMethod();
        entity.provider = trace.provider();
        entity.model = trace.model();
        entity.chunkSize = trace.chunkSize();
        entity.chunkOverlap = trace.chunkOverlap();
        entity.topK = trace.topK();
        entity.totalChunks = trace.totalChunks();
        entity.retrievedChunkCount = trace.retrievedChunkCount();
        entity.sourceCharacters = trace.sourceCharacters();
        entity.contextCharacters = trace.contextCharacters();
        entity.retrievedChunksJson = mapper.writeValueAsString(trace.retrievedChunks());
        entity.createdAt = trace.createdAt();
        repository.save(entity);
    }

    @Override
    public Optional<GenerationTrace> findByJobId(UUID jobId) {
        return repository.findById(jobId).map(this::toDomain);
    }

    private GenerationTrace toDomain(GenerationTraceEntity entity) {
        try {
            List<RetrievedChunk> chunks = mapper.readValue(entity.retrievedChunksJson,
                    new TypeReference<List<RetrievedChunk>>() { });
            return new GenerationTrace(entity.jobId, GenerationContextMode.valueOf(entity.contextMode),
                    entity.retrievalMethod, entity.provider, entity.model, entity.chunkSize,
                    entity.chunkOverlap, entity.topK, entity.totalChunks, entity.retrievedChunkCount,
                    entity.sourceCharacters, entity.contextCharacters, chunks, entity.createdAt);
        } catch (Exception exception) {
            throw new IllegalStateException("Invalid persisted generation trace", exception);
        }
    }
}
