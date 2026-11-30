package com.aiservice.application.port.out;

import com.aiservice.application.model.GenerationTrace;
import java.util.Optional;
import java.util.UUID;

public interface GenerationTraceRepository {
    void save(GenerationTrace trace);
    Optional<GenerationTrace> findByJobId(UUID jobId);
}
