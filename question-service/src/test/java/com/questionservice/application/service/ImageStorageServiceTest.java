package com.questionservice.application.service;

import com.questionservice.application.exception.ImageUploadException;
import com.questionservice.application.model.ImageUploadCommand;
import com.questionservice.application.model.StoredImage;
import com.questionservice.application.port.out.ImageStoragePort;
import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

class ImageStorageServiceTest {
    private final ImageStoragePort storage = mock(ImageStoragePort.class);
    private final ImageStorageService service = new ImageStorageService(storage, 1024);

    @Test void acceptsPngWhoseHeaderMatches() {
        byte[] png = {(byte) 0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A, 0, 0};
        when(storage.upload(any(), any())).thenReturn(new StoredImage("u", "s", "p", "png", 1, 1, 10L));
        assertThat(service.upload(new ImageUploadCommand(png, "a.png", "image/png", png.length), "folder")).isNotNull();
    }

    @Test void rejectsSvgDeclaredAsPng() {
        byte[] svg = "<svg xmlns=\"http://www.w3.org/2000/svg\"><script>alert(1)</script></svg>".getBytes(StandardCharsets.UTF_8);
        assertThatThrownBy(() -> service.upload(new ImageUploadCommand(svg, "a.png", "image/png", svg.length), "folder"))
                .isInstanceOf(ImageUploadException.class);
        verifyNoInteractions(storage);
    }

    @Test void rejectsUnsupportedTypeAndOversizedFile() {
        byte[] small = {1, 2, 3};
        assertThatThrownBy(() -> service.upload(new ImageUploadCommand(small, "a.svg", "image/svg+xml", 3), "f"))
                .isInstanceOf(ImageUploadException.class);
        byte[] big = new byte[2048];
        assertThatThrownBy(() -> service.upload(new ImageUploadCommand(big, "a.jpg", "image/jpeg", 10), "f"))
                .isInstanceOf(ImageUploadException.class);
        verifyNoInteractions(storage);
    }
}
