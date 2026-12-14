package com.aiservice.infrastructure.images;

import com.aiservice.application.port.out.DocumentImageExtractor;
import com.aiservice.domain.model.SourceImage;
import java.awt.image.BufferedImage;
import java.io.*;
import java.security.MessageDigest;
import java.util.*;
import org.apache.pdfbox.Loader;
import org.apache.pdfbox.cos.COSName;
import org.apache.pdfbox.pdmodel.PDPage;
import org.apache.pdfbox.pdmodel.graphics.image.PDImageXObject;
import org.apache.poi.xslf.usermodel.XMLSlideShow;
import org.apache.poi.xwpf.usermodel.XWPFDocument;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * Extracts content pictures from PDF, DOCX and PPTX. Icons, bullets and logos repeated on many pages
 * are dropped, every picture is scaled to at most {@value ImageCodec#MAX_SIDE}px and re-encoded as PNG or JPEG,
 * so only images that can illustrate a question reach the model and the image store.
 */
@Component
public class EmbeddedDocumentImageExtractor implements DocumentImageExtractor {
    private static final Logger log = LoggerFactory.getLogger(EmbeddedDocumentImageExtractor.class);
    static final int MIN_SIDE = 120;
    private static final int MAX_BYTES = 3_500_000;
    /** A picture repeated on this many pages is treated as decoration (logo, header). */
    private static final int DECORATION_REPEATS = 3;

    @Override
    public List<SourceImage> extract(String filename, String contentType, InputStream data, int maxImages) {
        if (maxImages <= 0) return List.of();
        String ext = extension(filename);
        try {
            byte[] bytes = data.readAllBytes();
            List<Raw> raw;
            if ("application/pdf".equals(contentType) || "pdf".equals(ext)) raw = pdf(bytes);
            else if ("docx".equals(ext) || (contentType != null && contentType.contains("wordprocessingml"))) raw = docx(bytes);
            else if ("pptx".equals(ext) || (contentType != null && contentType.contains("presentationml"))) raw = pptx(bytes);
            else return List.of();
            return normalize(raw, maxImages);
        } catch (Exception e) {
            // Images are optional: a document whose pictures cannot be read still yields text questions.
            log.warn("Document image extraction skipped; errorType={}", e.getClass().getSimpleName());
            return List.of();
        }
    }

    private List<Raw> pdf(byte[] bytes) throws IOException {
        List<Raw> out = new ArrayList<>();
        try (var doc = Loader.loadPDF(bytes)) {
            int pageNo = 0;
            for (PDPage page : doc.getPages()) {
                pageNo++;
                var resources = page.getResources();
                if (resources == null) continue;
                for (COSName name : resources.getXObjectNames()) {
                    try {
                        if (resources.getXObject(name) instanceof PDImageXObject image) out.add(new Raw(image.getImage(), pageNo));
                    } catch (Exception e) {
                        log.debug("Unreadable PDF image skipped; page={}", pageNo);
                    }
                }
            }
        }
        return out;
    }

    private List<Raw> docx(byte[] bytes) throws IOException {
        List<Raw> out = new ArrayList<>();
        try (var doc = new XWPFDocument(new ByteArrayInputStream(bytes))) {
            for (var picture : doc.getAllPictures()) out.add(new Raw(read(picture.getData()), null));
        }
        return out;
    }

    private List<Raw> pptx(byte[] bytes) throws IOException {
        List<Raw> out = new ArrayList<>();
        try (var show = new XMLSlideShow(new ByteArrayInputStream(bytes))) {
            int slideNo = 0;
            for (var slide : show.getSlides()) {
                slideNo++;
                for (var shape : slide.getShapes()) {
                    if (shape instanceof org.apache.poi.xslf.usermodel.XSLFPictureShape picture)
                        out.add(new Raw(read(picture.getPictureData().getData()), slideNo));
                }
            }
        }
        return out;
    }

    private List<SourceImage> normalize(List<Raw> raw, int maxImages) throws Exception {
        Map<String, Integer> repeats = new HashMap<>();
        Map<String, Raw> first = new LinkedHashMap<>();
        for (Raw r : raw) {
            if (r.image() == null || r.image().getWidth() < MIN_SIDE || r.image().getHeight() < MIN_SIDE) continue;
            String hash = fingerprint(r.image());
            repeats.merge(hash, 1, Integer::sum);
            first.putIfAbsent(hash, r);
        }
        List<SourceImage> result = new ArrayList<>();
        for (var entry : first.entrySet()) {
            if (result.size() >= maxImages) break;
            if (repeats.get(entry.getKey()) >= DECORATION_REPEATS) continue;
            Raw r = entry.getValue();
            var encoded = ImageCodec.encode(r.image());
            if (encoded.bytes().length > MAX_BYTES) continue;
            result.add(new SourceImage("IMG" + (result.size() + 1), encoded.bytes(), encoded.mimeType(),
                    r.page(), encoded.width(), encoded.height()));
        }
        return result;
    }

    private static BufferedImage read(byte[] bytes) {
        return ImageCodec.decode(bytes); // EMF/WMF and other undecodable formats yield null and are skipped.
    }

    /** Cheap perceptual key: size plus a 16x16 grey thumbnail, so the same logo re-encoded still matches. */
    private static String fingerprint(BufferedImage image) throws Exception {
        var thumb = new BufferedImage(16, 16, BufferedImage.TYPE_BYTE_GRAY);
        var g = thumb.createGraphics();
        g.drawImage(image, 0, 0, 16, 16, null);
        g.dispose();
        byte[] pixels = ((java.awt.image.DataBufferByte) thumb.getRaster().getDataBuffer()).getData();
        var md = MessageDigest.getInstance("SHA-256");
        md.update((image.getWidth() + "x" + image.getHeight()).getBytes());
        md.update(pixels);
        return HexFormat.of().formatHex(md.digest());
    }

    private static String extension(String name) {
        int i = name == null ? -1 : name.lastIndexOf('.');
        return i < 0 ? "" : name.substring(i + 1).toLowerCase(Locale.ROOT);
    }

    private record Raw(BufferedImage image, Integer page) {
    }
}
