package com.aiservice.infrastructure.external;
import com.aiservice.application.port.out.AiProvider; import com.aiservice.domain.exception.ProviderException; import com.aiservice.infrastructure.persistence.repository.AiSettingsRepository; import com.aiservice.infrastructure.security.AiSecretProtector; import java.util.*; import org.springframework.context.annotation.Primary; import org.springframework.core.env.Environment; import org.springframework.stereotype.Component; import org.springframework.web.client.*; import tools.jackson.databind.*;
import com.aiservice.application.service.KutePersona;
import com.aiservice.domain.model.SourceImage;
@Component @Primary public class RuntimeAiProviderResolver implements AiProvider { private final AiSettingsRepository settings; private final AiSecretProtector protector; private final GeminiAdapter fallback; private final RestClient.Builder builder; private final ObjectMapper mapper; private final Environment env; public RuntimeAiProviderResolver(AiSettingsRepository s,AiSecretProtector p,GeminiAdapter f,RestClient.Builder b,ObjectMapper m,Environment e){settings=s;protector=p;fallback=f;builder=b;mapper=m;env=e;}
 public String generateQuestions(String source,String request){return call(source,request,"generation");}
 @Override public String generateQuestions(String source,String request,List<SourceImage> images){return call(source,request,"generation",images);}
 /** Gemini and OpenAI chat models read images; Mistral is used text-only here. */
 @Override public boolean supportsVision(){var configured=settings.findAll().stream().findFirst().orElse(null);return configured==null||configured.provider==null||"GEMINI".equals(configured.provider)||"OPENAI".equals(configured.provider);}
 public String analyze(String source,String request){return call(source,request,"analysis");} public String chat(String source,String request){return call(source,request,"chat");} public String systemHelp(String source,String request){return call(source,request,"system-help");}

 private static final String QUESTION_OUTPUT = """
         Generate the requested count of multiple-choice questions as a single JSON object with a "questions" array.
         Each item must contain "question", "options", "correctAnswer", "difficulty", and "explanation".
         Output four options, each as {"label":"A","content":"..."} using distinct labels A, B, C and D.
         Use one of those labels for correctAnswer and use EASY, MEDIUM or HARD for difficulty.
         Use the requested language for the question, options and explanation. Include additional evidence or image fields when the request asks for them.
         Return only the JSON object.
         """;
 public void testConnection(){call("", "{\"message\":\"health check\"}", "system-help");}
    private String call(String source, String request, String purpose) {
        return call(source, request, purpose, List.of());
    }

    private String call(String source, String request, String purpose, List<SourceImage> images) {
        List<SourceImage> pictures = images == null ? List.of() : images;
        var configured = settings.findAll().stream().findFirst().orElse(null);
        if (configured == null || configured.provider == null)
            return pictures.isEmpty() ? environmentFallback(source, request, purpose) : fallback.generateQuestions(source, request, pictures);
        boolean systemHelp = "system-help".equals(purpose);
        boolean generation = "generation".equals(purpose);

        if ("GEMINI".equals(configured.provider)) {
            String key = configured.apiKeyEncrypted == null || configured.apiKeyEncrypted.isBlank()
                    ? env.getProperty("ai.provider.api-key", "") : protector.decrypt(configured.apiKeyEncrypted);
            if (key == null || key.isBlank()) throw new ProviderException("AI provider credential is not configured", false, null);
            return switch (purpose) {
                case "system-help" -> fallback.systemHelp(source, request, key, configured.model, personaPrompt(configured));
                case "analysis" -> fallback.analyze(source, request, key, configured.model);
                case "chat" -> fallback.chat(source, request, key, configured.model);
                default -> pictures.isEmpty() ? fallback.generateQuestions(source, request, key, configured.model)
                        : fallback.generateQuestions(source, request, key, configured.model, pictures);
            };
        }

        if (!Set.of("OPENAI", "MISTRAL").contains(configured.provider))
            throw new ProviderException("Unsupported AI provider", false, null);
        if (configured.apiKeyEncrypted == null || configured.apiKeyEncrypted.isBlank())
            throw new ProviderException("AI provider credential is not configured", false, null);

        String key = protector.decrypt(configured.apiKeyEncrypted);
        boolean openAi = "OPENAI".equals(configured.provider);
        String endpoint = openAi
                ? env.getProperty("ai.provider.openai-url", "https://api.openai.com/v1/chat/completions")
                : env.getProperty("ai.provider.mistral-url", "https://api.mistral.ai/v1/chat/completions");
        String instructions = systemHelp ? personaPrompt(configured) + KutePersona.RESPONSE_FORMAT
                : generation ? QUESTION_OUTPUT : "You are the HAU EXAM AI assistant. Return only valid JSON when requested.\n";
        String context = "CONTEXT:\n" + source + "\nREQUEST:\n" + request;
        Object userContent = instructions + context;
        if (openAi && !pictures.isEmpty()) {
            // OpenAI vision: text followed by labelled data-URL images.
            List<Map<String, Object>> parts = new ArrayList<>();
            parts.add(Map.of("type", "text", "text", instructions + context));
            for (SourceImage image : pictures) {
                parts.add(Map.of("type", "text", "text", image.ref() + (image.page() == null ? "" : " (page " + image.page() + ")") + ":"));
                parts.add(Map.of("type", "image_url", "image_url", Map.of("url", "data:" + image.mimeType() + ";base64,"
                        + Base64.getEncoder().encodeToString(image.bytes()))));
            }
            userContent = parts;
        }
        var messages = systemHelp
                ? List.of(Map.of("role", "system", "content", instructions), Map.of("role", "user", "content", context))
                : List.of(Map.<String, Object>of("role", "user", "content", userContent));
        Map<String, Object> body = new HashMap<>(Map.of(
                "model", configured.model, "messages", messages, "temperature", 0.2));
        if (openAi && (generation || systemHelp)) body.put("response_format", Map.of("type", "json_object"));

        try {
            String raw = builder.build().post().uri(endpoint).header("Authorization", "Bearer " + key)
                    .body(body).retrieve().body(String.class);
            JsonNode text = mapper.readTree(raw).at("/choices/0/message/content");
            if (!text.isTextual()) throw new ProviderException("Provider returned no text", false, null);
            return stripFence(text.asText());
        } catch (HttpClientErrorException e) {
            throw new ProviderException(e.getStatusCode().value() == 401 ? "Invalid AI provider key" : "Provider rejected request",
                    e.getStatusCode().is5xxServerError(), e);
        } catch (ResourceAccessException e) {
            throw new ProviderException("Provider timeout or unavailable", true, e);
        } catch (ProviderException e) {
            throw e;
        } catch (Exception e) {
            throw new ProviderException("Malformed provider response", false, e);
        }
    }
 private String personaPrompt(com.aiservice.infrastructure.persistence.entity.AiSettingsEntity c){String style=switch(c.persona==null?"FRIENDLY":c.persona){case "FORMAL"->"Use a formal, precise academic tone.";case "CONCISE"->"Be extremely concise and action oriented.";case "CUSTOM"->c.personaInstructions==null?"":c.personaInstructions;default->"Be warm, friendly, patient and concise.";};return KutePersona.SYSTEM_PROMPT+"\nSelected persona instructions: "+style+"\n";}
 private String environmentFallback(String source,String request,String purpose){return purpose.equals("system-help")?fallback.systemHelp(source,request):purpose.equals("analysis")?fallback.analyze(source,request):purpose.equals("chat")?fallback.chat(source,request):fallback.generateQuestions(source,request);}
 private String stripFence(String value){String text=value==null?"":value.trim();if(text.startsWith("```")){int first=text.indexOf('\n'),last=text.lastIndexOf("```");if(first>=0&&last>first)return text.substring(first+1,last).trim();}return text;}
}
