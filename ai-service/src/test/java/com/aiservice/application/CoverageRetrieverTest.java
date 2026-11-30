package com.aiservice.application;

import com.aiservice.application.service.CoverageRetriever;
import java.util.List;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class CoverageRetrieverTest {
    @Test void selectsBothFacetsInsteadOfDuplicatePassages() {
        var hits = CoverageRetriever.select(List.of("neural network gradient descent", "neural network gradient descent",
                "decision tree entropy information gain", "concrete beam column"),
                "neural network; decision tree", 2);
        assertEquals(List.of(0, 2), hits.stream().map(CoverageRetriever.Hit::index).toList());
    }
    @Test void abstainsWhenNoFeatureOverlaps() {
        assertTrue(CoverageRetriever.select(List.of("concrete beam column"), "neural network", 3).isEmpty());
    }
    @Test void normalizesVietnameseUnicodeAndKeepsAccents() {
        String composed = "học máy";
        String decomposed = java.text.Normalizer.normalize(composed, java.text.Normalizer.Form.NFD);
        var hits = CoverageRetriever.select(List.of(decomposed, "hoc may"), composed, 1);
        assertEquals(0, hits.getFirst().index());
    }
    @Test void doesNotFillDepthWithDuplicates() {
        assertEquals(1, CoverageRetriever.select(List.of("neural network", "neural network"), "neural network", 2).size());
    }
}
