package com.examservice.application.port.out;

/** Downloads a question/option image so it can be embedded in an exported exam. */
public interface ExamImagePort {
    /**
     * @return the image bytes (JPEG or PNG)
     * @throws com.examservice.domain.exception.UpstreamServiceException when the image cannot be downloaded
     * @throws IllegalArgumentException when the URL is not an allowed image location
     */
    byte[] fetch(String url);
}
