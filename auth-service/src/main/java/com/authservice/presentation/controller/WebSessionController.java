package com.authservice.presentation.controller;

import com.authservice.application.dto.AuthDtos;
import com.authservice.application.service.AuthApplicationService;
import com.authservice.application.service.AuthApplicationService.AuthException;
import com.authservice.infrastructure.security.JwtTokenService.TokenException;
import com.authservice.presentation.response.ApiResponse;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.CacheControl;
import org.springframework.http.HttpHeaders;
import org.springframework.http.ResponseCookie;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.Instant;
import java.util.Arrays;
import java.util.Set;
import java.util.UUID;
import java.util.stream.Collectors;

@RestController
@RequestMapping(WebSessionController.PATH)
public class WebSessionController {
    static final String PATH = "/api/v1/auth/web";
    private static final String SESSION = "hau_web_session";
    private static final String REMEMBERED = "hau_web_remembered";
    private final AuthApplicationService auth;
    private final Set<String> origins;

    public WebSessionController(AuthApplicationService auth,
                                @Value("${WEB_AUTH_ALLOWED_ORIGINS:https://exam.nova.io.vn}") String origins) {
        this.auth = auth;
        this.origins = Arrays.stream(origins.split(",")).map(String::trim)
                .filter(origin -> !origin.isBlank()).collect(Collectors.toUnmodifiableSet());
    }

    public record Login(@NotBlank @Size(max = 50) String lecturerCode, @NotBlank String password, boolean remember) {}
    public record WebSession(UUID userId, String lecturerCode, String role, String facultyId,
                             String accessToken, Instant accessTokenExpiresAt) {}

    @PostMapping("/login")
    public ResponseEntity<ApiResponse<WebSession>> login(@Valid @RequestBody Login request, HttpServletRequest http) {
        requireTrustedBrowser(http);
        return issue(auth.login(request.lecturerCode(), request.password()), request.remember(),
                "LOGIN_SUCCESS", "Login successful");
    }

    @PostMapping("/refresh")
    public ResponseEntity<ApiResponse<WebSession>> refresh(
            @CookieValue(name = SESSION, required = false) String session,
            @CookieValue(name = REMEMBERED, required = false) String remembered, HttpServletRequest http) {
        requireTrustedBrowser(http);
        String token = session == null ? remembered : session;
        if (token == null || token.isBlank()) {
            throw new AuthException("INVALID_REFRESH_TOKEN", "Refresh token is invalid");
        }
        return issue(auth.refresh(token), session == null, "TOKEN_REFRESHED", "Access token refreshed");
    }

    @PostMapping("/logout")
    public ResponseEntity<ApiResponse<Void>> logout(
            @CookieValue(name = SESSION, required = false) String session,
            @CookieValue(name = REMEMBERED, required = false) String remembered, HttpServletRequest http) {
        requireTrustedBrowser(http);
        revoke(session);
        revoke(remembered);
        return ResponseEntity.ok().cacheControl(CacheControl.noStore())
                .header(HttpHeaders.SET_COOKIE, cookie(SESSION, "", 0), cookie(REMEMBERED, "", 0))
                .body(ApiResponse.success("LOGOUT_SUCCESS", "Logout successful", null));
    }

    private void revoke(String token) {
        if (token == null || token.isBlank()) return;
        try {
            auth.logout(token);
        } catch (TokenException ignored) {
            // An expired or malformed cookie can still be removed from the browser.
        }
    }

    private void requireTrustedBrowser(HttpServletRequest request) {
        String origin = request.getHeader(HttpHeaders.ORIGIN);
        if (origin == null || !origins.contains(origin) || !"1".equals(request.getHeader("X-HAU-Web-Auth"))) {
            throw new AuthException("WEB_AUTH_ORIGIN_DENIED", "Untrusted web authentication request");
        }
    }

    private ResponseEntity<ApiResponse<WebSession>> issue(AuthDtos.Session session, boolean remember, String code, String message) {
        long maxAge = remember ? Math.max(0, session.refreshTokenExpiresAt().getEpochSecond() - Instant.now().getEpochSecond()) : -1;
        return ResponseEntity.ok().cacheControl(CacheControl.noStore())
                .header(HttpHeaders.SET_COOKIE,
                        cookie(remember ? REMEMBERED : SESSION, session.refreshToken(), maxAge),
                        cookie(remember ? SESSION : REMEMBERED, "", 0))
                .body(ApiResponse.success(code, message, new WebSession(session.userId(), session.lecturerCode(),
                        session.role(), session.facultyId(), session.accessToken(), session.accessTokenExpiresAt())));
    }

    private String cookie(String name, String value, long maxAge) {
        return ResponseCookie.from(name, value).httpOnly(true).secure(true).sameSite("Strict")
                .path(PATH).maxAge(maxAge).build().toString();
    }
}
