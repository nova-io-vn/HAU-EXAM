import com.aiservice.application.service.EvidenceContract;
import com.aiservice.application.service.GenerationContextService;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.apache.poi.xwpf.extractor.XWPFWordExtractor;
import org.apache.poi.xwpf.usermodel.XWPFDocument;
import org.apache.pdfbox.Loader;
import org.apache.pdfbox.text.PDFTextStripper;
import tools.jackson.databind.ObjectMapper;

class PrepareRagContexts {
    public static void main(String[] args) throws Exception {
        ObjectMapper mapper = new ObjectMapper();
        var retriever = new GenerationContextService(mapper);
        String history;
        try (var doc = new XWPFDocument(Files.newInputStream(Path.of(args[0])));
             var extractor = new XWPFWordExtractor(doc)) {
            history = extractor.getText();
        }
        Map<String, String> sources = new HashMap<>();
        sources.put("history", history);
        sources.put("notes", Files.readString(Path.of(args[1])));
        if (args.length == 6) {
            sources.put("math", pdf(args[4], 8, 11));
            sources.put("database", pdf(args[5], 103, 111));
        }
        var metadata = mapper.readTree(Files.readString(Path.of(args[2])));
        List<Map<String, Object>> cases = new ArrayList<>();
        for (var task : metadata.path("taskQueries")) {
            String query = task.path("query").asString();
            String source = sources.get(task.path("source").asString());
            for (String mode : List.of("NO_CONTEXT", "FULL_DOCUMENT", "RAG", "BM25_RAG", "COVERAGE_RAG", "EVIDENCE_RAG")) {
                String request = mapper.writeValueAsString(Map.of(
                        "contextMode", mode, "retrievalQuery", query, "chunkSize", 100,
                        "chunkOverlap", 15, "retrievalTopK", 2));
                var context = retriever.prepare(UUID.randomUUID(), source, request, "REPLAY", "REPLAY", Instant.now());
                cases.add(Map.of("task", task.path("id").asString(), "query", query,
                        "mode", mode, "context", context.sourceText(), "trace", context.trace()));
            }
        }
        mapper.writeValue(Path.of(args[3]).toFile(), Map.of("cases", cases,
                "sourceByDomain", sources,
                "evidenceInstructions", EvidenceContract.INSTRUCTIONS));
    }

    private static String pdf(String file, int start, int end) throws Exception {
        try (var document = Loader.loadPDF(Path.of(file).toFile())) {
            var stripper = new PDFTextStripper();
            stripper.setStartPage(start);
            stripper.setEndPage(end);
            return stripper.getText(document);
        }
    }
}
