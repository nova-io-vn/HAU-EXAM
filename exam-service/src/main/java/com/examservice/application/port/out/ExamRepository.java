package com.examservice.application.port.out;

import com.examservice.domain.model.Exam;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

public interface ExamRepository {
    Exam save(Exam exam);
    Optional<Exam> findById(UUID id);
    List<Exam> findByFaculty(String facultyId);
    Optional<Exam> findForChange(UUID id, String facultyId);
    void delete(UUID id);
}
