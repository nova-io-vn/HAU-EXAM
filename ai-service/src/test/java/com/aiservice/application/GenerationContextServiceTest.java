package com.aiservice.application;

import static org.junit.jupiter.api.Assertions.*;

import com.aiservice.application.service.GenerationContextService;
import com.aiservice.domain.model.GenerationContextMode;
import java.time.Instant;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.ObjectMapper;

class GenerationContextServiceTest {
    @Test
    void bm25RanksRelevantPassageBeforeUnrelatedPassage() {
        String document = "concrete beam column ".repeat(40) + "\n" + "neural gradient training ".repeat(40);
        var prepared = service.prepare(UUID.randomUUID(), document,
                "{\"contextMode\":\"BM25_RAG\",\"retrievalQuery\":\"neural gradient\",\"chunkSize\":100,\"chunkOverlap\":0,\"retrievalTopK\":1}",
                "GEMINI", "model-a", Instant.EPOCH);
        assertEquals("BM25_K1_1_2_B_0_75_V1", prepared.trace().retrievalMethod());
        assertTrue(prepared.sourceText().contains("neural"));
        assertEquals(1, prepared.trace().retrievedChunkCount());
    }
    private final GenerationContextService service = new GenerationContextService(new ObjectMapper());

    @Test
    void defaultsToFullDocumentForExistingGenerationRequests() {
        var prepared = service.prepare(UUID.randomUUID(), "Nội dung học liệu", "{}",
                "GEMINI", "model-a", Instant.EPOCH);
        assertEquals("Nội dung học liệu", prepared.sourceText());
        assertEquals(GenerationContextMode.FULL_DOCUMENT, prepared.trace().contextMode());
        assertEquals("GEMINI", prepared.trace().provider());
    }

    @Test
    void ragSelectsTopChunksAndRecordsReproducibleMetadata() {
        String source = "trí tuệ nhân tạo học máy dữ liệu ".repeat(160)
                + "kiến trúc công trình vật liệu xây dựng ".repeat(160);
        String request = "{\"contextMode\":\"RAG\",\"retrievalQuery\":\"học máy và dữ liệu\","
                + "\"chunkSize\":100,\"chunkOverlap\":20,\"retrievalTopK\":2}";
        var prepared = service.prepare(UUID.randomUUID(), source, request,
                "GEMINI", "model-a", Instant.EPOCH);
        assertEquals(GenerationContextMode.RAG, prepared.trace().contextMode());
        assertEquals(2, prepared.trace().retrievedChunkCount());
        assertTrue(prepared.trace().totalChunks() > 2);
        assertTrue(prepared.sourceText().contains("SOURCE_CHUNK_"));
        assertEquals("LOCAL_HASH_COSINE_V1", prepared.trace().retrievalMethod());
    }

    @Test
    void ragRejectsMissingRetrievalIntent() {
        assertThrows(IllegalArgumentException.class, () -> service.prepare(UUID.randomUUID(),
                "Tài liệu", "{\"contextMode\":\"RAG\"}", "GEMINI", "model-a", Instant.EPOCH));
    }

    @Test
    void noContextDoesNotLeakDocumentIntoBaseline() {
        var prepared = service.prepare(UUID.randomUUID(), "Nội dung bí mật",
                "{\"contextMode\":\"NO_CONTEXT\"}", "GEMINI", "model-a", Instant.EPOCH);
        assertEquals("", prepared.sourceText());
        assertEquals(0, prepared.trace().contextCharacters());
    }
}
