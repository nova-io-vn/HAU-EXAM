package com.examservice.application;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

import com.examservice.application.port.out.ExamImagePort;
import com.examservice.application.port.out.ExamTemplateRepository;
import com.examservice.application.port.out.ExportMetadataPort;
import com.examservice.application.port.out.QuestionCatalogPort;
import com.examservice.application.service.ExamPdfService;
import com.examservice.application.service.ExamPdfService.ExportType;
import com.examservice.application.service.ExamPdfService.Signer;
import com.examservice.domain.exception.DomainException;
import com.examservice.domain.exception.ExamExportException;
import com.examservice.domain.exception.UpstreamServiceException;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import javax.imageio.ImageIO;
import org.apache.pdfbox.pdmodel.graphics.image.PDImageXObject;
import com.examservice.domain.model.*;
import java.io.ByteArrayInputStream;
import java.time.Instant;
import java.util.*;
import java.util.zip.ZipInputStream;
import org.apache.pdfbox.Loader;
import org.apache.pdfbox.text.PDFTextStripper;
import org.junit.jupiter.api.Test;

class ExamPdfServiceTest {
    private final QuestionCatalogPort questions = mock(QuestionCatalogPort.class);
    private final ExportMetadataPort metadata = mock(ExportMetadataPort.class);
    private final ExamTemplateRepository templates = mock(ExamTemplateRepository.class);
    private final ExamImagePort images = mock(ExamImagePort.class);
    private final ExamPdfService service = new ExamPdfService(questions, metadata, templates, images);

    ExamPdfServiceTest() {
        when(metadata.facultyName("CNTT")).thenReturn("Công nghệ thông tin");
        when(metadata.subject(any(), anyString())).thenReturn(new ExportMetadataPort.Subject("AI", "Trí tuệ nhân tạo"));
    }

    @Test
    void studentPdfHidesAnswersAndAnswerKeyUsesPersistedDisplayOrder() throws Exception {
        UUID questionId = UUID.randomUUID(), wrongA = UUID.randomUUID(), correct = UUID.randomUUID(), wrongC = UUID.randomUUID();
        when(questions.question(eq(questionId), anyString())).thenReturn(new QuestionCatalogPort.QuestionDetails(
                questionId, "SINGLE_CHOICE", "Thủ đô Việt Nam?", List.of(
                new QuestionCatalogPort.Option(wrongA, "A", "Huế", false, 1),
                new QuestionCatalogPort.Option(correct, "B", "Hà Nội", true, 2),
                new QuestionCatalogPort.Option(wrongC, "C", "Đà Nẵng", false, 3))));
        Exam exam = exam(questionId, List.of(
                new ExamOptionReference(UUID.randomUUID(), wrongC, 1),
                new ExamOptionReference(UUID.randomUUID(), wrongA, 2),
                new ExamOptionReference(UUID.randomUUID(), correct, 3)), null);

        String student = text(service.export(exam, 101, ExportType.STUDENT_EXAM, "token", Signer.NONE).bytes());
        String answer = text(service.export(exam, 101, ExportType.ANSWER_KEY, "token", Signer.NONE).bytes());

        assertTrue(student.contains("Mã đề: 101"));
        assertTrue(student.contains("Thủ đô Việt Nam?"));
        assertFalse(student.contains("Câu 1: C"));
        assertTrue(answer.contains("Câu 1: C"));
        assertTrue(answer.contains("ĐÁP ÁN ĐỀ THI"));
    }

    @Test
    void headerAndSignatureFollowTheUniversityLayout() throws Exception {
        UUID questionId = UUID.randomUUID(), optionId = UUID.randomUUID(), templateId = UUID.randomUUID();
        when(questions.question(any(), anyString())).thenReturn(new QuestionCatalogPort.QuestionDetails(questionId,
                "SINGLE_CHOICE", "Câu hỏi", List.of(new QuestionCatalogPort.Option(optionId, "A", "Đúng", true, 1))));
        when(templates.findById(templateId)).thenReturn(Optional.of(new ExamTemplate(templateId, "Mẫu", "CNTT",
                UUID.randomUUID(), "", "Sinh viên không được sử dụng tài liệu", UUID.randomUUID(), Instant.now(), Instant.now())));
        Exam exam = exam(questionId, List.of(new ExamOptionReference(UUID.randomUUID(), optionId, 1)), templateId);

        String pdf = text(service.export(exam, 101, ExportType.STUDENT_EXAM, "token",
                new Signer(" TS. ", " Nguyễn  Văn A ")).bytes());

        assertTrue(pdf.contains("TRƯỜNG ĐẠI HỌC KIẾN TRÚC HÀ NỘI"));
        assertTrue(pdf.contains("KHOA CÔNG NGHỆ THÔNG TIN"));
        assertTrue(pdf.contains("ĐỀ THI THI CUỐI KỲ"));
        assertTrue(pdf.contains("Môn thi: Trí tuệ nhân tạo"));
        assertTrue(pdf.contains("Thời gian làm bài: 60 phút"));
        assertTrue(pdf.contains("(Sinh viên không được sử dụng tài liệu)"));
        assertTrue(pdf.contains("TRƯỞNG KHOA"));
        assertTrue(pdf.contains("TS. Nguyễn Văn A"));
        assertTrue(pdf.contains("Trang 1/1"));
    }

    @Test
    void unsupportedCharactersAndEditorHtmlDoNotBreakTheExport() throws Exception {
        UUID questionId = UUID.randomUUID(), optionId = UUID.randomUUID();
        when(questions.question(any(), anyString())).thenReturn(new QuestionCatalogPort.QuestionDetails(questionId,
                "SINGLE_CHOICE", "<p>Giá trị​ của x &lt; 5 &amp; y&nbsp;&#8805; 2 😀 中文</p><p>Đoạn hai</p>",
                List.of(new QuestionCatalogPort.Option(optionId, "A", "<b>Đúng</b>", true, 1))));
        Exam exam = exam(questionId, List.of(new ExamOptionReference(UUID.randomUUID(), optionId, 1)), null);

        String pdf = text(service.export(exam, 101, ExportType.STUDENT_EXAM, "token", Signer.NONE).bytes());

        assertTrue(pdf.contains("x < 5 & y"));
        assertTrue(pdf.contains("Đoạn hai"));
        assertFalse(pdf.contains("&lt;"));
        assertFalse(pdf.contains("<p>"));
    }

    @Test
    void manyQuestionsFlowOntoNumberedPages() throws Exception {
        UUID optionId = UUID.randomUUID();
        List<ExamQuestionReference> references = new ArrayList<>();
        for (int i = 1; i <= 60; i++) {
            UUID id = UUID.randomUUID();
            when(questions.question(eq(id), anyString())).thenReturn(new QuestionCatalogPort.QuestionDetails(id,
                    "SINGLE_CHOICE", "Nội dung câu hỏi số " + i + " ".repeat(3) + "khá dài ".repeat(20),
                    List.of(new QuestionCatalogPort.Option(optionId, "A", "Phương án đúng", true, 1),
                            new QuestionCatalogPort.Option(UUID.randomUUID(), "B", "Sai", false, 2))));
            references.add(new ExamQuestionReference(UUID.randomUUID(), id, i, UUID.randomUUID(), List.of()));
        }
        ExamVersion version = new ExamVersion(UUID.randomUUID(), 101, 1L, UUID.randomUUID(), references, Instant.now());
        Exam exam = new Exam(UUID.randomUUID(), "Thi cuối kỳ", "AI-FINAL", 60, ExamStatus.ACTIVE, "CNTT",
                UUID.randomUUID(), UUID.randomUUID(), null, UUID.randomUUID(), List.of(version), Instant.now(), Instant.now());

        byte[] bytes = service.export(exam, 101, ExportType.STUDENT_EXAM, "token", Signer.NONE).bytes();
        try (var document = Loader.loadPDF(bytes)) {
            int pages = document.getNumberOfPages();
            assertTrue(pages > 1);
            String text = new PDFTextStripper().getText(document);
            assertTrue(text.contains("Trang " + pages + "/" + pages));
            assertTrue(text.contains("Câu 60:"));
        }
    }

    @Test
    void questionServiceFailureBecomesExportError() {
        UUID questionId = UUID.randomUUID(), optionId = UUID.randomUUID();
        when(questions.question(any(), anyString())).thenThrow(new DomainException("Question Service unavailable"));
        Exam exam = exam(questionId, List.of(new ExamOptionReference(UUID.randomUUID(), optionId, 1)), null);

        ExamExportException error = assertThrows(ExamExportException.class,
                () -> service.export(exam, 101, ExportType.STUDENT_EXAM, "token", Signer.NONE));
        assertEquals(ExamExportException.Reason.SOURCE_UNAVAILABLE, error.reason());
    }

    @Test
    void answerKeyWithoutCorrectOptionIsReportedAsInvalidData() {
        UUID questionId = UUID.randomUUID(), optionId = UUID.randomUUID();
        when(questions.question(any(), anyString())).thenReturn(new QuestionCatalogPort.QuestionDetails(questionId,
                "SINGLE_CHOICE", "Câu hỏi", List.of(new QuestionCatalogPort.Option(optionId, "A", "Sai", false, 1))));
        Exam exam = exam(questionId, List.of(new ExamOptionReference(UUID.randomUUID(), optionId, 1)), null);

        ExamExportException error = assertThrows(ExamExportException.class,
                () -> service.export(exam, 101, ExportType.ANSWER_KEY, "token", Signer.NONE));
        assertEquals(ExamExportException.Reason.INVALID_DATA, error.reason());
    }

    @Test
    void signerFieldsAreLengthLimited() {
        assertThrows(IllegalArgumentException.class, () -> new Signer("x".repeat(41), "A"));
        assertThrows(IllegalArgumentException.class, () -> new Signer("TS.", "x".repeat(121)));
    }

    @Test
    void exportAllCreatesOneDeterministicallyNamedPdfPerVersion() throws Exception {
        UUID questionId = UUID.randomUUID(), optionId = UUID.randomUUID();
        when(questions.question(any(), anyString())).thenReturn(new QuestionCatalogPort.QuestionDetails(questionId,
                "TRUE_FALSE", "Đúng?", List.of(new QuestionCatalogPort.Option(optionId, "A", "Đúng", true, 1))));
        Exam base = exam(questionId, List.of(new ExamOptionReference(UUID.randomUUID(), optionId, 1)), null);
        ExamVersion second = new ExamVersion(UUID.randomUUID(), 102, 2L, UUID.randomUUID(),
                base.versions().getFirst().questions(), Instant.now());
        Exam exam = new Exam(base.id(), base.name(), base.examCode(), base.durationMinutes(), base.status(),
                base.facultyId(), base.subjectId(), base.matrixId(), null, base.createdBy(), 101, 102,
                false, false, true, false, List.of(base.versions().getFirst(), second), Instant.now(), Instant.now());

        byte[] zip = service.exportAll(exam, ExportType.STUDENT_EXAM, "token", Signer.NONE).bytes();
        List<String> entries = new ArrayList<>();
        try (ZipInputStream input = new ZipInputStream(new ByteArrayInputStream(zip))) {
            for (var entry = input.getNextEntry(); entry != null; entry = input.getNextEntry()) entries.add(entry.getName());
        }
        assertEquals(2, entries.size());
        assertTrue(entries.stream().anyMatch(name -> name.endsWith("_101.pdf")));
        assertTrue(entries.stream().anyMatch(name -> name.endsWith("_102.pdf")));
        // The same question is shared by both versions: it is fetched once for the whole archive.
        verify(questions, times(1)).question(eq(questionId), anyString());
    }

    @Test
    void questionAndOptionImagesAreEmbedded() throws Exception {
        UUID questionId = UUID.randomUUID(), optionA = UUID.randomUUID(), optionB = UUID.randomUUID();
        String questionImage = "https://res.cloudinary.com/demo/image/upload/v1/q.png";
        String optionImage = "https://res.cloudinary.com/demo/image/upload/v1/a.jpg";
        when(questions.question(any(), anyString())).thenReturn(new QuestionCatalogPort.QuestionDetails(questionId,
                "SINGLE_CHOICE", "Quan sát hình và chọn đáp án", List.of(
                new QuestionCatalogPort.Option(optionA, "A", "Hình A", true, 1, optionImage),
                new QuestionCatalogPort.Option(optionB, "B", "Không hình", false, 2, null)), questionImage));
        when(images.fetch(questionImage)).thenReturn(png(400, 300));
        when(images.fetch(optionImage)).thenReturn(png(120, 80));
        Exam exam = exam(questionId, List.of(new ExamOptionReference(UUID.randomUUID(), optionA, 1),
                new ExamOptionReference(UUID.randomUUID(), optionB, 2)), null);

        byte[] pdf = service.export(exam, 101, ExportType.STUDENT_EXAM, "token", Signer.NONE).bytes();

        int imageCount = 0;
        try (var document = Loader.loadPDF(pdf)) {
            var resources = document.getPage(0).getResources();
            for (var name : resources.getXObjectNames())
                if (resources.getXObject(name) instanceof PDImageXObject) imageCount++;
        }
        assertEquals(3, imageCount); // logo + question image + option image
    }

    @Test
    void unavailableImageFailsTheExportWithTheQuestionNumber() {
        UUID questionId = UUID.randomUUID(), optionId = UUID.randomUUID();
        String url = "https://res.cloudinary.com/demo/image/upload/v1/q.jpg";
        when(questions.question(any(), anyString())).thenReturn(new QuestionCatalogPort.QuestionDetails(questionId,
                "SINGLE_CHOICE", "Câu hỏi", List.of(new QuestionCatalogPort.Option(optionId, "A", "Đúng", true, 1)), url));
        when(images.fetch(url)).thenThrow(new UpstreamServiceException("Image download failed"));
        Exam exam = exam(questionId, List.of(new ExamOptionReference(UUID.randomUUID(), optionId, 1)), null);

        ExamExportException error = assertThrows(ExamExportException.class,
                () -> service.export(exam, 101, ExportType.STUDENT_EXAM, "token", Signer.NONE));
        assertEquals(ExamExportException.Reason.SOURCE_UNAVAILABLE, error.reason());
        assertTrue(error.getMessage().contains("câu 1"));
    }

    @Test
    void unsupportedImageFormatIsReportedAsInvalidData() {
        UUID questionId = UUID.randomUUID(), optionId = UUID.randomUUID();
        String url = "https://res.cloudinary.com/demo/image/upload/v1/q.webp";
        when(questions.question(any(), anyString())).thenReturn(new QuestionCatalogPort.QuestionDetails(questionId,
                "SINGLE_CHOICE", "Câu hỏi", List.of(new QuestionCatalogPort.Option(optionId, "A", "Đúng", true, 1)), url));
        when(images.fetch(url)).thenReturn("not an image".getBytes());
        Exam exam = exam(questionId, List.of(new ExamOptionReference(UUID.randomUUID(), optionId, 1)), null);

        ExamExportException error = assertThrows(ExamExportException.class,
                () -> service.export(exam, 101, ExportType.STUDENT_EXAM, "token", Signer.NONE));
        assertEquals(ExamExportException.Reason.INVALID_DATA, error.reason());
    }

    private static byte[] png(int width, int height) throws Exception {
        BufferedImage image = new BufferedImage(width, height, BufferedImage.TYPE_INT_RGB);
        ByteArrayOutputStream output = new ByteArrayOutputStream();
        ImageIO.write(image, "png", output);
        return output.toByteArray();
    }

    private static Exam exam(UUID questionId, List<ExamOptionReference> mappings, UUID templateId) {
        UUID creator = UUID.randomUUID();
        ExamQuestionReference reference = new ExamQuestionReference(UUID.randomUUID(), questionId, 1,
                UUID.randomUUID(), mappings);
        ExamVersion version = new ExamVersion(UUID.randomUUID(), 101, 1L, creator, List.of(reference), Instant.now());
        return new Exam(UUID.randomUUID(), "Thi cuối kỳ", "AI-FINAL", 60, ExamStatus.ACTIVE, "CNTT",
                UUID.randomUUID(), UUID.randomUUID(), templateId, creator, 101, 101, false, true, true,
                false, List.of(version), Instant.now(), Instant.now());
    }

    private static String text(byte[] pdf) throws Exception {
        try (var document = Loader.loadPDF(pdf)) { return new PDFTextStripper().getText(document); }
    }
}
