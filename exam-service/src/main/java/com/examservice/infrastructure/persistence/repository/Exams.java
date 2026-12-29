package com.examservice.infrastructure.persistence.repository;

import com.examservice.infrastructure.persistence.entity.ExamEntity;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface Exams extends JpaRepository<ExamEntity, UUID> {
    List<ExamEntity> findAllByFacultyIdOrderByUpdatedAtDesc(String facultyId);

    @Query(value = "SELECT id FROM exams WHERE id = :id AND faculty_id = :facultyId FOR UPDATE", nativeQuery = true)
    Optional<UUID> lockScopedId(@Param("id") UUID id, @Param("facultyId") String facultyId);
}
