package com.examservice.infrastructure.external;

import com.examservice.application.port.out.ExportMetadataPort;
import com.examservice.domain.exception.UpstreamServiceException;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.cloud.client.loadbalancer.LoadBalanced;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.util.UriComponentsBuilder;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@Component
public class ExportMetadataAdapter implements ExportMetadataPort {
    private static final int FACULTY_PAGE_SIZE = 100;
    private static final int MAX_FACULTY_PAGES = 50;
    private final RestClient client;
    private final ObjectMapper mapper;
    private final String users;
    private final String questions;

    public ExportMetadataAdapter(@LoadBalanced RestClient.Builder builder, ObjectMapper mapper,
                                 @Value("${exam.user-service-url:http://user-service}") String users,
                                 @Value("${exam.question-service-url}") String questions) {
        this.client = builder.build();
        this.mapper = mapper;
        this.users = users;
        this.questions = questions;
    }

    /** Resolves the faculty display name, walking every page of the public faculty list. */
    @Override
    public String facultyName(String code) {
        if (code == null || code.isBlank()) return code;
        try {
            for (int page = 0; page < MAX_FACULTY_PAGES; page++) {
                String uri = UriComponentsBuilder.fromUriString(users + "/api/v1/public/faculties")
                        .queryParam("page", page).queryParam("size", FACULTY_PAGE_SIZE).toUriString();
                JsonNode data = data(client.get().uri(uri).retrieve().body(String.class));
                JsonNode values = data.path("content").isArray() ? data.path("content") : data.path("items");
                if (!values.isArray() || values.isEmpty()) return code;
                for (JsonNode faculty : values)
                    if (code.equalsIgnoreCase(faculty.path("code").asText())) return faculty.path("name").asText(code);
                int totalPages = data.path("totalPages").asInt(1);
                if (page + 1 >= totalPages) return code;
            }
            return code;
        } catch (UpstreamServiceException exception) {
            throw exception;
        } catch (Exception exception) {
            throw new UpstreamServiceException("Unable to resolve faculty metadata");
        }
    }

    @Override
    public Subject subject(UUID id, String token) {
        try {
            JsonNode data = data(client.get().uri(questions + "/api/v1/subjects")
                    .headers(headers -> headers.setBearerAuth(token)).retrieve().body(String.class));
            if (data.isArray())
                for (JsonNode subject : data)
                    if (id.toString().equals(subject.path("id").asText()))
                        return new Subject(subject.path("code").asText("SUBJECT"), subject.path("name").asText(id.toString()));
            return new Subject("SUBJECT", id.toString());
        } catch (UpstreamServiceException exception) {
            throw exception;
        } catch (Exception exception) {
            throw new UpstreamServiceException("Unable to resolve subject metadata");
        }
    }

    private JsonNode data(String raw) {
        JsonNode data = mapper.readTree(raw).path("data");
        if (data.isMissingNode() || data.isNull()) throw new UpstreamServiceException("Invalid metadata response");
        return data;
    }
}
