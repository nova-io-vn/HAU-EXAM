package com.aiservice.application;

import com.aiservice.application.service.EvidenceContract;
import com.aiservice.domain.exception.InvalidAiOutputException;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.ObjectMapper;
import static org.junit.jupiter.api.Assertions.*;

class EvidenceContractTest {
    final ObjectMapper mapper = new ObjectMapper();
    final String context = "[SOURCE_CHUNK_1 score=0.8000]\nSupervised learning uses labeled training examples.";
    String item(String quote) {
        return """
          [{"evidenceQuote":"%s","options":[
          {"label":"A","content":"Supervised"},{"label":"B","content":"Unsupervised"},
          {"label":"C","content":"Reinforcement"},{"label":"D","content":"Clustering"}],
          "optionRationales":[{"label":"A","reason":"Uses labels"},
          {"label":"B","reason":"Does not require labels"},
          {"label":"C","reason":"Uses rewards"},{"label":"D","reason":"Groups observations"}]}]
          """.formatted(quote);
    }
    @Test void acceptsLocatedQuoteAndCompleteOptionExplanations() {
        assertDoesNotThrow(() -> EvidenceContract.validate(item("Supervised learning uses labeled training examples."), context, mapper));
    }
    @Test void rejectsInventedEvidence() {
        assertThrows(InvalidAiOutputException.class, () -> EvidenceContract.validate(item("Invented learning uses all possible labels."), context, mapper));
    }
    @Test void rejectsDuplicateOptions() {
        assertThrows(InvalidAiOutputException.class, () -> EvidenceContract.validate(item("Supervised learning uses labeled training examples.")
                .replace("Unsupervised", "Supervised"), context, mapper));
    }
    @Test void rejectsMissingRationale() {
        assertThrows(InvalidAiOutputException.class, () -> EvidenceContract.validate(item("Supervised learning uses labeled training examples.")
                .replace("Uses labels", ""), context, mapper));
    }
    @Test void labelsAreNotAcceptedAsEvidence() {
        assertThrows(InvalidAiOutputException.class, () -> EvidenceContract.validate(item("SOURCE_CHUNK_1 score=0.8000"), context, mapper));
    }
}
