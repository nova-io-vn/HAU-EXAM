package com.aiservice.application.service;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class TextbookOutlineTest {
    @Test void mergesContentsAndBody() {
        var chapters = TextbookStructureService.parse(
            "CHƯƠNG 1. Đại số ... 4\n1.1 Ma trận\nChương 1\nĐại số\n1.1 Ma trận\n1.1.1 Định nghĩa\nChương II\nGiải tích\n2.1 Giới hạn").chapters();
        assertEquals(2, chapters.size());
        assertEquals("Đại số", chapters.getFirst().name());
        assertEquals(1, chapters.getFirst().topics().size());
        assertEquals("Định nghĩa", chapters.getFirst().topics().getFirst().items().getFirst().name());
        assertEquals("Giải tích", chapters.getLast().name());
    }
    @Test void doesNotInventHeadings() {
        assertTrue(TextbookStructureService.parse("Một dòng văn bản thông thường").chapters().isEmpty());
    }
}
