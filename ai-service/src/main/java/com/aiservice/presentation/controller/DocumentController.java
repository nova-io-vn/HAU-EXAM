package com.aiservice.presentation.controller;

import com.aiservice.application.service.DocumentService;
import com.aiservice.presentation.response.*;
import com.aiservice.presentation.response.AiResponses.DocumentView;

import java.io.IOException;
import java.util.UUID;

import org.springframework.http.*;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/v1/documents")
@org.springframework.security.access.prepost.PreAuthorize("hasRole('USER')")
public class DocumentController {
    private final DocumentService service;

    private final java.util.List<com.aiservice.application.port.out.DocumentTextExtractor> extractors;

    public DocumentController(DocumentService s, java.util.List<com.aiservice.application.port.out.DocumentTextExtractor> extractors) {
        this.extractors = extractors;
        service = s;
    }

    @GetMapping("/{id}/preview")
    public ResponseEntity<byte[]> preview(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt) throws IOException {
        var doc = service.get(id, UUID.fromString(jwt.getSubject()));
        var response = ResponseEntity.ok().cacheControl(CacheControl.noStore())
                .header("X-Content-Type-Options", "nosniff");
        try (var input = service.open(doc)) {
            if ("application/pdf".equals(doc.contentType())) {
                return response.contentType(MediaType.APPLICATION_PDF).body(input.readAllBytes());
            }
            var extractor = extractors.stream().filter(x -> x.supports(doc.originalName(), doc.contentType()))
                    .findFirst().orElseThrow(() -> new IllegalArgumentException("Unsupported document"));
            String text = extractor.extract(doc.originalName(), doc.contentType(), input);
            if (text.length() > 100000) text = text.substring(0, 100000) + "\n… (hết phần xem trước)";
            return response.contentType(MediaType.parseMediaType("text/plain;charset=UTF-8"))
                    .body(text.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        }
    }

    @PostMapping(consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @ResponseStatus(HttpStatus.CREATED)
    public ApiResponse<DocumentView> upload(@AuthenticationPrincipal Jwt jwt, @RequestPart("file") MultipartFile file) throws IOException {
        return ApiResponse.ok(DocumentView.from(service.upload(UUID.fromString(jwt.getSubject()), file.getOriginalFilename(), file.getContentType(), file.getSize(), file.getInputStream())));
    }

    @GetMapping("/{id}")
    public ApiResponse<DocumentView> get(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt) {
        return ApiResponse.ok(DocumentView.from(service.get(id, UUID.fromString(jwt.getSubject()))));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt) {
        service.delete(id, UUID.fromString(jwt.getSubject()));
        return ResponseEntity.noContent().build();
    }
}
