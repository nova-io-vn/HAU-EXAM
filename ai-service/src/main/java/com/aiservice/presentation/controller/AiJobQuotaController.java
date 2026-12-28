package com.aiservice.presentation.controller;

import com.aiservice.application.service.AiUsagePolicy;
import com.aiservice.domain.model.JobQuota;
import com.aiservice.presentation.response.ApiResponse;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import java.util.UUID;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1")
public class AiJobQuotaController {
    private final AiUsagePolicy usage;

    public AiJobQuotaController(AiUsagePolicy usage) { this.usage = usage; }

    @GetMapping("/ai/quota")
    @PreAuthorize("hasRole('USER')")
    public ApiResponse<AiUsagePolicy.QuotaStatus> status(@AuthenticationPrincipal Jwt jwt) {
        return ApiResponse.ok(usage.status(UUID.fromString(jwt.getSubject())));
    }

    @GetMapping("/admin/ai/quota")
    @PreAuthorize("hasRole('SYSTEM_ADMIN')")
    public ApiResponse<JobQuota> settings() { return ApiResponse.ok(usage.quota()); }

    @PutMapping("/admin/ai/quota")
    @PreAuthorize("hasRole('SYSTEM_ADMIN')")
    public ApiResponse<JobQuota> save(@AuthenticationPrincipal Jwt jwt, @Valid @RequestBody Request request) {
        return ApiResponse.ok(usage.saveQuota(new JobQuota(request.limit(), request.period()), UUID.fromString(jwt.getSubject())));
    }

    public record Request(@Min(1) @Max(100_000) int limit, @NotNull JobQuota.Period period) {}
}
