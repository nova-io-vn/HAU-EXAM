package com.aiservice.infrastructure.external;

import com.aiservice.infrastructure.persistence.entity.AiSettingsEntity;
import com.aiservice.infrastructure.persistence.repository.AiSettingsRepository;
import com.aiservice.infrastructure.security.AiSecretProtector;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.mock.env.MockEnvironment;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;
import tools.jackson.databind.ObjectMapper;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.mockito.ArgumentMatchers.contains;
import static org.hamcrest.Matchers.containsString;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.jsonPath;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

class RuntimeAiProviderResolverTest {
    @Test
    void openAiKuteRequestRequiresJsonWithAnswerAndActions() {
        var settings = mock(AiSettingsRepository.class);
        var protector = mock(AiSecretProtector.class);
        var configured = new AiSettingsEntity();
        configured.provider = "OPENAI";
        configured.model = "gpt-4.1-mini";
        configured.apiKeyEncrypted = "encrypted";
        when(settings.findAll()).thenReturn(List.of(configured));
        when(protector.decrypt("encrypted")).thenReturn("test-key");
        var builder = RestClient.builder();
        var server = MockRestServiceServer.bindTo(builder).build();
        var mapper = new ObjectMapper();
        var endpoint = "https://provider.example.test/v1/chat/completions";
        var env = new MockEnvironment().withProperty("ai.provider.openai-url", endpoint);
        String reply = "{\"answer\":\"FIFO serves the oldest item first.\",\"actions\":[]}";
        String providerResponse = mapper.writeValueAsString(Map.of("choices", List.of(Map.of("message", Map.of("content", reply)))));
        server.expect(requestTo(endpoint))
                .andExpect(jsonPath("$.model").value("gpt-4.1-mini"))
                .andExpect(jsonPath("$.response_format.type").value("json_object"))
                .andExpect(jsonPath("$.messages[0].role").value("system"))
                .andExpect(jsonPath("$.messages[0].content").value(containsString("{\"answer\":")))
                .andExpect(jsonPath("$.messages[1].role").value("user"))
                .andExpect(jsonPath("$.messages[1].content").value(containsString("What is FIFO?")))
                .andExpect(jsonPath("$.tools").doesNotExist())
                .andRespond(withSuccess(providerResponse, MediaType.APPLICATION_JSON));

        var resolver = new RuntimeAiProviderResolver(settings, protector, mock(GeminiAdapter.class), builder, mapper, env);
        assertEquals(reply, resolver.systemHelp("role knowledge", "What is FIFO?"));
        server.verify();
    }

    @Test
    void geminiKuteKeepsInstructionsSeparateFromUntrustedText() {
        var builder = RestClient.builder();
        var server = MockRestServiceServer.bindTo(builder).build();
        var mapper = new ObjectMapper();
        var endpoint = "https://provider.example.test/v1beta/models/example:generateContent?key=";
        String reply = "{\"answer\":\"Hello\",\"actions\":[]}";
        String response = mapper.writeValueAsString(Map.of("candidates",
                List.of(Map.of("content", Map.of("parts", List.of(Map.of("text", reply)))))));
        server.expect(requestTo(endpoint + "test-key"))
                .andExpect(jsonPath("$.systemInstruction.parts[0].text").value(containsString("no tools")))
                .andExpect(jsonPath("$.contents[0].parts[0].text").value(containsString("How does FIFO work?")))
                .andExpect(jsonPath("$.tools").doesNotExist())
                .andRespond(withSuccess(response, MediaType.APPLICATION_JSON));

        assertEquals(reply, new GeminiAdapter(builder, mapper, endpoint, "test-key")
                .systemHelp("role knowledge", "How does FIFO work?"));
        server.verify();
    }

    @Test
    void savedGeminiConfigurationIsUsedAtRuntime() {
        AiSettingsRepository settings = mock(AiSettingsRepository.class);
        AiSecretProtector protector = mock(AiSecretProtector.class);
        GeminiAdapter gemini = mock(GeminiAdapter.class);
        AiSettingsEntity configured = new AiSettingsEntity();
        configured.provider = "GEMINI";
        configured.model = "gemini-custom";
        configured.persona = "CONCISE";
        configured.apiKeyEncrypted = "encrypted";
        when(settings.findAll()).thenReturn(List.of(configured));
        when(protector.decrypt("encrypted")).thenReturn("runtime-key");
        when(gemini.generateQuestions("source", "request", "runtime-key", "gemini-custom")).thenReturn("[]");
        var resolver = new RuntimeAiProviderResolver(settings, protector, gemini, RestClient.builder(), new ObjectMapper(), new MockEnvironment());

        assertEquals("[]", resolver.generateQuestions("source", "request"));
        verify(gemini).generateQuestions("source", "request", "runtime-key", "gemini-custom");
    }

    @Test
    void savedModelUsesEnvironmentCredentialWhenAdminKeepsExistingKey() {
        AiSettingsRepository settings = mock(AiSettingsRepository.class);
        AiSecretProtector protector = mock(AiSecretProtector.class);
        GeminiAdapter gemini = mock(GeminiAdapter.class);
        AiSettingsEntity configured = new AiSettingsEntity();
        configured.provider = "GEMINI";
        configured.model = "gemini-selected";
        when(settings.findAll()).thenReturn(List.of(configured));
        when(gemini.generateQuestions("source", "request", "environment-key", "gemini-selected")).thenReturn("[]");
        var environment = new MockEnvironment().withProperty("ai.provider.api-key", "environment-key");
        var resolver = new RuntimeAiProviderResolver(settings, protector, gemini, RestClient.builder(), new ObjectMapper(), environment);

        assertEquals("[]", resolver.generateQuestions("source", "request"));
        verify(gemini).generateQuestions("source", "request", "environment-key", "gemini-selected");
    }

    @Test
    void savedPersonaIsAppliedToTheNextKuteRequest() {
        AiSettingsRepository settings = mock(AiSettingsRepository.class);
        AiSecretProtector protector = mock(AiSecretProtector.class);
        GeminiAdapter gemini = mock(GeminiAdapter.class);
        AiSettingsEntity configured = new AiSettingsEntity();
        configured.provider = "GEMINI"; configured.model = "gemini-custom"; configured.apiKeyEncrypted = "encrypted"; configured.persona = "CONCISE";
        when(settings.findAll()).thenReturn(List.of(configured));
        when(protector.decrypt("encrypted")).thenReturn("runtime-key");
        when(gemini.systemHelp(org.mockito.ArgumentMatchers.eq("source"), org.mockito.ArgumentMatchers.eq("request"), org.mockito.ArgumentMatchers.eq("runtime-key"), org.mockito.ArgumentMatchers.eq("gemini-custom"), org.mockito.ArgumentMatchers.anyString())).thenReturn("{}");
        var resolver = new RuntimeAiProviderResolver(settings, protector, gemini, RestClient.builder(), new ObjectMapper(), new MockEnvironment());

        assertEquals("{}", resolver.systemHelp("source", "request"));
        verify(gemini).systemHelp(org.mockito.ArgumentMatchers.eq("source"), org.mockito.ArgumentMatchers.eq("request"), org.mockito.ArgumentMatchers.eq("runtime-key"), org.mockito.ArgumentMatchers.eq("gemini-custom"), contains("extremely concise"));
    }
}
