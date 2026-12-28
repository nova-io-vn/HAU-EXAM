package com.aiservice.application.port.out;

import com.aiservice.domain.model.JobQuota;
import java.time.Instant;
import java.util.Optional;
import java.util.UUID;

public interface JobQuotaSettings {
    Optional<JobQuota> find();
    void save(JobQuota quota, UUID actor, Instant updatedAt);
}
