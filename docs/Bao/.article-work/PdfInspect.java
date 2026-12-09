import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import javax.imageio.ImageIO;
import org.apache.pdfbox.Loader;
import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.rendering.ImageType;
import org.apache.pdfbox.rendering.PDFRenderer;
import org.apache.pdfbox.text.PDFTextStripper;

public class PdfInspect {
    public static void main(String[] args) throws Exception {
        File input = new File(args[0]);
        Path out = Path.of(args[1]);
        Files.createDirectories(out);
        try (PDDocument document = Loader.loadPDF(input)) {
            System.out.println("pages=" + document.getNumberOfPages());
            for (int i = 0; i < document.getNumberOfPages(); i++) {
                var box = document.getPage(i).getMediaBox();
                System.out.printf("page=%d width=%.2f height=%.2f%n", i + 1, box.getWidth(), box.getHeight());
            }
            PDFTextStripper stripper = new PDFTextStripper();
            Files.writeString(out.resolve("sample.txt"), stripper.getText(document));
            PDFRenderer renderer = new PDFRenderer(document);
            for (int i = 0; i < document.getNumberOfPages(); i++) {
                var image = renderer.renderImageWithDPI(i, 144, ImageType.RGB);
                ImageIO.write(image, "png", out.resolve(String.format("sample-page-%02d.png", i + 1)).toFile());
            }
        }
    }
}
