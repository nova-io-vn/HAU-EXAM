package com.aiservice.infrastructure.persistence.repository;

import com.aiservice.infrastructure.persistence.entity.GenerationTraceEntity;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;

public interface GenerationTraceJpaRepository extends JpaRepository<GenerationTraceEntity, UUID> { }
