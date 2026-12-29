package com.aiservice.application.port.out;

import com.aiservice.domain.model.AiJob;
import java.util.*;

public interface AiJobRepository {
    AiJob save(AiJob j);
    Optional<AiJob> findById(UUID id);
    default Optional<AiJob> lockForWorker(UUID id) { return findById(id); }
    default Optional<AiJob> lockForAdmin(UUID id) { return findById(id); }
    default void delete(UUID id) { throw new UnsupportedOperationException(); }
    com.aiservice.application.model.WorkspacePage<AiJob> findByOwner(UUID owner, int page, int size);
    com.aiservice.application.model.WorkspacePage<AiJob> findAll(int page, int size);
    com.aiservice.application.model.WorkspacePage<AiJob> findInProgress(int page, int size);
}
