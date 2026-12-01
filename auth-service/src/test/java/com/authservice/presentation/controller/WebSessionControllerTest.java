package com.authservice.presentation.controller;

import com.authservice.application.dto.AuthDtos;
import com.authservice.application.service.AuthApplicationService;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpHeaders;
import org.springframework.mock.web.MockHttpServletRequest;

import java.time.Instant;
import java.util.UUID;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

class WebSessionControllerTest {
    private static final String ORIGIN = "https://exam.nova.io.vn";
    private final AuthApplicationService auth = mock(AuthApplicationService.class);
    private final WebSessionController controller = new WebSessionController(auth, ORIGIN);
    private final AuthDtos.Session tokens = new AuthDtos.Session(UUID.randomUUID(), "GV001", "USER", "CNTT",
            "access-token", "new-refresh", Instant.now().plusSeconds(900), Instant.now().plusSeconds(3600));

    @Test void rememberedLoginSetsHostOnlyCookieAndReturnsOnlyAccessToken() {
        when(auth.login("GV001", "password")).thenReturn(tokens);
        var response = controller.login(new WebSessionController.Login("GV001", "password", true), request(ORIGIN, "1"));
        assertThat(response.getHeaders().get(HttpHeaders.SET_COOKIE)).first().asString()
                .contains("hau_web_remembered=new-refresh", "HttpOnly", "Secure", "SameSite=Strict",
                        "Path=/api/v1/auth/web", "Max-Age=").doesNotContain("Domain=");
        assertThat(response.getBody().data().accessToken()).isEqualTo("access-token");
        assertThat(response.getBody().data().toString()).doesNotContain("new-refresh");
    }

    @Test void rotationPreservesSessionLifetime() {
        when(auth.refresh("old")).thenReturn(tokens);
        var response = controller.refresh("old", null, request(ORIGIN, "1"));
        assertThat(response.getHeaders().get(HttpHeaders.SET_COOKIE)).first().asString()
                .contains("hau_web_session=new-refresh").doesNotContain("Max-Age", "Expires=");
    }

    @Test void requiresExactOriginAndCustomHeaderBeforeRevocation() {
        assertThatThrownBy(() -> controller.logout("old", null, request("https://other.nova.io.vn", "1")))
                .hasFieldOrPropertyWithValue("code", "WEB_AUTH_ORIGIN_DENIED");
        assertThatThrownBy(() -> controller.logout("old", null, request(ORIGIN, null)))
                .hasFieldOrPropertyWithValue("code", "WEB_AUTH_ORIGIN_DENIED");
        verifyNoInteractions(auth);
    }

    @Test void logoutRevokesAndExpiresBothCookieVariants() {
        var response = controller.logout(null, "old", request(ORIGIN, "1"));
        verify(auth).logout("old");
        assertThat(response.getHeaders().get(HttpHeaders.SET_COOKIE)).hasSize(2)
                .allSatisfy(header -> assertThat(header).contains("Max-Age=0", "Path=/api/v1/auth/web"));
    }

    private MockHttpServletRequest request(String origin, String marker) {
        var request = new MockHttpServletRequest();
        request.addHeader("Origin", origin);
        if (marker != null) request.addHeader("X-HAU-Web-Auth", marker);
        return request;
    }
}
