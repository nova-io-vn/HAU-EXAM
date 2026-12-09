package com.notificationservice.presentation.controller;

import com.notificationservice.application.dto.ChannelPreferences;
import com.notificationservice.application.port.out.ChannelPreferenceStore;
import com.notificationservice.presentation.response.ApiResponse;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;

import java.util.UUID;

/** The signed-in user's switches for email and Telegram delivery. */
@RestController
@RequestMapping("/api/v1/notifications/channels")
public class ChannelPreferenceController {
    private final ChannelPreferenceStore store;

    public ChannelPreferenceController(ChannelPreferenceStore store) { this.store = store; }

    @GetMapping
    public ApiResponse<ChannelPreferences> get(@AuthenticationPrincipal Jwt jwt) {
        return ApiResponse.success(store.get(UUID.fromString(jwt.getSubject())));
    }

    @PutMapping
    public ApiResponse<ChannelPreferences> save(@AuthenticationPrincipal Jwt jwt, @Valid @RequestBody Request request) {
        UUID user = UUID.fromString(jwt.getSubject());
        store.save(user, new ChannelPreferences(request.email(), request.telegram()));
        return ApiResponse.success(store.get(user));
    }

    public record Request(@NotNull Boolean email, @NotNull Boolean telegram) { }
}
