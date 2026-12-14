package com.aiservice.application.port.out;

/** Stores a question illustration through Question Service, which owns question images. */
public interface QuestionImageStoragePort {
    StoredQuestionImage upload(byte[] bytes, String mimeType, String filename);

    record StoredQuestionImage(String url, String storageKey) {
    }
}
