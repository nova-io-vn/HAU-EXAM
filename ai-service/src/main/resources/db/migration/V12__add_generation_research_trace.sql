CREATE TABLE ai_generation_traces (
    job_id UUID PRIMARY KEY REFERENCES ai_jobs(id) ON DELETE CASCADE,
    context_mode VARCHAR(30) NOT NULL,
    retrieval_method VARCHAR(80) NOT NULL,
    provider VARCHAR(40) NOT NULL,
    model VARCHAR(160) NOT NULL,
    chunk_size INTEGER NOT NULL,
    chunk_overlap INTEGER NOT NULL,
    top_k INTEGER NOT NULL,
    total_chunks INTEGER NOT NULL,
    retrieved_chunk_count INTEGER NOT NULL,
    source_characters INTEGER NOT NULL,
    context_characters INTEGER NOT NULL,
    retrieved_chunks_json TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    CONSTRAINT ck_generation_trace_chunk_size CHECK (chunk_size BETWEEN 100 AND 2000),
    CONSTRAINT ck_generation_trace_chunk_overlap CHECK (chunk_overlap >= 0 AND chunk_overlap < chunk_size),
    CONSTRAINT ck_generation_trace_top_k CHECK (top_k BETWEEN 1 AND 20),
    CONSTRAINT ck_generation_trace_counts CHECK (
        total_chunks >= 0 AND retrieved_chunk_count >= 0 AND
        source_characters >= 0 AND context_characters >= 0
    )
);

CREATE INDEX idx_generation_traces_mode_created
    ON ai_generation_traces(context_mode, created_at DESC);
