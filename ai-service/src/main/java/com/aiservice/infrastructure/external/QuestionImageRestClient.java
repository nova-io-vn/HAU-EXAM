package com.aiservice.infrastructure.external;

import com.aiservice.application.port.out.QuestionImageStoragePort;
import com.aiservice.domain.exception.ProviderException;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.*;
import org.springframework.stereotype.Component;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.web.client.RestClient;
import tools.jackson.databind.ObjectMapper;

/** Uploads AI question illustrations to Question Service, which stores them (Cloudinary) and owns them. */
@Component
public class QuestionImageRestClient implements QuestionImageStoragePort {
    private final RestClient client;
    private final ObjectMapper mapper;
    private final String baseUrl, token;

    public QuestionImageRestClient(RestClient.Builder builder, ObjectMapper mapper,
                                   @Value("${question.service.url:http://question-service:8083}") String baseUrl,
                                   @Value("${ai.internal.service-token:${INTERNAL_SERVICE_TOKEN:dev-internal-token}}") String token) {
        this.client = builder.build();
        this.mapper = mapper;
        this.baseUrl = baseUrl;
        this.token = token;
    }

    @Override
    public StoredQuestionImage upload(byte[] bytes, String mimeType, String filename) {
        var file = new HttpEntity<>(new ByteArrayResource(bytes) {
            @Override public String getFilename() { return filename; }
        }, headers(mimeType));
        var form = new LinkedMultiValueMap<String, Object>();
        form.add("file", file);
        try {
            String body = client.post().uri(baseUrl + "/api/v1/internal/questions/images")
                    .header("X-Internal-Service-Token", token)
                    .contentType(MediaType.MULTIPART_FORM_DATA).body(form).retrieve().body(String.class);
            var data = mapper.readTree(body).path("data");
            String url = data.path("secureUrl").asText(data.path("url").asText(""));
            String key = data.path("publicId").asText("");
            if (url.isBlank() || key.isBlank()) throw new ProviderException("Image storage returned no URL", false, null);
            return new StoredQuestionImage(url, key);
        } catch (ProviderException e) {
            throw e;
        } catch (Exception e) {
            throw new ProviderException("Cannot store question image", false, e);
        }
    }

    private static HttpHeaders headers(String mimeType) {
        var h = new HttpHeaders();
        h.setContentType(MediaType.parseMediaType(mimeType));
        return h;
    }
}
