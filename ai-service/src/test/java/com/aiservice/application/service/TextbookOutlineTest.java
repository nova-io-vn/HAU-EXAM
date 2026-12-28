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
    @Test void removesSpacedPageLeadersButKeepsNumbersInTitles() {
        var chapter = TextbookStructureService.parse(
            "CHƯƠNG 1. Hình học . . . . 5\n1.1 Đường cong ... . .9\n1.1.1 Hàm véctơ · · · 13\n1.2 Không gian R3\n1.3 Phiên bản 2.4\n1.4 Độ cong…14"
        ).chapters().getFirst();
        assertEquals("Hình học", chapter.name());
        assertEquals("Đường cong", chapter.topics().getFirst().name());
        assertEquals("Hàm véctơ", chapter.topics().getFirst().items().getFirst().name());
        assertEquals("Không gian R3", chapter.topics().get(1).name());
        assertEquals("Phiên bản 2.4", chapter.topics().get(2).name());
        assertEquals("Độ cong", chapter.topics().getLast().name());
    }
}
