package com.aiservice.application;

import com.aiservice.application.service.EvidenceProbe;
import com.aiservice.application.port.out.AiProvider;
import com.aiservice.domain.exception.InvalidAiOutputException;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.ObjectMapper;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;
import static org.mockito.ArgumentMatchers.*;

class EvidenceProbeTest {
    final ObjectMapper mapper = new ObjectMapper();
    final String item = """
      [{"question":"Which method uses labels?","correctAnswer":"A",
        "evidenceQuote":"SECRET_QUOTE","explanation":"SECRET_EXPLANATION",
        "options":[{"label":"A","content":"Supervised"},{"label":"B","content":"Clustering"},
        {"label":"C","content":"Reinforcement"},{"label":"D","content":"Unsupervised"}]}]
      """;
    @Test void hidesKeyAndRationaleAndMapsRotatedAnswerToOriginalContent() {
        AiProvider provider = mock(AiProvider.class);
        when(provider.analyze(anyString(), anyString())).thenAnswer(call -> {
            String request = call.getArgument(1);
            assertFalse(request.contains("SECRET_"));
            assertFalse(request.contains("correctAnswer"));
            var options = mapper.readTree(request).path("options");
            String answer = "ABSTAIN";
            if (!((String) call.getArgument(0)).isBlank()) {
                for (var option : options) if (option.path("content").asText().equals("Supervised")) answer = option.path("label").asText();
            }
            return "{\"answer\":\"" + answer + "\"}";
        });
        var result = mapper.readTree(EvidenceProbe.audit(item, "source", provider, mapper)).get(0).path("evidenceAudit");
        assertTrue(result.path("stableUnderRotation").asBoolean());
        assertTrue(result.path("matchesKeyWithEvidence").asBoolean());
        assertFalse(result.path("matchesKeyWithoutEvidence").asBoolean());
        verify(provider, times(3)).analyze(anyString(), anyString());
    }
    @Test void rejectsMalformedSolverResponseInsteadOfReportingSuccess() {
        AiProvider provider = mock(AiProvider.class);
        when(provider.analyze(anyString(), anyString())).thenReturn("{\"answer\":\"E\"}");
        assertThrows(InvalidAiOutputException.class, () -> EvidenceProbe.audit(item, "source", provider, mapper));
    }
}
