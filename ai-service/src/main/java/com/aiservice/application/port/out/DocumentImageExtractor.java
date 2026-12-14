package com.aiservice.application.port.out;

import com.aiservice.domain.model.SourceImage;
import java.io.InputStream;
import java.util.List;

/** Pulls embedded pictures out of an uploaded document (PDF, DOCX, PPTX). */
public interface DocumentImageExtractor {
    List<SourceImage> extract(String filename, String contentType, InputStream data, int maxImages);
}
