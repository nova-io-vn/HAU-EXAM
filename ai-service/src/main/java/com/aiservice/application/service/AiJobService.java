package com.aiservice.application.service;

import com.aiservice.application.port.out.*;
import com.aiservice.domain.exception.*;
import com.aiservice.domain.model.*;

import java.time.*;
import java.util.*;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class AiJobService {
    private final AiJobRepository jobs;
    private final DocumentRepository docs;
    private final AiEventPublisher events;
    private final Clock clock;
    private final SubjectAuthorizationPort authorization;

    public AiJobService(AiJobRepository j, DocumentRepository d, AiEventPublisher e, Clock c) {
        this(j, d, e, c, null);
    }
    @org.springframework.beans.factory.annotation.Autowired
    public AiJobService(AiJobRepository j, DocumentRepository d, AiEventPublisher e, Clock c, SubjectAuthorizationPort authorization) {
        jobs = j; docs = d; events = e; clock = c; this.authorization = authorization;
    }

    @Transactional
    public AiJob create(UUID user, UUID document, JobType type, String request, UUID correlation) {
        return create(user, document, type, request, correlation, null, null, null, null);
    }

    @Transactional
    public AiJob create(UUID user, UUID document, JobType type, String request, UUID correlation, String faculty, UUID subject, UUID chapter, UUID topic) {
        return create(user, document, type, request, correlation, faculty, subject, chapter, topic, "USER");
    }
    @Transactional
    public AiJob create(UUID user, UUID document, JobType type, String request, UUID correlation, String faculty, UUID subject, UUID chapter, UUID topic, String role) {
        if (type == JobType.QUESTION_GENERATION && (faculty == null || faculty.isBlank() || subject == null || chapter == null)) {
            throw new IllegalArgumentException("Question generation requires faculty, subject and chapter context");
        }
        if (type == JobType.QUESTION_GENERATION && "USER".equals(role) && authorization != null && !authorization.assigned(subject, user))
            throw new ForbiddenException("SUBJECT_NOT_ASSIGNED");
        if (type == JobType.QUESTION_GENERATION && document == null && (request == null || !request.contains("description"))) {
            throw new IllegalArgumentException("Question generation requires a document or description");
        }
        if (document != null) {
            var d = docs.findById(document).orElseThrow(() -> new NotFoundException("Document not found"));
            if (!d.ownerId().equals(user)) throw new NotFoundException("Document not found");
        }
        var job = jobs.save(AiJob.pending(UUID.randomUUID(), user, document, faculty, subject, chapter, topic, type, request, Instant.now(clock)));
        events.requested(job, correlation);
        return job;
    }

    @Transactional(readOnly = true)
    public AiJob get(UUID id, UUID user) {
        var j = jobs.findById(id).orElseThrow(() -> new NotFoundException("AI job not found"));
        if (!j.requestedBy().equals(user)) throw new NotFoundException("AI job not found");
        return j;
    }

    @Transactional
    public AiJob cancel(UUID id) {
        var job = forAdmin(id);
        job.cancel(Instant.now(clock));
        return jobs.save(job);
    }

    @Transactional
    public AiJob pause(UUID id) {
        var job = forAdmin(id);
        job.pause(Instant.now(clock));
        return jobs.save(job);
    }

    @Transactional
    public AiJob resume(UUID id, UUID correlation) {
        var job = forAdmin(id);
        job.resume(Instant.now(clock));
        var saved = jobs.save(job);
        events.requested(saved, correlation);
        return saved;
    }

    @Transactional
    public void delete(UUID id) {
        var job = forAdmin(id);
        if (!Set.of(JobStatus.PAUSED, JobStatus.CANCELLED, JobStatus.FAILED, JobStatus.RETRIED).contains(job.status()))
            throw new InvalidJobTransitionException("Only paused, cancelled or unsuccessful jobs can be deleted");
        jobs.delete(id);
    }

    private AiJob forAdmin(UUID id) {
        return jobs.lockForAdmin(id).orElseThrow(() -> new NotFoundException("AI job not found"));
    }

    @Transactional
    public AiJob retry(UUID id, UUID correlation) {
        var previous = forAdmin(id);
        previous.markRetried(Instant.now(clock));
        jobs.save(previous);
        var retried = jobs.save(AiJob.pending(UUID.randomUUID(), previous.requestedBy(), previous.documentId(),
                previous.facultyId(), previous.subjectId(), previous.chapterId(), previous.topicId(),
                previous.type(), previous.requestJson(), Instant.now(clock)));
        events.requested(retried, correlation);
        return retried;
    }
}
