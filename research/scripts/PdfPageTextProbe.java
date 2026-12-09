import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import org.apache.pdfbox.Loader;
import org.apache.pdfbox.text.PDFTextStripper;

class PdfPageTextProbe {
    public static void main(String[] arguments) throws Exception {
        Path input = Path.of(arguments[0]);
        Path output = Path.of(arguments[1]);
        Files.createDirectories(output);
        try (var document = Loader.loadPDF(input.toFile())) {
            for (int i = 2; i < arguments.length; i++) {
                int physicalPage = Integer.parseInt(arguments[i]);
                if (physicalPage < 1 || physicalPage > document.getNumberOfPages()) {
                    throw new IllegalArgumentException("Page outside the PDF: " + physicalPage);
                }
                var extractor = new PDFTextStripper();
                extractor.setStartPage(physicalPage);
                extractor.setEndPage(physicalPage);
                Files.writeString(output.resolve(physicalPage + ".txt"), extractor.getText(document), StandardCharsets.UTF_8);
            }
        }
    }
}
