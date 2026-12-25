package com.aiservice.infrastructure.persistence.repository;

import com.aiservice.infrastructure.persistence.entity.DocumentEntity;

import java.util.UUID;

import org.springframework.data.jpa.repository.JpaRepository;

public interface DocumentJpaRepository extends JpaRepository<DocumentEntity, UUID> {
    org.springframework.data.domain.Page<DocumentEntity> findByOwnerId(UUID owner, org.springframework.data.domain.Pageable pageable);

    @org.springframework.data.jpa.repository.Modifying
    @org.springframework.data.jpa.repository.Query(value="UPDATE ai_jobs SET document_id=NULL WHERE document_id=?1 AND status IN ('COMPLETED','FAILED','CANCELLED')", nativeQuery=true)
    int unlinkFinished(UUID id);

    @org.springframework.data.jpa.repository.Modifying
    @org.springframework.data.jpa.repository.Query(value="DELETE FROM ai_chat_attachments WHERE document_id=?1", nativeQuery=true)
    int detach(UUID id);

    @org.springframework.data.jpa.repository.Query(value="SELECT COUNT(*) FROM ai_jobs WHERE document_id=?1 AND status NOT IN ('COMPLETED','FAILED','CANCELLED')", nativeQuery=true)
    long active(UUID id);

}
