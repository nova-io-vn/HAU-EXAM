package com.questionservice.presentation.controller;

import com.questionservice.application.model.*;
import com.questionservice.application.service.QuestionService;
import com.questionservice.domain.model.*;
import com.questionservice.presentation.request.*;
import com.questionservice.presentation.response.*;
import com.questionservice.presentation.support.ActorResolver;
import jakarta.validation.Valid;

import java.util.*;

import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;
import org.springframework.http.MediaType;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/v1/questions")
public class QuestionController {
    private static final String QUESTION_ID = "/{id:[0-9a-fA-F-]{36}}";
    private final QuestionService service;
    private final ActorResolver actors;
    private final com.questionservice.application.service.ImageStorageService imageStorage;

    public QuestionController(QuestionService s, ActorResolver a, com.questionservice.application.service.ImageStorageService imageStorage) {
        service = s;
        actors = a;
        this.imageStorage = imageStorage;
    }

    @PostMapping(value = "/images", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @PreAuthorize("hasAnyRole('USER','SUBJECT_ADMIN')")
    public ApiResponse<ImageUploadResponse> uploadImage(@RequestPart("file") MultipartFile file, @RequestParam(defaultValue = "question") String kind) throws java.io.IOException {
        String folder = "option".equalsIgnoreCase(kind) ? "hau-exam/options" : "hau-exam/questions";
        var image = imageStorage.upload(new com.questionservice.application.model.ImageUploadCommand(file.getBytes(), file.getOriginalFilename(), file.getContentType(), file.getSize()), folder);
        return ApiResponse.ok(ImageUploadResponse.from(image));
    }

    @PostMapping
    @PreAuthorize("hasRole('USER')")
    public ApiResponse<QuestionResponse> create(@AuthenticationPrincipal Jwt jwt, @Valid @RequestBody QuestionRequest r) {
        return ApiResponse.ok(QuestionResponse.from(service.create(actors.from(jwt), input(r))));
    }

    @PutMapping("/{id}")
    @PreAuthorize("hasRole('USER')")
    public ApiResponse<QuestionResponse> update(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt, @Valid @RequestBody QuestionRequest r) {
        return ApiResponse.ok(QuestionResponse.from(service.update(id, actors.from(jwt), input(r))));
    }

    @DeleteMapping("/{id}")
    @PreAuthorize("hasRole('USER')")
    public ApiResponse<Void> delete(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt) {
        service.delete(id, actors.from(jwt));
        return ApiResponse.ok(null);
    }

    @GetMapping("/{id}")
    public ApiResponse<QuestionResponse> get(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt) {
        return ApiResponse.ok(QuestionResponse.from(service.getForActor(id, actors.from(jwt))));
    }

    @GetMapping("/approved")
    @PreAuthorize("hasAnyRole('SUBJECT_ADMIN','USER')")
    public ApiResponse<PageResult<QuestionResponse>> approved(@AuthenticationPrincipal Jwt jwt,
            @RequestParam(required = false) UUID subjectId, @RequestParam(required = false) UUID chapterId,
            @RequestParam(required = false) UUID topicId, @RequestParam(required = false) Difficulty difficulty,
            @RequestParam(required = false) QuestionSource source, @RequestParam(required = false) String keyword,
            @RequestParam(defaultValue = "0") int page, @RequestParam(defaultValue = "20") int size,
            @RequestParam(defaultValue = "createdAt,desc") String sort) {
        var p = service.searchApproved(actors.from(jwt), new QuestionCriteria(null, subjectId, chapterId, topicId,
                difficulty, QuestionStatus.APPROVED, source, null, keyword, page, size, sort));
        return ApiResponse.ok(new PageResult<>(p.items().stream().map(QuestionResponse::from).toList(), p.page(), p.size(), p.totalElements(), p.totalPages()));
    }

    @GetMapping
    public ApiResponse<PageResult<QuestionResponse>> search(@AuthenticationPrincipal Jwt jwt, @RequestParam(required = false) String facultyId, @RequestParam(required = false) UUID subjectId, @RequestParam(required = false) UUID chapterId, @RequestParam(required = false) UUID topicId, @RequestParam(required = false) Difficulty difficulty, @RequestParam(required = false) QuestionStatus status, @RequestParam(required = false) QuestionSource source, @RequestParam(required = false) UUID createdBy, @RequestParam(required = false) String keyword, @RequestParam(defaultValue = "0") int page, @RequestParam(defaultValue = "20") int size, @RequestParam(defaultValue = "createdAt,desc") String sort) {
        var p = service.search(actors.from(jwt), new QuestionCriteria(facultyId, subjectId, chapterId, topicId, difficulty, status, source, createdBy, keyword, page, size, sort));
        return ApiResponse.ok(new PageResult<>(p.items().stream().map(QuestionResponse::from).toList(), p.page(), p.size(), p.totalElements(), p.totalPages()));
    }

    @GetMapping("/statistics")
    public ApiResponse<QuestionStatistics> statistics(@AuthenticationPrincipal Jwt jwt) {
        return ApiResponse.ok(service.statistics(actors.from(jwt)));
    }

    @PostMapping(QUESTION_ID + "/submit")
    @PreAuthorize("hasRole('USER')")
    public ApiResponse<QuestionResponse> submit(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt, @RequestHeader(value = "X-Correlation-Id", required = false) UUID c) {
        return ApiResponse.ok(QuestionResponse.from(service.submit(id, actors.from(jwt), c)));
    }

    @PostMapping(QUESTION_ID + "/approve")
    @PreAuthorize("hasRole('SUBJECT_ADMIN')")
    public ApiResponse<QuestionResponse> approve(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt, @RequestHeader(value = "X-Correlation-Id", required = false) UUID c, @RequestBody(required = false) ReviewRequest r) {
        return ApiResponse.ok(QuestionResponse.from(service.approve(id, actors.from(jwt), r == null ? null : r.reason(), c)));
    }

    @PostMapping(QUESTION_ID + "/reject")
    @PreAuthorize("hasRole('SUBJECT_ADMIN')")
    public ApiResponse<QuestionResponse> reject(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt, @RequestHeader(value = "X-Correlation-Id", required = false) UUID c, @Valid @RequestBody ReviewRequest r) {
        return ApiResponse.ok(QuestionResponse.from(service.reject(id, actors.from(jwt), r.reason(), c)));
    }

    @PostMapping(QUESTION_ID + "/request-revision")
    @PreAuthorize("hasRole('SUBJECT_ADMIN')")
    public ApiResponse<QuestionResponse> revision(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt, @RequestHeader(value = "X-Correlation-Id", required = false) UUID c, @Valid @RequestBody ReviewRequest r) {
        return ApiResponse.ok(QuestionResponse.from(service.requestRevision(id, actors.from(jwt), r.reason(), c)));
    }

    @PostMapping("/{id}/archive")
    @PreAuthorize("hasAnyRole('USER','SUBJECT_ADMIN')")
    public ApiResponse<QuestionResponse> archive(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt) {
        return ApiResponse.ok(QuestionResponse.from(service.archive(id, actors.from(jwt))));
    }

    @PostMapping("/{id}/restore")
    @PreAuthorize("hasAnyRole('USER','SUBJECT_ADMIN')")
    public ApiResponse<QuestionResponse> restore(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt) {
        return ApiResponse.ok(QuestionResponse.from(service.restore(id, actors.from(jwt))));
    }

    @PostMapping("/bulk/{action}")
    @PreAuthorize("hasAnyRole('USER','SUBJECT_ADMIN')")
    public ApiResponse<java.util.Map<String, Object>> bulk(@PathVariable String action, @AuthenticationPrincipal Jwt jwt, @RequestBody BulkRequest request, @RequestHeader(value = "X-Correlation-Id", required = false) UUID correlationId) {
        Actor actor = actors.from(jwt);
        if (!java.util.Set.of("submit", "approve", "request-revision", "reject").contains(action))
            throw new IllegalArgumentException("Unsupported bulk action");
        var result = service.bulk(action, actor, request.ids(), request.reason(), correlationId);
        return ApiResponse.ok(java.util.Map.of("total", request.ids() == null ? 0 : request.ids().size(), "success", result.success(), "failed", result.errors().size(), "errors", result.errors()));
    }

    public record BulkRequest(java.util.List<UUID> ids, String reason) {}

    private static String safeMessage(RuntimeException ex) {
        String message = ex.getMessage();
        return message == null || message.isBlank() ? "Không thể xử lý câu hỏi" : message;
    }

    private static QuestionInput input(QuestionRequest r) {
        return new QuestionInput(r.facultyId(), r.subjectId(), r.chapterId(), r.topicId(), r.knowledgeItemId(), r.assignmentId(), r.content(), r.imageUrl(), r.storageKey(), r.type(), r.difficulty(), r.options().stream().map(o -> new QuestionOption(null, o.label(), o.content(), o.imageUrl(), o.storageKey(), o.correct(), o.sortOrder())).toList());
    }
}
