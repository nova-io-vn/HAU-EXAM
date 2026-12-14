package com.aiservice.infrastructure.images;

import static org.junit.jupiter.api.Assertions.*;

import java.awt.Color;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import org.apache.pdfbox.pdmodel.*;
import org.apache.pdfbox.pdmodel.graphics.image.LosslessFactory;
import org.junit.jupiter.api.Test;

class EmbeddedDocumentImageExtractorTest {
    private final EmbeddedDocumentImageExtractor extractor = new EmbeddedDocumentImageExtractor();

    private static BufferedImage picture(int w, int h, Color color) {
        var image = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
        var g = image.createGraphics();
        g.setColor(color);
        g.fillRect(0, 0, w, h);
        g.setColor(Color.BLACK);
        g.drawLine(0, 0, w - 1, h - 1);
        g.dispose();
        return image;
    }

    /** Pages 1-3 carry the same logo; page 2 also has a diagram and a tiny icon. */
    private static byte[] pdf() throws Exception {
        try (var doc = new PDDocument(); var out = new ByteArrayOutputStream()) {
            var logo = LosslessFactory.createFromImage(doc, picture(200, 200, Color.RED));
            var diagram = LosslessFactory.createFromImage(doc, picture(2400, 1200, Color.CYAN));
            var icon = LosslessFactory.createFromImage(doc, picture(32, 32, Color.GREEN));
            for (int i = 1; i <= 3; i++) {
                var page = new PDPage();
                doc.addPage(page);
                try (var content = new PDPageContentStream(doc, page)) {
                    content.drawImage(logo, 10, 10, 50, 50);
                    if (i == 2) {
                        content.drawImage(diagram, 10, 100, 400, 200);
                        content.drawImage(icon, 10, 400, 16, 16);
                    }
                }
            }
            doc.save(out);
            return out.toByteArray();
        }
    }

    @Test
    void keepsContentPicturesAndDropsLogosAndIcons() throws Exception {
        var images = extractor.extract("chuong-2.pdf", "application/pdf", new ByteArrayInputStream(pdf()), 8);
        assertEquals(1, images.size(), "logo on every page and tiny icon are skipped");
        var diagram = images.get(0);
        assertEquals("IMG1", diagram.ref());
        assertEquals(2, diagram.page());
        assertEquals(1024, diagram.width(), "large pictures are scaled down");
        assertEquals(512, diagram.height());
        assertEquals("image/jpeg", diagram.mimeType());
    }

    @Test
    void unsupportedOrBrokenDocumentsYieldNoImages() {
        assertTrue(extractor.extract("notes.txt", "text/plain", new ByteArrayInputStream("x".getBytes()), 8).isEmpty());
        assertTrue(extractor.extract("broken.pdf", "application/pdf", new ByteArrayInputStream("not a pdf".getBytes()), 8).isEmpty());
    }
}
