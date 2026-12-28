package com.aiservice.infrastructure.persistence.adapter;

import com.aiservice.application.port.out.JobQuotaSettings;
import com.aiservice.domain.model.JobQuota;
import java.sql.Timestamp;
import java.time.Instant;
import java.util.Optional;
import java.util.UUID;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
public class JdbcJobQuotaSettings implements JobQuotaSettings {
    private final JdbcTemplate jdbc;

    public JdbcJobQuotaSettings(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public Optional<JobQuota> find() {
        return jdbc.query("""
                SELECT job_limit, period FROM ai_job_quota_settings
                WHERE id = 1 AND job_limit IS NOT NULL
                """, (rs, row) -> new JobQuota(rs.getInt("job_limit"),
                JobQuota.Period.valueOf(rs.getString("period")))).stream().findFirst();
    }

    @Override
    public void save(JobQuota quota, UUID actor, Instant updatedAt) {
        jdbc.update("""
                UPDATE ai_job_quota_settings
                SET job_limit = ?, period = ?, updated_by = ?, updated_at = ?
                WHERE id = 1
                """, quota.limit(), quota.period().name(), actor, Timestamp.from(updatedAt));
    }
}
