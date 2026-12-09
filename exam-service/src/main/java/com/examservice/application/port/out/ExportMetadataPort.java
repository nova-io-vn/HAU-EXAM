package com.examservice.application.port.out;

import java.util.UUID;

public interface ExportMetadataPort {
    String facultyName(String facultyCode);
    Subject subject(UUID subjectId, String bearerToken);
    record Subject(String code,String name){}
}
