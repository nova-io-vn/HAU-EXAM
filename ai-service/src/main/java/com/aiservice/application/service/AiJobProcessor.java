package com.aiservice.application.service;

import com.aiservice.application.port.out.*;
import com.aiservice.domain.exception.*;
import com.aiservice.domain.model.*;
import java.time.*;
import java.util.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

@Service
public class AiJobProcessor {
    private static final Logger log = LoggerFactory.getLogger(AiJobProcessor.class);
    private final AiJobRepository jobs;
    private final DocumentRepository docs;
    private final StoragePort storage;
    private final TextExtractor extractor;
    private final AiProvider provider;
    private final AiResultRepository results;
    private final ProcessedEventRepository inbox;
    private final AiEventPublisher events;
    private final StructuredOutputValidator validator;
    private final GenerationContextService generationContexts;
    private final GenerationTraceRepository generationTraces;
    private final AiRuntimeMetadataPort runtimeMetadata;
    private final Clock clock;
    private final QuestionImageService questionImages;

    public AiJobProcessor(AiJobRepository j, DocumentRepository d, StoragePort s, TextExtractor x, AiProvider p,
                          AiResultRepository r, ProcessedEventRepository i, AiEventPublisher e,
                          StructuredOutputValidator v, GenerationContextService generationContexts,
                          GenerationTraceRepository generationTraces, AiRuntimeMetadataPort runtimeMetadata, Clock c) {
        this(j, d, s, x, p, r, i, e, v, generationContexts, generationTraces, runtimeMetadata, c, null);
    }

    @org.springframework.beans.factory.annotation.Autowired
    public AiJobProcessor(AiJobRepository j, DocumentRepository d, StoragePort s, TextExtractor x, AiProvider p,
                          AiResultRepository r, ProcessedEventRepository i, AiEventPublisher e,
                          StructuredOutputValidator v, GenerationContextService generationContexts,
                          GenerationTraceRepository generationTraces, AiRuntimeMetadataPort runtimeMetadata, Clock c,
                          QuestionImageService questionImages) {
        this.questionImages = questionImages;
        jobs = j;
        docs = d;
        storage = s;
        extractor = x;
        provider = p;
        results = r;
        inbox = i;
        events = e;
        validator = v;
        this.generationContexts = generationContexts;
        this.generationTraces = generationTraces;
        this.runtimeMetadata = runtimeMetadata;
        clock = c;
    }

    @Transactional
    public void claim(UUID jobId, UUID correlation) {
        var job = jobs.lockForWorker(jobId).orElse(null);
        if (job == null || job.status() != JobStatus.PENDING) return;
        job.start(Instant.now(clock));
        jobs.save(job);
        events.processing(job, correlation);
    }

    @Transactional
    public void process(UUID eventId, UUID jobId, UUID correlation) {
        if (inbox.exists(eventId)) { log.debug("Skipping duplicate AI event; eventId={} jobId={} correlationId={}", eventId, jobId, correlation); return; }
        log.info("AI job processing started; jobId={} eventId={} correlationId={}", jobId, eventId, correlation);
        var job = jobs.lockForWorker(jobId).orElseThrow(() -> new NotFoundException("AI job not found"));
        if (job.terminal() || job.status() == JobStatus.PAUSED) {
            inbox.record(eventId, "AI_GENERATION_REQUESTED");
            return;
        }
        if (job.status() == JobStatus.PENDING) {
            job.start(Instant.now(clock));
            jobs.save(job);
            events.processing(job, correlation);
        }
        String source = "";
        DocumentMetadata document = null;
        try {
            if (job.documentId() != null) {
                var d = docs.findById(job.documentId()).orElseThrow(() -> new NotFoundException("Document not found"));
                document = d;
                source = extractor.extract(d.contentType(), storage.read(d.storageKey()));
            }
            var requestNode = new tools.jackson.databind.ObjectMapper().readTree(job.requestJson());
            if (job.type() == JobType.QUESTION_GENERATION) {
                var runtime = runtimeMetadata.current();
                var prepared = generationContexts.prepare(job.id(), source, job.requestJson(),
                        runtime.provider(), runtime.model(), Instant.now(clock));
                source = prepared.sourceText();
                generationTraces.save(prepared.trace());
            } else if (requestNode != null && requestNode.has("description") && requestNode.get("description").isTextual()) {
                source = source + "\nDESCRIPTION:\n" + requestNode.get("description").asText();
            }
        } catch (IllegalArgumentException e) {
            fail(job, "INVALID_GENERATION_CONTEXT", e.getMessage(), correlation);
            inbox.record(eventId, "AI_GENERATION_REQUESTED");
            return;
        } catch (NotFoundException e) {
            fail(job, "DOCUMENT_NOT_FOUND", "Không tìm thấy tài liệu nguồn.", correlation);
            inbox.record(eventId, "AI_GENERATION_REQUESTED");
            return;
        } catch (RuntimeException e) {
            log.warn("Document processing failed; jobId={} correlationId={} errorType={}",
                    job.id(), correlation, e.getClass().getSimpleName());
            fail(job, "DOCUMENT_PROCESSING_FAILED", "Không thể trích xuất tài liệu nguồn.", correlation);
            inbox.record(eventId, "AI_GENERATION_REQUESTED");
            return;
        }
        ImageMode imageMode = job.type() == JobType.QUESTION_GENERATION && questionImages != null
                ? QuestionImageService.mode(job.requestJson()) : ImageMode.NONE;
        List<SourceImage> images = imageMode == ImageMode.NONE ? List.of()
                : questionImages.documentImages(document, imageMode, provider.supportsVision());
        String imageHint = imageMode == ImageMode.NONE ? "" : questionImages.instructions(imageMode, images);
        try {
            String raw = switch (job.type()) {
                case QUESTION_GENERATION -> {
                    String request = (evidenceMode(job.requestJson())
                            ? job.requestJson() + "\n" + EvidenceContract.INSTRUCTIONS : job.requestJson()) + imageHint;
                    yield images.isEmpty() ? provider.generateQuestions(source, request) : provider.generateQuestions(source, request, images);
                }
                case ANALYSIS -> provider.analyze(source, job.requestJson());
                case CHAT -> provider.chat(source, job.requestJson());
            };
            String valid = job.type() == JobType.QUESTION_GENERATION ? validator.validateQuestions(raw) : validateTextJson(raw);
            if (job.type() == JobType.QUESTION_GENERATION && evidenceMode(job.requestJson())) {
                EvidenceContract.validate(valid, source, new tools.jackson.databind.ObjectMapper());
                if (auditMode(job.requestJson())) {
                    valid = EvidenceProbe.audit(valid, source, provider, new tools.jackson.databind.ObjectMapper());
                }
            }
            if (job.type() == JobType.QUESTION_GENERATION && questionImages != null) {
                // Also runs for NONE: it strips any image URL the model invented.
                valid = questionImages.attach(valid, imageMode, images, job.id());
            }
            String ref = results.save(job.id(), valid);
            job.complete(ref, Instant.now(clock));
            jobs.save(job);
            inbox.record(eventId, "AI_GENERATION_REQUESTED");
            events.completed(job, correlation);
            log.info("AI job processing completed; jobId={} type={} correlationId={}", job.id(), job.type(), correlation);
        } catch (ProviderException e) {
            if (e.retryable()) { log.warn("AI provider retryable failure; jobId={} correlationId={} errorType={}", job.id(), correlation, e.getClass().getSimpleName()); throw e; }
            fail(job, "PROVIDER_FAILURE", e.getMessage(), correlation);
            log.warn("AI job failed with provider error; jobId={} correlationId={}", job.id(), correlation);
            inbox.record(eventId, "AI_GENERATION_REQUESTED");
        } catch (InvalidAiOutputException e) {
            fail(job, "INVALID_AI_OUTPUT", e.getMessage(), correlation);
            log.warn("AI job failed output validation; jobId={} correlationId={}", job.id(), correlation);
            inbox.record(eventId, "AI_GENERATION_REQUESTED");
        }
    }

    @Transactional
    public void failAfterRetries(UUID eventId, UUID jobId, UUID correlation, String message) {
        if (inbox.exists(eventId)) return;
        var j = jobs.lockForWorker(jobId).orElse(null);
        if (j != null && !j.terminal() && j.status() != JobStatus.PAUSED)
            fail(j, "PROVIDER_RETRY_EXHAUSTED", message, correlation);
        inbox.record(eventId, "AI_GENERATION_REQUESTED");
        log.error("AI job retries exhausted; jobId={} eventId={} correlationId={}", jobId, eventId, correlation);
    }

    private void fail(AiJob j, String c, String m, UUID correlation) {
        j.fail(c, m, Instant.now(clock));
        jobs.save(j);
        events.failed(j, correlation);
    }

    private boolean evidenceMode(String request) {
        try {
            return Set.of("EVIDENCE_RAG", "AUDITED_RAG").contains(new tools.jackson.databind.ObjectMapper()
                    .readTree(request).path("contextMode").asText(""));
        } catch (RuntimeException e) { throw new IllegalArgumentException("Invalid generation request", e); }
    }

    private boolean auditMode(String request) {
        return "AUDITED_RAG".equals(new tools.jackson.databind.ObjectMapper()
                .readTree(request).path("contextMode").asText(""));
    }

    private String validateTextJson(String raw) {
        try {
            var n = new tools.jackson.databind.ObjectMapper().readTree(raw);
            if (n == null || !n.isObject()) throw new InvalidAiOutputException("AI result must be JSON object");
            return n.toString();
        } catch (InvalidAiOutputException e) {
            throw e;
        } catch (Exception e) {
            throw new InvalidAiOutputException("Malformed AI JSON", e);
        }
    }
}
