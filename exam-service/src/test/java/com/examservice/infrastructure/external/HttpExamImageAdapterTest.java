package com.examservice.infrastructure.external;

import static org.junit.jupiter.api.Assertions.*;

import java.net.URI;
import org.junit.jupiter.api.Test;

class HttpExamImageAdapterTest {
    private final HttpExamImageAdapter adapter = new HttpExamImageAdapter("res.cloudinary.com", 1024, 5);

    @Test
    void rejectsUrlsOutsideTheAllowList() {
        assertThrows(IllegalArgumentException.class, () -> adapter.fetch("http://res.cloudinary.com/demo/image/upload/a.jpg"));
        assertThrows(IllegalArgumentException.class, () -> adapter.fetch("https://169.254.169.254/latest/meta-data"));
        assertThrows(IllegalArgumentException.class, () -> adapter.fetch("https://user-service:8082/api/v1/users"));
        assertThrows(IllegalArgumentException.class, () -> adapter.fetch("https://res.cloudinary.com.evil.test/a.jpg"));
        assertThrows(IllegalArgumentException.class, () -> adapter.fetch("https://res.cloudinary.com:8443/a.jpg"));
        assertThrows(IllegalArgumentException.class, () -> adapter.fetch("not a url"));
        assertThrows(IllegalArgumentException.class, () -> adapter.fetch(null));
    }

    @Test
    void cloudinaryImagesAreRequestedInAPrintableFormat() {
        assertEquals("https://res.cloudinary.com/demo/image/upload/f_jpg,q_90,c_limit,w_1600/v1/hau-exam/questions/a.webp",
                HttpExamImageAdapter.printableUri(URI.create(
                        "https://res.cloudinary.com/demo/image/upload/v1/hau-exam/questions/a.webp")).toString());
        assertEquals("https://res.cloudinary.com/demo/image/upload/f_png,c_limit,w_1600/v1/b.png",
                HttpExamImageAdapter.printableUri(URI.create("https://res.cloudinary.com/demo/image/upload/v1/b.png")).toString());
    }
}
