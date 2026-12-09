package com.examservice.application.service;

import com.examservice.application.port.out.ExamImagePort;
import com.examservice.application.port.out.ExamTemplateRepository;
import com.examservice.application.port.out.ExportMetadataPort;
import com.examservice.application.port.out.QuestionCatalogPort;
import com.examservice.domain.exception.DomainException;
import com.examservice.domain.exception.ExamExportException;
import com.examservice.domain.exception.NotFoundException;
import com.examservice.domain.model.*;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;
import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.pdmodel.PDPage;
import org.apache.pdfbox.pdmodel.PDPageContentStream;
import org.apache.pdfbox.pdmodel.common.PDRectangle;
import org.apache.pdfbox.pdmodel.font.PDFont;
import org.apache.pdfbox.pdmodel.font.PDType0Font;
import org.apache.pdfbox.pdmodel.font.PDType1Font;
import org.apache.pdfbox.pdmodel.font.Standard14Fonts;
import org.apache.pdfbox.pdmodel.graphics.image.PDImageXObject;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

/**
 * Renders a persisted exam version as an A4 PDF in the HAU exam layout:
 * a two-column header (school/faculty/logo on the left, exam/version/subject/duration on the right),
 * the questions, and the head of faculty's signature block at the end.
 */
@Service
public class ExamPdfService {
    private static final Logger log = LoggerFactory.getLogger(ExamPdfService.class);
    private static final Locale VI = Locale.forLanguageTag("vi");
    private static final String SCHOOL = "TRƯỜNG ĐẠI HỌC KIẾN TRÚC HÀ NỘI";
    private static final String LOGO_RESOURCE = "/pdf/hau-logo.jpg";
    private static final int MAX_SIGNER_TITLE = 40;
    private static final int MAX_SIGNER_NAME = 120;

    private static final float PAGE_W = PDRectangle.A4.getWidth();
    private static final float PAGE_H = PDRectangle.A4.getHeight();
    private static final float LEFT = 62;
    private static final float RIGHT = 50;
    private static final float TOP = 48;
    private static final float BOTTOM = 58;
    private static final float WIDTH = PAGE_W - LEFT - RIGHT;
    private static final float BODY = 12;
    private static final float QUESTION_IMAGE_MAX_HEIGHT = 240;
    private static final float OPTION_IMAGE_MAX_HEIGHT = 120;
    private static final float IMAGE_GAP = 4;

    private final QuestionCatalogPort questions;
    private final ExportMetadataPort metadata;
    private final ExamTemplateRepository templates;
    private final ExamImagePort images;

    public ExamPdfService(QuestionCatalogPort questions, ExportMetadataPort metadata, ExamTemplateRepository templates,
                          ExamImagePort images) {
        this.questions = questions;
        this.metadata = metadata;
        this.templates = templates;
        this.images = images;
    }

    public ExportedPdf export(Exam exam, int versionCode, ExportType type, String token, Signer signer) {
        return export(exam, versionCode, type, token, signer, context(exam, token));
    }

    public ExportedArchive exportAll(Exam exam, ExportType type, String token, Signer signer) {
        Context context = context(exam, token);
        try (ByteArrayOutputStream output = new ByteArrayOutputStream();
             ZipOutputStream zip = new ZipOutputStream(output)) {
            for (ExamVersion version : exam.versions().stream()
                    .sorted(Comparator.comparingInt(ExamVersion::versionCode)).toList()) {
                ExportedPdf pdf = export(exam, version.versionCode(), type, token, signer, context);
                zip.putNextEntry(new ZipEntry(pdf.filename()));
                zip.write(pdf.bytes());
                zip.closeEntry();
            }
            zip.finish();
            return new ExportedArchive(output.toByteArray(), safe(exam.name()) + "_All_Versions.zip");
        } catch (IOException exception) {
            throw new ExamExportException(ExamExportException.Reason.RENDER_FAILED, "Không thể tạo tệp ZIP các mã đề.");
        }
    }

    private ExportedPdf export(Exam exam, int versionCode, ExportType type, String token, Signer signer, Context context) {
        ExamVersion version = exam.versions().stream().filter(value -> value.versionCode() == versionCode)
                .findFirst().orElseThrow(() -> new NotFoundException("Exam version not found"));
        List<PreparedQuestion> prepared = prepare(version, token, context);
        byte[] body = render(exam, versionCode, type, signer == null ? Signer.NONE : signer, context, prepared);
        String suffix = type == ExportType.ANSWER_KEY ? "_Answer_Key" : "";
        String filename = safe(context.subject().code()) + "_" + safe(exam.name()) + "_" + versionCode + suffix + ".pdf";
        return new ExportedPdf(body, filename);
    }

    private Context context(Exam exam, String token) {
        ExportMetadataPort.Subject subject;
        try {
            subject = metadata.subject(exam.subjectId(), token);
        } catch (DomainException exception) {
            throw new ExamExportException(ExamExportException.Reason.SOURCE_UNAVAILABLE,
                    "Không lấy được thông tin môn học để xuất đề. Vui lòng thử lại.");
        }
        String faculty;
        try {
            faculty = metadata.facultyName(exam.facultyId());
        } catch (RuntimeException exception) {
            log.warn("Faculty metadata unavailable during exam export, falling back to faculty code: facultyId={}",
                    exam.facultyId());
            faculty = exam.facultyId();
        }
        String instructions = exam.templateId() == null ? null : templates.findById(exam.templateId())
                .map(ExamTemplate::instructions).map(String::trim).filter(value -> !value.isEmpty()).orElse(null);
        return new Context(subject, faculty == null ? "" : faculty, instructions, new HashMap<>(), new HashMap<>());
    }

    private List<PreparedQuestion> prepare(ExamVersion version, String token, Context context) {
        List<PreparedQuestion> result = new ArrayList<>();
        for (ExamQuestionReference reference : version.questions().stream()
                .sorted(Comparator.comparingInt(ExamQuestionReference::position)).toList()) {
            QuestionCatalogPort.QuestionDetails question = context.questions().computeIfAbsent(reference.questionId(),
                    id -> fetch(id, token));
            List<QuestionCatalogPort.Option> ordered = orderedOptions(reference, question);
            List<String> labels = new ArrayList<>();
            List<String> options = new ArrayList<>();
            List<byte[]> optionImages = new ArrayList<>();
            List<String> correct = new ArrayList<>();
            for (int index = 0; index < ordered.size(); index++) {
                String label = displayLabel(index + 1, reference.position());
                labels.add(label);
                options.add(plainText(ordered.get(index).content()).replace('\n', ' '));
                optionImages.add(image(ordered.get(index).imageUrl(), reference.position(), context));
                if (ordered.get(index).correct()) correct.add(label);
            }
            result.add(new PreparedQuestion(reference.position(), plainText(question.content()),
                    image(question.imageUrl(), reference.position(), context), labels, options, optionImages, correct));
        }
        return result;
    }

    /** Downloads an image once per export; a missing image fails the export rather than printing an incomplete exam. */
    private byte[] image(String url, int position, Context context) {
        if (url == null) return null;
        byte[] cached = context.images().get(url);
        if (cached != null) return cached;
        try {
            byte[] bytes = images.fetch(url);
            context.images().put(url, bytes);
            return bytes;
        } catch (IllegalArgumentException exception) {
            throw new ExamExportException(ExamExportException.Reason.INVALID_DATA,
                    "Ảnh của câu " + position + " không nằm trên kho ảnh của hệ thống. Hãy tải lại ảnh cho câu hỏi này.");
        } catch (DomainException exception) {
            throw new ExamExportException(ExamExportException.Reason.SOURCE_UNAVAILABLE,
                    "Không tải được ảnh của câu " + position + ". Vui lòng thử lại.");
        }
    }

    private QuestionCatalogPort.QuestionDetails fetch(UUID id, String token) {
        try {
            return questions.question(id, token);
        } catch (DomainException exception) {
            throw new ExamExportException(ExamExportException.Reason.SOURCE_UNAVAILABLE,
                    "Không lấy được nội dung câu hỏi từ ngân hàng câu hỏi. Vui lòng thử lại.");
        }
    }

    private List<QuestionCatalogPort.Option> orderedOptions(ExamQuestionReference reference,
                                                             QuestionCatalogPort.QuestionDetails question) {
        if (reference.options().isEmpty()) {
            return question.options().stream().sorted(Comparator.comparingInt(QuestionCatalogPort.Option::sortOrder)
                    .thenComparing(option -> option.id().toString())).toList();
        }
        Map<UUID, QuestionCatalogPort.Option> byId = new HashMap<>();
        question.options().forEach(option -> byId.put(option.id(), option));
        List<QuestionCatalogPort.Option> result = new ArrayList<>();
        for (ExamOptionReference mapping : reference.options().stream()
                .sorted(Comparator.comparingInt(ExamOptionReference::displayOrder)).toList()) {
            QuestionCatalogPort.Option option = byId.get(mapping.optionId());
            if (option == null) throw new ExamExportException(ExamExportException.Reason.INVALID_DATA,
                    "Một phương án của câu " + reference.position() + " không còn trong ngân hàng câu hỏi. "
                            + "Hãy tạo lại mã đề này.");
            result.add(option);
        }
        return result;
    }

    private byte[] render(Exam exam, int versionCode, ExportType type, Signer signer, Context context,
                          List<PreparedQuestion> prepared) {
        try (PDDocument document = new PDDocument(); ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            Composer composer = new Composer(document, Fonts.load(document));
            composer.header(type, exam, versionCode, context);
            if (type == ExportType.STUDENT_EXAM) {
                for (PreparedQuestion question : prepared) composer.question(question);
                composer.gap(6);
                composer.signature(signer, "----- HẾT -----");
            } else {
                for (PreparedQuestion question : prepared)
                    if (question.correct().isEmpty()) throw new ExamExportException(
                            ExamExportException.Reason.INVALID_DATA,
                            "Câu " + question.position() + " chưa có đáp án đúng nên không thể xuất đáp án.");
                composer.answerKey(prepared);
            }
            if (type == ExportType.ANSWER_KEY) composer.signature(signer, null);
            composer.finish(type == ExportType.ANSWER_KEY ? "Đáp án - Mã đề " + versionCode : "Mã đề " + versionCode);
            document.getDocumentInformation().setTitle(exam.name() + " - Mã đề " + versionCode);
            document.getDocumentInformation().setProducer("HAU Exam");
            document.save(output);
            return output.toByteArray();
        } catch (ExamExportException exception) {
            throw exception;
        } catch (IOException | RuntimeException exception) {
            log.error("Exam PDF rendering failed: examId={}, version={}, type={}, error={}",
                    exam.id(), versionCode, type, exception.getClass().getSimpleName());
            throw new ExamExportException(ExamExportException.Reason.RENDER_FAILED,
                    "Không thể tạo tệp PDF cho mã đề " + versionCode + ".");
        }
    }

    // ---------------------------------------------------------------------------------------------
    // Text helpers

    private static final Pattern NUMERIC_ENTITY = Pattern.compile("&#(x[0-9a-fA-F]{1,6}|[0-9]{1,7});");

    /** Converts editor HTML to plain text; paragraphs are separated by '\n'. */
    static String plainText(String html) {
        String value = html == null ? "" : html;
        value = value.replaceAll("(?i)<br\\s*/?>", "\n")
                .replaceAll("(?i)</(p|div|li|h[1-6]|tr|blockquote|pre)>", "\n")
                .replaceAll("(?i)<li[^>]*>", "• ")
                .replaceAll("<[^>]*>", " ");
        value = decodeEntities(value);
        value = Normalizer.normalize(value, Normalizer.Form.NFC)
                .replaceAll("[\\u200B-\\u200F\\u2060\\uFEFF\\u00AD]", "")
                .replace("\r", "\n")
                .replaceAll("[\\p{Cntrl}&&[^\\n]]", " ")
                .replaceAll("[\\p{Zs}]+", " ");
        StringJoiner lines = new StringJoiner("\n");
        for (String line : value.split("\n")) if (!line.isBlank()) lines.add(line.trim());
        return lines.toString();
    }

    private static String decodeEntities(String value) {
        Matcher matcher = NUMERIC_ENTITY.matcher(value);
        StringBuilder output = new StringBuilder();
        while (matcher.find()) {
            String digits = matcher.group(1);
            int codePoint;
            try {
                codePoint = digits.startsWith("x") || digits.startsWith("X")
                        ? Integer.parseInt(digits.substring(1), 16) : Integer.parseInt(digits);
            } catch (NumberFormatException exception) {
                codePoint = '?';
            }
            String replacement = Character.isValidCodePoint(codePoint) ? new String(Character.toChars(codePoint)) : "?";
            matcher.appendReplacement(output, Matcher.quoteReplacement(replacement));
        }
        matcher.appendTail(output);
        return output.toString().replace("&nbsp;", " ").replace("&lt;", "<").replace("&gt;", ">")
                .replace("&quot;", "\"").replace("&apos;", "'").replace("&amp;", "&");
    }

    private static String safe(String value) {
        String result = Normalizer.normalize(value == null ? "exam" : value, Normalizer.Form.NFD)
                .replaceAll("\\p{M}", "").replace('đ', 'd').replace('Đ', 'D')
                .replaceAll("[^A-Za-z0-9_-]+", "-").replaceAll("^-+|-+$", "");
        return result.isBlank() ? "exam" : result;
    }

    private static String displayLabel(int order, int position) {
        if (order < 1 || order > 26) throw new ExamExportException(ExamExportException.Reason.INVALID_DATA,
                "Câu " + position + " có quá nhiều phương án để in.");
        return String.valueOf((char) ('A' + order - 1));
    }

    private static String facultyHeading(String faculty) {
        String name = faculty == null ? "" : faculty.trim().replaceFirst("(?iu)^khoa\\s+", "");
        return name.isEmpty() ? "" : "KHOA " + name.toUpperCase(VI);
    }

    // ---------------------------------------------------------------------------------------------
    // Layout

    private enum Style { REGULAR, BOLD, ITALIC, BOLD_ITALIC }

    private record Segment(String text, Style style) { }

    private record Run(PDFont font, String text) { }

    /** Page composer: keeps the cursor and starts a new page when the next block does not fit. */
    private static final class Composer {
        private final PDDocument document;
        private final Fonts fonts;
        private PDPageContentStream out;
        private final Map<byte[], PDImageXObject> images = new IdentityHashMap<>();
        private float y;

        Composer(PDDocument document, Fonts fonts) {
            this.document = document;
            this.fonts = fonts;
        }

        static float leading(float size) { return size * 1.35f; }

        void newPage() throws IOException {
            if (out != null) out.close();
            PDPage page = new PDPage(PDRectangle.A4);
            document.addPage(page);
            out = new PDPageContentStream(document, page);
            y = PAGE_H - TOP;
        }

        /** Makes sure a block of the given height fits on the current page. */
        void ensure(float height) throws IOException {
            if (out == null || y - height < BOTTOM) newPage();
        }

        void gap(float amount) { y -= amount; }

        void header(ExportType type, Exam exam, int versionCode, Context context) throws IOException {
            newPage();
            float top = y;
            float leftWidth = WIDTH * 0.47f;
            float leftCenter = LEFT + leftWidth / 2;
            float rightX = LEFT + WIDTH * 0.52f;
            float rightWidth = LEFT + WIDTH - rightX;

            float left = top;
            for (String line : fonts.wrap(SCHOOL, Style.REGULAR, BODY, leftWidth)) {
                left -= leading(BODY);
                drawCentered(line, Style.REGULAR, BODY, leftCenter, left);
            }
            String faculty = facultyHeading(context.faculty());
            for (String line : faculty.isEmpty() ? List.<String>of() : fonts.wrap(faculty, Style.BOLD, BODY, leftWidth)) {
                left -= leading(BODY);
                drawCentered(line, Style.BOLD, BODY, leftCenter, left);
            }
            PDImageXObject logo = logo();
            if (logo != null) {
                float size = 58;
                left -= 8 + size;
                out.drawImage(logo, leftCenter - size / 2, left, size, size);
            }

            float right = top;
            String title = (type == ExportType.ANSWER_KEY ? "ĐÁP ÁN ĐỀ THI " : "ĐỀ THI ") + exam.name().trim().toUpperCase(VI);
            for (String line : fonts.wrap(title, Style.BOLD, BODY, rightWidth)) {
                right -= leading(BODY);
                draw(List.of(new Segment(line, Style.BOLD)), BODY, rightX, right);
            }
            right -= leading(BODY);
            draw(List.of(new Segment("Mã đề: ", Style.REGULAR), new Segment(String.valueOf(versionCode), Style.BOLD)),
                    BODY, rightX, right);
            for (String line : fonts.wrap("Môn thi: " + context.subject().name(), Style.REGULAR, BODY, rightWidth)) {
                right -= leading(BODY);
                draw(List.of(new Segment(line, Style.REGULAR)), BODY, rightX, right);
            }
            right -= leading(BODY);
            draw(List.of(new Segment("Thời gian làm bài: " + exam.durationMinutes() + " phút", Style.REGULAR)),
                    BODY, rightX, right);
            if (context.instructions() != null) {
                String note = context.instructions().replaceAll("\\s+", " ");
                if (!note.startsWith("(")) note = "(" + note + ")";
                for (String line : fonts.wrap(note, Style.ITALIC, BODY, rightWidth)) {
                    right -= leading(BODY);
                    draw(List.of(new Segment(line, Style.ITALIC)), BODY, rightX, right);
                }
            }
            y = Math.min(left, right) - 26;
        }

        void question(PreparedQuestion question) throws IOException {
            String prefix = "Câu " + question.position() + ": ";
            float prefixWidth = fonts.width(prefix, Style.BOLD, BODY);
            List<String> paragraphs = question.content().isEmpty() ? List.of("") : List.of(question.content().split("\n"));
            List<List<Segment>> lines = new ArrayList<>();
            for (int p = 0; p < paragraphs.size(); p++) {
                List<String> wrapped = p == 0
                        ? fonts.wrap(paragraphs.get(p), Style.REGULAR, BODY, WIDTH - prefixWidth, WIDTH)
                        : fonts.wrap(paragraphs.get(p), Style.REGULAR, BODY, WIDTH);
                for (int i = 0; i < wrapped.size(); i++) {
                    List<Segment> line = new ArrayList<>();
                    if (p == 0 && i == 0) line.add(new Segment(prefix, Style.BOLD));
                    line.add(new Segment(wrapped.get(i), Style.REGULAR));
                    lines.add(line);
                }
            }
            PlacedImage image = question.image() == null ? null
                    : place(question.image(), question.position(), WIDTH * 0.75f, QUESTION_IMAGE_MAX_HEIGHT);
            OptionLayout options = optionLayout(question);
            float lineHeight = leading(BODY);
            float imageHeight = image == null ? 0 : image.height() + IMAGE_GAP * 2;
            float total = lines.size() * lineHeight + imageHeight + options.height() + 8;
            if (total < PAGE_H - TOP - BOTTOM) ensure(total);
            for (List<Segment> line : lines) {
                ensure(lineHeight);
                y -= lineHeight;
                draw(line, BODY, LEFT, y);
            }
            if (image != null) drawImage(image, LEFT + (WIDTH - image.width()) / 2);
            drawOptions(options);
            y -= 8;
        }

        /** Draws an image below the cursor, moving to a new page first if it does not fit. */
        private void drawImage(PlacedImage image, float x) throws IOException {
            ensure(image.height() + IMAGE_GAP * 2);
            y -= IMAGE_GAP + image.height();
            out.drawImage(image.image(), x, y, image.width(), image.height());
            y -= IMAGE_GAP;
        }

        /** Scales an image (96 dpi) down to fit the box; small images keep their natural size. */
        private PlacedImage place(byte[] bytes, int position, float maxWidth, float maxHeight) {
            PDImageXObject image = images.computeIfAbsent(bytes, value -> {
                try {
                    return PDImageXObject.createFromByteArray(document, value, "question-image");
                } catch (IOException | RuntimeException exception) {
                    return null;
                }
            });
            if (image == null || image.getWidth() <= 0 || image.getHeight() <= 0)
                throw new ExamExportException(ExamExportException.Reason.INVALID_DATA,
                        "Ảnh của câu " + position + " có định dạng không hỗ trợ (chỉ in được JPG hoặc PNG).");
            float width = image.getWidth() * 0.75f;
            float height = image.getHeight() * 0.75f;
            float scale = Math.min(1f, Math.min(maxWidth / width, maxHeight / height));
            return new PlacedImage(image, width * scale, height * scale);
        }

        private OptionLayout optionLayout(PreparedQuestion question) throws IOException {
            float indent = 18;
            float available = WIDTH - indent;
            float widest = 0;
            for (int i = 0; i < question.options().size(); i++) {
                widest = Math.max(widest, fonts.width(question.labels().get(i) + ". ", Style.BOLD, BODY)
                        + fonts.width(question.options().get(i), Style.REGULAR, BODY));
            }
            int count = question.options().size();
            int columns = question.hasOptionImages() ? 1
                    : widest <= available / 4 - 10 && count >= 4 ? 4 : widest <= available / 2 - 12 ? 2 : 1;
            List<List<List<Segment>>> rows = new ArrayList<>();
            if (columns > 1) {
                for (int start = 0; start < count; start += columns) {
                    List<List<Segment>> row = new ArrayList<>();
                    for (int i = start; i < Math.min(count, start + columns); i++)
                        row.add(List.of(new Segment(question.labels().get(i) + ". ", Style.BOLD),
                                new Segment(question.options().get(i), Style.REGULAR)));
                    rows.add(row);
                }
                return new OptionLayout(indent, columns, false, rows, question.labels(), List.of(), List.of(),
                        List.of(), rows.size() * leading(BODY));
            }
            // Options with pictures are laid out as a grid (2 per row) with the picture under the text.
            boolean grid = question.hasOptionImages();
            columns = grid && count >= 2 ? 2 : 1;
            float cellWidth = available / columns;
            List<List<String>> wrapped = new ArrayList<>();
            List<PlacedImage> optionImages = new ArrayList<>();
            List<Float> cellHeights = new ArrayList<>();
            for (int i = 0; i < count; i++) {
                float labelWidth = fonts.width(question.labels().get(i) + ". ", Style.BOLD, BODY);
                float textWidth = cellWidth - labelWidth - (columns > 1 ? 12 : 0);
                List<String> lines = fonts.wrap(question.options().get(i), Style.REGULAR, BODY, textWidth);
                wrapped.add(lines);
                byte[] bytes = question.optionImages().get(i);
                PlacedImage image = bytes == null ? null : place(bytes, question.position(),
                        columns > 1 ? textWidth : textWidth * 0.6f, OPTION_IMAGE_MAX_HEIGHT);
                optionImages.add(image);
                cellHeights.add(lines.size() * leading(BODY) + (image == null ? 0 : image.height() + IMAGE_GAP * 2));
            }
            List<Float> rowHeights = new ArrayList<>();
            float height = 0;
            for (int start = 0; start < count; start += columns) {
                float row = 0;
                for (int i = start; i < Math.min(count, start + columns); i++) row = Math.max(row, cellHeights.get(i));
                rowHeights.add(row);
                height += row;
            }
            return new OptionLayout(indent, columns, grid, List.of(), question.labels(), wrapped, optionImages,
                    rowHeights, height);
        }

        private void drawOptions(OptionLayout layout) throws IOException {
            float lineHeight = leading(BODY);
            float x = LEFT + layout.indent();
            if (layout.grid()) {
                float cellWidth = (WIDTH - layout.indent()) / layout.columns();
                int count = layout.wrapped().size();
                for (int row = 0, start = 0; start < count; row++, start += layout.columns()) {
                    float rowHeight = layout.rowHeights().get(row);
                    ensure(rowHeight);
                    float rowTop = y;
                    for (int i = start; i < Math.min(count, start + layout.columns()); i++) {
                        y = rowTop;
                        drawOption(layout, i, x + (i - start) * cellWidth);
                    }
                    y = rowTop - rowHeight;
                }
                return;
            }
            if (layout.columns() > 1) {
                float columnWidth = (WIDTH - layout.indent()) / layout.columns();
                for (List<List<Segment>> row : layout.rows()) {
                    ensure(lineHeight);
                    y -= lineHeight;
                    for (int column = 0; column < row.size(); column++) draw(row.get(column), BODY, x + column * columnWidth, y);
                }
                return;
            }
            for (int i = 0; i < layout.wrapped().size(); i++) drawOption(layout, i, x);
        }

        /** One option: label, wrapped text (hanging indent) and its picture underneath, if any. */
        private void drawOption(OptionLayout layout, int index, float x) throws IOException {
            float lineHeight = leading(BODY);
            String label = layout.labels().get(index) + ". ";
            float labelWidth = fonts.width(label, Style.BOLD, BODY);
            List<String> lines = layout.wrapped().get(index);
            for (int line = 0; line < lines.size(); line++) {
                if (!layout.grid()) ensure(lineHeight);
                y -= lineHeight;
                if (line == 0) draw(List.of(new Segment(label, Style.BOLD), new Segment(lines.get(0), Style.REGULAR)), BODY, x, y);
                else draw(List.of(new Segment(lines.get(line), Style.REGULAR)), BODY, x + labelWidth, y);
            }
            PlacedImage image = layout.images().get(index);
            if (image == null) return;
            if (layout.grid()) {
                y -= IMAGE_GAP + image.height();
                out.drawImage(image.image(), x + labelWidth, y, image.width(), image.height());
                y -= IMAGE_GAP;
            } else {
                drawImage(image, x + labelWidth);
            }
        }

        void answerKey(List<PreparedQuestion> prepared) throws IOException {
            ensure(leading(13) * 2);
            y -= leading(13);
            drawCentered("BẢNG ĐÁP ÁN", Style.BOLD, 13, LEFT + WIDTH / 2, y);
            y -= 6;
            int columns = 4;
            float columnWidth = WIDTH / columns;
            float lineHeight = leading(BODY);
            for (int start = 0; start < prepared.size(); start += columns) {
                ensure(lineHeight);
                y -= lineHeight;
                for (int i = start; i < Math.min(prepared.size(), start + columns); i++) {
                    PreparedQuestion question = prepared.get(i);
                    draw(List.of(new Segment("Câu " + question.position() + ": ", Style.REGULAR),
                                    new Segment(String.join(", ", question.correct()), Style.BOLD)),
                            BODY, LEFT + (i - start) * columnWidth, y);
                }
            }
        }

        /** Signature block; the end marker ("HẾT") is kept on the same page so the signature never stands alone. */
        void signature(Signer signer, String endMarker) throws IOException {
            float columnWidth = WIDTH / 2;
            float center = LEFT + WIDTH * 0.75f;
            String signerText = signer.display();
            List<String> nameLines = signerText.isEmpty()
                    ? List.of("....................................................")
                    : fonts.wrap(signerText, Style.BOLD, BODY, columnWidth);
            float signingSpace = 66;
            float marker = endMarker == null ? 0 : leading(BODY);
            float block = marker + 24 + leading(BODY) + leading(11) + signingSpace + nameLines.size() * leading(BODY);
            ensure(block);
            if (endMarker != null) {
                y -= leading(BODY);
                drawCentered(endMarker, Style.BOLD, BODY, LEFT + WIDTH / 2, y);
            }
            y -= 24;
            y -= leading(BODY);
            drawCentered("TRƯỞNG KHOA", Style.BOLD, BODY, center, y);
            y -= leading(11);
            drawCentered("(Ký và ghi rõ họ tên)", Style.ITALIC, 11, center, y);
            y -= signingSpace;
            for (String line : nameLines) {
                y -= leading(BODY);
                drawCentered(line, signerText.isEmpty() ? Style.REGULAR : Style.BOLD, BODY, center, y);
            }
        }

        /** Closes the last page and stamps "version / page x of n" on every page. */
        void finish(String footerLabel) throws IOException {
            if (out != null) out.close();
            out = null;
            int total = document.getNumberOfPages();
            for (int index = 0; index < total; index++) {
                PDPage page = document.getPage(index);
                try (PDPageContentStream footer = new PDPageContentStream(document, page,
                        PDPageContentStream.AppendMode.APPEND, true, true)) {
                    String pageText = "Trang " + (index + 1) + "/" + total;
                    drawOn(footer, List.of(new Segment(footerLabel, Style.ITALIC)), 9, LEFT, 30);
                    drawOn(footer, List.of(new Segment(pageText, Style.ITALIC)), 9,
                            LEFT + WIDTH - fonts.width(pageText, Style.ITALIC, 9), 30);
                }
            }
        }

        private void drawCentered(String text, Style style, float size, float center, float baseline) throws IOException {
            draw(List.of(new Segment(text, style)), size, center - fonts.width(text, style, size) / 2, baseline);
        }

        private void draw(List<Segment> segments, float size, float x, float baseline) throws IOException {
            drawOn(out, segments, size, x, baseline);
        }

        private void drawOn(PDPageContentStream stream, List<Segment> segments, float size, float x, float baseline)
                throws IOException {
            List<Run> runs = new ArrayList<>();
            for (Segment segment : segments) runs.addAll(fonts.runs(segment.text(), segment.style()));
            if (runs.isEmpty()) return;
            stream.beginText();
            stream.newLineAtOffset(x, baseline);
            for (Run run : runs) {
                stream.setFont(run.font(), size);
                stream.showText(run.text());
            }
            stream.endText();
        }

        private PDImageXObject logo() {
            try (InputStream input = ExamPdfService.class.getResourceAsStream(LOGO_RESOURCE)) {
                if (input == null) return null;
                return PDImageXObject.createFromByteArray(document, input.readAllBytes(), "hau-logo.jpg");
            } catch (IOException exception) {
                log.warn("HAU logo could not be embedded in exam PDF: error={}", exception.getClass().getSimpleName());
                return null;
            }
        }
    }

    private record OptionLayout(float indent, int columns, boolean grid, List<List<List<Segment>>> rows,
                                List<String> labels, List<List<String>> wrapped, List<PlacedImage> images,
                                List<Float> rowHeights, float height) { }

    // ---------------------------------------------------------------------------------------------
    // Fonts

    /**
     * Serif family used for the exam (Times New Roman, Liberation Serif or DejaVu Serif) with fallback
     * fonts for characters the main family lacks. A character no font can draw is replaced instead of
     * failing the whole export.
     */
    private static final class Fonts {
        private static final String WINDOWS_FONTS = System.getenv("WINDIR") == null ? null
                : Path.of(System.getenv("WINDIR"), "Fonts").toString();
        private static final List<String[]> FAMILIES = families();
        private static final List<String> FALLBACKS = fallbacks();

        private final PDDocument document;
        private final Map<Style, PDFont> styles;
        private final List<Path> fallbackPaths;
        private final List<PDFont> fallbackFonts = new ArrayList<>();
        private int fallbacksTried;
        private final Map<PDFont, Map<Integer, Boolean>> support = new HashMap<>();

        private Fonts(PDDocument document, Map<Style, PDFont> styles, List<Path> fallbackPaths) {
            this.document = document;
            this.styles = styles;
            this.fallbackPaths = fallbackPaths;
        }

        static Fonts load(PDDocument document) throws IOException {
            List<Path> fallbackPaths = FALLBACKS.stream().map(Path::of).filter(Files::isRegularFile).toList();
            for (String[] family : FAMILIES) {
                Path regular = Path.of(family[0]);
                if (!Files.isRegularFile(regular)) continue;
                PDFont normal = PDType0Font.load(document, regular.toFile());
                PDFont bold = optional(document, family[1], normal);
                PDFont italic = optional(document, family[2], normal);
                PDFont boldItalic = optional(document, family[3], bold);
                Map<Style, PDFont> styles = new EnumMap<>(Style.class);
                styles.put(Style.REGULAR, normal);
                styles.put(Style.BOLD, bold);
                styles.put(Style.ITALIC, italic);
                styles.put(Style.BOLD_ITALIC, boldItalic);
                return new Fonts(document, styles, fallbackPaths.stream()
                        .filter(path -> !path.equals(regular)).toList());
            }
            log.warn("No Unicode serif font found for exam PDF; Vietnamese diacritics will be simplified");
            Map<Style, PDFont> styles = new EnumMap<>(Style.class);
            styles.put(Style.REGULAR, new PDType1Font(Standard14Fonts.FontName.TIMES_ROMAN));
            styles.put(Style.BOLD, new PDType1Font(Standard14Fonts.FontName.TIMES_BOLD));
            styles.put(Style.ITALIC, new PDType1Font(Standard14Fonts.FontName.TIMES_ITALIC));
            styles.put(Style.BOLD_ITALIC, new PDType1Font(Standard14Fonts.FontName.TIMES_BOLD_ITALIC));
            return new Fonts(document, styles, fallbackPaths);
        }

        private static PDFont optional(PDDocument document, String path, PDFont fallback) throws IOException {
            if (path == null || !Files.isRegularFile(Path.of(path))) return fallback;
            return PDType0Font.load(document, Path.of(path).toFile());
        }

        private static List<String[]> families() {
            List<String[]> result = new ArrayList<>();
            if (WINDOWS_FONTS != null) result.add(new String[]{
                    WINDOWS_FONTS + "/times.ttf", WINDOWS_FONTS + "/timesbd.ttf",
                    WINDOWS_FONTS + "/timesi.ttf", WINDOWS_FONTS + "/timesbi.ttf"});
            String liberation = "/usr/share/fonts/truetype/liberation/LiberationSerif-";
            result.add(new String[]{liberation + "Regular.ttf", liberation + "Bold.ttf",
                    liberation + "Italic.ttf", liberation + "BoldItalic.ttf"});
            String dejavu = "/usr/share/fonts/truetype/dejavu/DejaVuSerif";
            result.add(new String[]{dejavu + ".ttf", dejavu + "-Bold.ttf", dejavu + "-Italic.ttf", dejavu + "-BoldItalic.ttf"});
            String dejavuSans = "/usr/share/fonts/truetype/dejavu/DejaVuSans";
            result.add(new String[]{dejavuSans + ".ttf", dejavuSans + "-Bold.ttf",
                    dejavuSans + "-Oblique.ttf", dejavuSans + "-BoldOblique.ttf"});
            return result;
        }

        private static List<String> fallbacks() {
            List<String> result = new ArrayList<>();
            if (WINDOWS_FONTS != null) {
                result.add(WINDOWS_FONTS + "/arial.ttf");
                result.add(WINDOWS_FONTS + "/seguisym.ttf");
                result.add(WINDOWS_FONTS + "/cambria.ttc");
            }
            result.add("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf");
            result.add("/usr/share/fonts/truetype/freefont/FreeSerif.ttf");
            return result.stream().filter(path -> path.endsWith(".ttf")).toList();
        }

        float width(String text, Style style, float size) throws IOException {
            float total = 0;
            for (Run run : runs(text, style)) total += run.font().getStringWidth(run.text()) / 1000 * size;
            return total;
        }

        List<String> wrap(String text, Style style, float size, float width) throws IOException {
            return wrap(text, style, size, width, width);
        }

        /** Greedy word wrap; the first line may be narrower (e.g. after "Câu 1: "). */
        List<String> wrap(String text, Style style, float size, float firstWidth, float width) throws IOException {
            List<String> lines = new ArrayList<>();
            if (text == null || text.isBlank()) return new ArrayList<>(List.of(""));
            StringBuilder current = new StringBuilder();
            for (String word : text.trim().split(" +")) {
                float limit = lines.isEmpty() ? firstWidth : width;
                String candidate = current.isEmpty() ? word : current + " " + word;
                if (width(candidate, style, size) <= limit) {
                    current.setLength(0);
                    current.append(candidate);
                    continue;
                }
                if (!current.isEmpty()) {
                    lines.add(current.toString());
                    current.setLength(0);
                    limit = width;
                }
                // A single word longer than the line is split by characters.
                String remaining = word;
                while (width(remaining, style, size) > limit && remaining.length() > 1) {
                    int cut = remaining.length() - 1;
                    while (cut > 1 && width(remaining.substring(0, cut), style, size) > limit) cut--;
                    lines.add(remaining.substring(0, cut));
                    remaining = remaining.substring(cut);
                    limit = width;
                }
                current.append(remaining);
            }
            if (!current.isEmpty()) lines.add(current.toString());
            return lines;
        }

        /** Splits text into runs that the chosen font (or a fallback font) can actually encode. */
        List<Run> runs(String text, Style style) throws IOException {
            PDFont primary = styles.get(style);
            List<Run> runs = new ArrayList<>();
            StringBuilder current = new StringBuilder();
            PDFont currentFont = null;
            for (int index = 0; index < text.length(); ) {
                int codePoint = text.codePointAt(index);
                index += Character.charCount(codePoint);
                String character = new String(Character.toChars(codePoint));
                PDFont font = pick(primary, codePoint);
                if (font == null) {
                    character = substitute(codePoint);
                    font = pick(primary, character.codePointAt(0));
                    if (font == null) continue;
                }
                if (font != currentFont && !current.isEmpty()) {
                    runs.add(new Run(currentFont, current.toString()));
                    current.setLength(0);
                }
                currentFont = font;
                current.append(character);
            }
            if (!current.isEmpty()) runs.add(new Run(currentFont, current.toString()));
            return runs;
        }

        private PDFont pick(PDFont primary, int codePoint) {
            if (supports(primary, codePoint)) return primary;
            for (int index = 0; ; index++) {
                PDFont fallback = fallback(index);
                if (fallback == null) return null;
                if (supports(fallback, codePoint)) return fallback;
            }
        }

        private PDFont fallback(int index) {
            while (fallbackFonts.size() <= index && fallbacksTried < fallbackPaths.size()) {
                Path path = fallbackPaths.get(fallbacksTried++);
                try {
                    fallbackFonts.add(PDType0Font.load(document, path.toFile()));
                } catch (IOException | RuntimeException exception) {
                    log.warn("Fallback font could not be loaded for exam PDF: font={}", path.getFileName());
                }
            }
            return index < fallbackFonts.size() ? fallbackFonts.get(index) : null;
        }

        private boolean supports(PDFont font, int codePoint) {
            return support.computeIfAbsent(font, key -> new HashMap<>()).computeIfAbsent(codePoint, value -> {
                try {
                    font.encode(new String(Character.toChars(value)));
                    return true;
                } catch (IOException | RuntimeException exception) {
                    return false;
                }
            });
        }

        private static String substitute(int codePoint) {
            if (codePoint == 'Đ') return "D";
            if (codePoint == 'đ') return "d";
            String base = Normalizer.normalize(new String(Character.toChars(codePoint)), Normalizer.Form.NFD)
                    .replaceAll("\\p{M}", "");
            return !base.isEmpty() && base.codePointAt(0) != codePoint ? base : "?";
        }
    }

    // ---------------------------------------------------------------------------------------------
    // Types

    public enum ExportType { STUDENT_EXAM, ANSWER_KEY }

    /** Head of faculty printed under the signature space; both parts are optional. */
    public record Signer(String title, String name) {
        public static final Signer NONE = new Signer(null, null);

        public Signer {
            title = normalize(title);
            name = normalize(name);
            if (title != null && title.length() > MAX_SIGNER_TITLE)
                throw new IllegalArgumentException("Học vị tối đa " + MAX_SIGNER_TITLE + " ký tự");
            if (name != null && name.length() > MAX_SIGNER_NAME)
                throw new IllegalArgumentException("Họ tên trưởng khoa tối đa " + MAX_SIGNER_NAME + " ký tự");
        }

        String display() {
            if (name == null) return "";
            return title == null ? name : title + " " + name;
        }

        private static String normalize(String value) {
            if (value == null) return null;
            String trimmed = value.replaceAll("[\\p{Cntrl}]", " ").replaceAll("\\s+", " ").trim();
            return trimmed.isEmpty() ? null : trimmed;
        }
    }

    private record Context(ExportMetadataPort.Subject subject, String faculty, String instructions,
                           Map<UUID, QuestionCatalogPort.QuestionDetails> questions, Map<String, byte[]> images) { }

    /** Question ready for layout; image bytes are null when there is no image. */
    private record PreparedQuestion(int position, String content, byte[] image, List<String> labels,
                                    List<String> options, List<byte[]> optionImages, List<String> correct) {
        boolean hasOptionImages() {
            return optionImages.stream().anyMatch(Objects::nonNull);
        }
    }

    private record PlacedImage(PDImageXObject image, float width, float height) { }

    public record ExportedPdf(byte[] bytes, String filename) { }

    public record ExportedArchive(byte[] bytes, String filename) { }
}
