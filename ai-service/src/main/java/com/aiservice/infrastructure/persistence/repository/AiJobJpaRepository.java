package com.aiservice.infrastructure.persistence.repository;

import com.aiservice.infrastructure.persistence.entity.AiJobEntity;

import java.util.UUID;
import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface AiJobJpaRepository extends JpaRepository<AiJobEntity, UUID> {
    @Query(value = "SELECT id FROM ai_jobs WHERE id = :id FOR UPDATE", nativeQuery = true)
    Optional<UUID> lockWorker(@Param("id") UUID id);
    @Query(value = "SELECT id FROM ai_jobs WHERE id = :id FOR UPDATE NOWAIT", nativeQuery = true)
    Optional<UUID> lockAdmin(@Param("id") UUID id);
    org.springframework.data.domain.Page<AiJobEntity> findByRequestedBy(UUID owner, org.springframework.data.domain.Pageable pageable);
    org.springframework.data.domain.Page<AiJobEntity> findByStatusIn(
            java.util.Collection<com.aiservice.domain.model.JobStatus> statuses,
            org.springframework.data.domain.Pageable pageable);
}
