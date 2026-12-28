package com.aiservice.domain.model;

public record JobQuota(int limit, Period period) {
    public enum Period { HOUR, DAY, WEEK, MONTH }
}
