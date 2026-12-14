package com.questionservice.presentation.controller;

import com.questionservice.application.model.ImageUploadCommand;
import com.questionservice.application.service.ImageStorageService;
import com.questionservice.infrastructure.security.InternalServiceTokenVerifier;
import com.questionservice.presentation.response.ApiResponse;
import com.questionservice.presentation.response.ImageUploadResponse;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

/**
 * Service-to-service upload used by AI Service to store illustrations of AI-generated questions.
 * Question Service stays the only owner of question images; the same type/signature/size checks apply.
 */
@RestController
@RequestMapping("/api/v1/internal/questions")
public class InternalQuestionImageController {
    private final ImageStorageService imageStorage;
    private final InternalServiceTokenVerifier internalTokens;

    public InternalQuestionImageController(ImageStorageService imageStorage, InternalServiceTokenVerifier internalTokens) {
        this.imageStorage = imageStorage;
        this.internalTokens = internalTokens;
    }

    @PostMapping(value = "/images", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ApiResponse<ImageUploadResponse> upload(@RequestHeader(value = "X-Internal-Service-Token", required = false) String token,
                                                   @RequestPart("file") MultipartFile file) throws java.io.IOException {
        if (!internalTokens.matches(token)) throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid service token");
        var image = imageStorage.upload(new ImageUploadCommand(file.getBytes(), file.getOriginalFilename(), file.getContentType(), file.getSize()), "hau-exam/ai-questions");
        return ApiResponse.ok(ImageUploadResponse.from(image));
    }
}
