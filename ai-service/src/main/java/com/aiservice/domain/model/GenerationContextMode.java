package com.aiservice.domain.model;

public enum GenerationContextMode {
    NO_CONTEXT,
    FULL_DOCUMENT,
    RAG,
    EVIDENCE_RAG,
    BM25_RAG,
    AUDITED_RAG,
    COVERAGE_RAG
}
