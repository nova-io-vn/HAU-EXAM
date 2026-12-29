package com.aiservice.application;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

import com.aiservice.application.port.out.*;
import com.aiservice.application.service.*;
import com.aiservice.domain.exception.ProviderException;
import com.aiservice.domain.model.*;
import java.time.*;
import java.util.*;
import org.junit.jupiter.api.*;
import tools.jackson.databind.ObjectMapper;

class AiJobProcessorTest {
    private final AiJobRepository jobs = mock(AiJobRepository.class);
    private final DocumentRepository docs = mock(DocumentRepository.class);
    private final StoragePort storage = mock(StoragePort.class);
    private final TextExtractor extractor = mock(TextExtractor.class);
    private final AiProvider provider = mock(AiProvider.class);
    private final AiResultRepository results = mock(AiResultRepository.class);
    private final ProcessedEventRepository inbox = mock(ProcessedEventRepository.class);
    private final AiEventPublisher events = mock(AiEventPublisher.class);
    private final GenerationTraceRepository traces = mock(GenerationTraceRepository.class);
    private final AiRuntimeMetadataPort runtime = mock(AiRuntimeMetadataPort.class);
    private final ObjectMapper mapper = new ObjectMapper();
    private final UUID eventId = UUID.randomUUID();
    private AiJob job;
    private AiJobProcessor service;

    @BeforeEach
    void setUp() {
        job = AiJob.pending(UUID.randomUUID(), UUID.randomUUID(), null,
                JobType.QUESTION_GENERATION, "{}", Instant.now());
        when(jobs.lockForWorker(job.id())).thenReturn(Optional.of(job));
        when(jobs.save(any())).thenAnswer(invocation -> invocation.getArgument(0));
        when(runtime.current()).thenReturn(new AiRuntimeMetadataPort.RuntimeMetadata("GEMINI", "test-model"));
        service = new AiJobProcessor(jobs, docs, storage, extractor, provider, results, inbox, events,
                new StructuredOutputValidator(mapper), new GenerationContextService(mapper), traces,
                runtime, Clock.systemUTC());
    }

    @Test
    void duplicateMessageSkipped() {
        when(inbox.exists(eventId)).thenReturn(true);
        service.process(eventId, job.id(), UUID.randomUUID());
        verifyNoInteractions(provider);
    }

    @Test
    void providerTimeoutIsRetryable() {
        when(provider.generateQuestions(anyString(), anyString()))
                .thenThrow(new ProviderException("timeout", true, null));
        assertThrows(ProviderException.class, () -> service.process(eventId, job.id(), null));
        assertEquals(JobStatus.PROCESSING, job.status());
    }

    @Test
    void providerFailureMarksFailed() {
        when(provider.generateQuestions(anyString(), anyString()))
                .thenThrow(new ProviderException("bad request", false, null));
        service.process(eventId, job.id(), null);
        assertEquals(JobStatus.FAILED, job.status());
        verify(events).failed(eq(job), isNull());
    }

    @Test
    void retryExhaustionMarksFailed() {
        job.start(Instant.now());
        service.failAfterRetries(eventId, job.id(), null, "timeout");
        assertEquals("PROVIDER_RETRY_EXHAUSTED", job.errorCode());
    }
}
