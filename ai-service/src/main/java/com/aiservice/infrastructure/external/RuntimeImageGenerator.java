package com.aiservice.infrastructure.external;

import com.aiservice.application.port.out.ImageGenerationPort;
import com.aiservice.domain.exception.ProviderException;
import com.aiservice.infrastructure.images.ImageCodec;
import com.aiservice.infrastructure.persistence.repository.AiSettingsRepository;
import com.aiservice.infrastructure.security.AiSecretProtector;
import java.util.*;
import java.util.regex.Matcher;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.*;
import tools.jackson.databind.*;

/**
 * Draws question illustrations with the provider chosen in AI settings: a Gemini image model
 * ({@code generateContent} with an IMAGE response) or the OpenAI Images API. Mistral has no image
 * model here, so it yields no image.
 */
@Component
public class RuntimeImageGenerator implements ImageGenerationPort {
    private final AiSettingsRepository settings;
    private final AiSecretProtector protector;
    private final RestClient client;
    private final ObjectMapper mapper;
    private final String geminiUrl, geminiKey, geminiImageModel, openAiImageUrl, openAiImageModel;

    public RuntimeImageGenerator(AiSettingsRepository settings, AiSecretProtector protector, RestClient.Builder builder, ObjectMapper mapper,
                                 @Value("${ai.provider.url}") String geminiUrl,
                                 @Value("${ai.provider.api-key:}") String geminiKey,
                                 @Value("${ai.image.gemini-model:gemini-2.5-flash-image}") String geminiImageModel,
                                 @Value("${ai.image.openai-url:https://api.openai.com/v1/images/generations}") String openAiImageUrl,
                                 @Value("${ai.image.openai-model:gpt-image-1}") String openAiImageModel) {
        this.settings = settings;
        this.protector = protector;
        this.client = builder.build();
        this.mapper = mapper;
        this.geminiUrl = geminiUrl;
        this.geminiKey = geminiKey;
        this.geminiImageModel = geminiImageModel;
        this.openAiImageUrl = openAiImageUrl;
        this.openAiImageModel = openAiImageModel;
    }

    @Override
    public Optional<GeneratedImage> generate(String prompt) {
        if (prompt == null || prompt.isBlank()) return Optional.empty();
        var configured = settings.findAll().stream().findFirst().orElse(null);
        String provider = configured == null || configured.provider == null ? "GEMINI" : configured.provider;
        try {
            if ("GEMINI".equals(provider)) {
                String key = configured == null || configured.apiKeyEncrypted == null || configured.apiKeyEncrypted.isBlank()
                        ? geminiKey : protector.decrypt(configured.apiKeyEncrypted);
                return gemini(prompt, key);
            }
            if ("OPENAI".equals(provider) && configured.apiKeyEncrypted != null && !configured.apiKeyEncrypted.isBlank())
                return openAi(prompt, protector.decrypt(configured.apiKeyEncrypted));
            return Optional.empty();
        } catch (HttpClientErrorException e) {
            throw new ProviderException(e.getStatusCode().value() == 400 ? "AI_IMAGE_MODEL_INVALID" : "Image provider rejected request", false, e);
        } catch (ResourceAccessException e) {
            throw new ProviderException("Image provider timeout or unavailable", true, e);
        } catch (ProviderException e) {
            throw e;
        } catch (Exception e) {
            throw new ProviderException("Malformed image provider response", false, e);
        }
    }

    private Optional<GeneratedImage> gemini(String prompt, String key) throws java.io.IOException {
        if (key == null || key.isBlank()) throw new ProviderException("AI provider credential is not configured", false, null);
        String url = geminiUrl.replaceFirst("(?<=/models/)[^:]+", Matcher.quoteReplacement(geminiImageModel.trim()));
        Map<String, Object> body = Map.of(
                "contents", List.of(Map.of("parts", List.of(Map.of("text", prompt)))),
                "generationConfig", Map.of("responseModalities", List.of("TEXT", "IMAGE")));
        JsonNode root = mapper.readTree(client.post().uri(url + key).body(body).retrieve().body(String.class));
        for (JsonNode part : root.at("/candidates/0/content/parts")) {
            JsonNode data = part.has("inlineData") ? part.get("inlineData") : part.get("inline_data");
            if (data == null) continue;
            return Optional.of(normalized(Base64.getDecoder().decode(data.get("data").asText())));
        }
        throw new ProviderException("Image provider returned no image", false, null);
    }

    private Optional<GeneratedImage> openAi(String prompt, String key) throws java.io.IOException {
        Map<String, Object> body = new HashMap<>(Map.of("model", openAiImageModel, "prompt", prompt, "n", 1, "size", "1024x1024"));
        if (openAiImageModel.startsWith("dall-e")) body.put("response_format", "b64_json");
        JsonNode root = mapper.readTree(client.post().uri(openAiImageUrl).header("Authorization", "Bearer " + key)
                .body(body).retrieve().body(String.class));
        JsonNode b64 = root.at("/data/0/b64_json");
        if (!b64.isTextual()) throw new ProviderException("Image provider returned no image", false, null);
        return Optional.of(normalized(Base64.getDecoder().decode(b64.asText())));
    }

    /** Scales to at most 1024px and re-encodes, keeping uploads well under the 5 MB image limit. */
    private static GeneratedImage normalized(byte[] bytes) throws java.io.IOException {
        var image = ImageCodec.decode(bytes);
        if (image == null) throw new ProviderException("Image provider returned an unreadable image", false, null);
        var encoded = ImageCodec.encode(image);
        return new GeneratedImage(encoded.bytes(), encoded.mimeType());
    }
}
