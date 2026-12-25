package com.aiservice.application;

import com.aiservice.application.port.out.*;
import com.aiservice.application.service.DocumentService;
import com.aiservice.domain.exception.*;
import com.aiservice.domain.model.DocumentMetadata;
import com.aiservice.presentation.controller.DocumentController;
import java.io.ByteArrayInputStream;
import java.time.Clock;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.springframework.mock.env.MockEnvironment;
import org.springframework.security.oauth2.jwt.Jwt;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

class DocumentPreviewTest {
    private final StoragePort storage = mock(StoragePort.class);
    private final DocumentRepository repo = mock(DocumentRepository.class);
    private final DocumentService service = new DocumentService(storage,repo,Clock.systemUTC(),new MockEnvironment());
    private final UUID owner = UUID.randomUUID();
    private final byte[] bytes = "%PDF-1.4".getBytes();
    private final int limit = 20*1024*1024;

    @Test void acceptsLimitAndReturnsPdfOnlyToOwner() throws Exception {
        when(storage.store(anyString(),any())).thenReturn(new StoragePort.StoredFile("file","checksum"));
        when(repo.save(any())).thenAnswer(call -> call.getArgument(0));
        DocumentMetadata doc = service.upload(owner,"book.pdf","application/pdf",limit,new ByteArrayInputStream(bytes));
        when(repo.findById(doc.id())).thenReturn(Optional.of(doc));
        when(storage.read("file")).thenReturn(new ByteArrayInputStream(bytes));
        var controller = new DocumentController(service,List.of());
        var jwt = mock(Jwt.class);
        when(jwt.getSubject()).thenReturn(UUID.randomUUID().toString());
        assertThrows(NotFoundException.class, () -> controller.preview(doc.id(),jwt));
        verify(storage, never()).read(anyString());
        when(jwt.getSubject()).thenReturn(owner.toString());
        var response = controller.preview(doc.id(),jwt);
        assertArrayEquals(bytes,response.getBody());
        assertEquals("no-store",response.getHeaders().getCacheControl());
    }

    @Test void rejectsOverLimitBeforeStorage() {
        assertThrows(UnsupportedDocumentException.class, () ->
            service.upload(owner,"book.pdf","application/pdf",limit+1,new ByteArrayInputStream(bytes)));
        verifyNoInteractions(storage,repo);
    }

    @Test void onlyOwnerCanDelete() {
        var id = UUID.randomUUID();
        var doc = new DocumentMetadata(id,owner,"book.pdf","application/pdf",5L,"file","checksum",java.time.Instant.now());
        when(repo.findById(id)).thenReturn(Optional.of(doc));
        assertThrows(NotFoundException.class, () -> service.delete(id,UUID.randomUUID()));
        verify(repo,never()).delete(any());
        verifyNoInteractions(storage);
        service.delete(id,owner);
        verify(repo).delete(id);
        verify(storage).deleteAfterCommit("file");
    }
}
