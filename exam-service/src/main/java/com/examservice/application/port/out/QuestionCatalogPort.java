package com.examservice.application.port.out;

import com.examservice.domain.model.Difficulty;
import java.util.List;
import java.util.UUID;

public interface QuestionCatalogPort {
    List<QuestionCandidate> approvedQuestions(String facultyId, UUID subjectId, UUID chapterId, UUID topicId,
                                              UUID knowledgeItemId, Difficulty difficulty, String bearerToken);

    default QuestionDetails question(UUID id, String bearerToken) {
        throw new UnsupportedOperationException("Question details are not available");
    }

    record QuestionCandidate(UUID id, String facultyId, UUID subjectId, UUID chapterId, UUID topicId,
                             UUID knowledgeItemId, Difficulty difficulty, String status) { }

    record QuestionDetails(UUID id, String type, String content, List<Option> options, String imageUrl) {
        public QuestionDetails {
            options = List.copyOf(options == null ? List.of() : options);
            imageUrl = imageUrl == null || imageUrl.isBlank() ? null : imageUrl.trim();
        }

        public QuestionDetails(UUID id, String type, String content, List<Option> options) {
            this(id, type, content, options, null);
        }

        public boolean answerShuffleAllowed() {
            return "SINGLE_CHOICE".equals(type) || "MULTIPLE_CHOICE".equals(type);
        }
    }

    record Option(UUID id, String label, String content, boolean correct, int sortOrder, String imageUrl) {
        public Option {
            imageUrl = imageUrl == null || imageUrl.isBlank() ? null : imageUrl.trim();
        }

        public Option(UUID id, String label, String content, boolean correct, int sortOrder) {
            this(id, label, content, correct, sortOrder, null);
        }
    }
}
