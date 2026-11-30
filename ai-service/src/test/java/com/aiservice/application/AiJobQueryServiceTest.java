package com.aiservice.application;

import com.aiservice.application.model.GenerationTrace;
import com.aiservice.application.port.out.*;
import com.aiservice.application.service.AiJobQueryService;
import com.aiservice.domain.exception.ForbiddenException;
import com.aiservice.domain.model.*;
import org.junit.jupiter.api.*;
import tools.jackson.databind.ObjectMapper;
import java.time.*;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

class AiJobQueryServiceTest {
    AiJobRepository jobs=mock(AiJobRepository.class); AiResultRepository results=mock(AiResultRepository.class);
    DocumentRepository documents=mock(DocumentRepository.class); UserDirectoryPort users=mock(UserDirectoryPort.class);
    CatalogDirectoryPort catalogs=mock(CatalogDirectoryPort.class); AiRuntimeMetadataPort runtime=mock(AiRuntimeMetadataPort.class);
    GenerationTraceRepository traces=mock(GenerationTraceRepository.class);
    Instant now=Instant.parse("2026-09-28T03:00:00Z");
    AiJobQueryService service=new AiJobQueryService(jobs,results,documents,users,catalogs,runtime,traces,new ObjectMapper(),Clock.fixed(now,ZoneOffset.UTC),Duration.ofMinutes(15));
    UUID owner=UUID.randomUUID(),subject=UUID.randomUUID(); AiJob job;
    @BeforeEach void setup(){job=AiJob.pending(UUID.randomUUID(),owner,null,"CNTT",subject,UUID.randomUUID(),null,JobType.QUESTION_GENERATION,"{\"description\":\"Tạo câu hỏi\",\"count\":20,\"apiKey\":\"must-not-leak\"}",Instant.parse("2026-09-28T02:30:00Z"));when(jobs.findById(job.id())).thenReturn(Optional.of(job));when(results.findByJobId(job.id())).thenReturn(Optional.empty());when(users.find(owner)).thenReturn(Optional.empty());when(catalogs.resolve(anyList())).thenReturn(List.of());when(runtime.current()).thenReturn(new AiRuntimeMetadataPort.RuntimeMetadata("GEMINI","gemini-2.5-flash"));when(traces.findByJobId(job.id())).thenReturn(Optional.empty());}
    @Test void systemAdminCanInspectAnyJobAndSecretsAreNotProjected(){var detail=service.detail(job.id(),UUID.randomUUID(),"SYSTEM_ADMIN",null);assertEquals("AI-20260928-"+job.id().toString().substring(0,6).toUpperCase(),detail.summary().jobCode());assertEquals(20,detail.generationConfig().get("count"));assertFalse(detail.generationConfig().containsKey("apiKey"));}
    @Test void historicalTraceKeepsProviderAndModelActuallyUsed(){var trace=new GenerationTrace(job.id(),GenerationContextMode.RAG,"LOCAL_HASH_COSINE_V1","OPENAI","gpt-research-snapshot",500,80,3,12,3,8000,2100,List.of(),now);when(traces.findByJobId(job.id())).thenReturn(Optional.of(trace));var detail=service.detail(job.id(),UUID.randomUUID(),"SYSTEM_ADMIN",null);assertEquals("OPENAI",detail.provider());assertEquals("gpt-research-snapshot",detail.model());assertSame(trace,detail.generationTrace());}
    @Test void subjectAdminCanInspectOnlyOwnFaculty(){assertDoesNotThrow(()->service.detail(job.id(),UUID.randomUUID(),"SUBJECT_ADMIN","CNTT"));assertThrows(ForbiddenException.class,()->service.detail(job.id(),UUID.randomUUID(),"SUBJECT_ADMIN","KIENTRUC"));}
    @Test void userCanInspectOnlyOwnJob(){assertDoesNotThrow(()->service.detail(job.id(),owner,"USER","CNTT"));assertThrows(ForbiddenException.class,()->service.detail(job.id(),UUID.randomUUID(),"USER","CNTT"));}
}
