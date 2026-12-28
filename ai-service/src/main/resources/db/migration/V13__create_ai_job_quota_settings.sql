CREATE TABLE ai_job_quota_settings (
    id SMALLINT PRIMARY KEY CHECK (id = 1),
    job_limit INTEGER CHECK (job_limit BETWEEN 1 AND 100000),
    period VARCHAR(12) CHECK (period IN ('HOUR', 'DAY', 'WEEK', 'MONTH')),
    updated_by UUID,
    updated_at TIMESTAMP WITH TIME ZONE
);

INSERT INTO ai_job_quota_settings (id) VALUES (1);
