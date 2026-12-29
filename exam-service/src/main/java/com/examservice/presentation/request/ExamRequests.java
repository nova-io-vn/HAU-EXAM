package com.examservice.presentation.request;

import com.examservice.domain.model.Difficulty;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import java.util.List;
import java.util.UUID;

public final class ExamRequests {
    private ExamRequests() { }

    public record MatrixRequest(@NotBlank String name, @NotBlank String facultyId, @NotNull UUID subjectId,
                                @Min(1) int totalQuestions, @NotEmpty @Valid List<RuleRequest> rules) { }
    public record RuleRequest(@NotNull UUID chapterId, UUID topicId, UUID knowledgeItemId,
                              @NotNull Difficulty difficulty, @Min(0) int questionCount) { }
    public record TemplateRequest(@NotBlank String name, @NotNull UUID matrixId, String header,
                                  String instructions) { }
    public record UpdateExamRequest(@NotBlank @Size(max = 255) String name,
                                    @Min(1) @Max(600) int durationMinutes) { }
    public record ReplaceQuestionRequest(UUID questionId) { }

    public record GenerateRequest(@NotBlank String name, @NotBlank @Size(max = 50) String examCode,
                                  @Min(1) @Max(600) int durationMinutes, @NotNull UUID matrixId,
                                  UUID templateId, @Min(1) Integer startCode, @Min(1) Integer endCode,
                                  Boolean shuffleQuestions, Boolean shuffleAnswers,
                                  Boolean allowQuestionReplacement) {
        public GenerateRequest {
            shuffleQuestions = Boolean.TRUE.equals(shuffleQuestions);
            shuffleAnswers = Boolean.TRUE.equals(shuffleAnswers);
            allowQuestionReplacement = Boolean.TRUE.equals(allowQuestionReplacement);
        }

        public int resolvedStartCode() { return startCode == null ? 1 : startCode; }
        public int resolvedEndCode() { return endCode == null ? resolvedStartCode() : endCode; }
    }
}
