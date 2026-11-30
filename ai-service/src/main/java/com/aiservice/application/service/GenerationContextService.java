package com.aiservice.application.service;

import com.aiservice.application.model.GenerationTrace;
import com.aiservice.application.model.GenerationTrace.RetrievedChunk;
import com.aiservice.domain.model.GenerationContextMode;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import org.springframework.stereotype.Service;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@Service
public class GenerationContextService {
    static final String RETRIEVAL_METHOD = "LOCAL_HASH_COSINE_V1";
    private static final int VECTOR_DIMENSION = 256;
    private final ObjectMapper mapper;

    public GenerationContextService(ObjectMapper mapper) {
        this.mapper = mapper;
    }

    public PreparedContext prepare(UUID jobId, String documentText, String requestJson,
                                   String provider, String model, Instant now) {
        JsonNode request = parse(requestJson);
        GenerationContextMode mode = mode(request.path("contextMode").asString(null), documentText);
        int chunkSize = bounded(request.path("chunkSize").asInt(500), 100, 2000, "chunkSize");
        int overlap = bounded(request.path("chunkOverlap").asInt(80), 0, chunkSize - 1, "chunkOverlap");
        int topK = bounded(request.path("retrievalTopK").asInt(3), 1, 20, "retrievalTopK");
        String source = documentText == null ? "" : documentText.trim();

        if (mode == GenerationContextMode.NO_CONTEXT) {
            return result(jobId, mode, "NONE", provider, model, chunkSize, overlap, topK,
                    source.length(), List.of(), "", now);
        }
        if (source.isBlank()) {
            throw new IllegalArgumentException("Selected context mode requires a source document");
        }
        if (mode == GenerationContextMode.FULL_DOCUMENT) {
            return result(jobId, mode, "FULL_DOCUMENT", provider, model, chunkSize, overlap, topK,
                    source.length(), List.of(new ScoredChunk(0, 1.0, source)), source, now);
        }

        String query = text(request, "retrievalQuery");
        if (query == null) query = text(request, "description");
        if (query == null) query = text(request, "additionalRequirements");
        if (query == null) {
            throw new IllegalArgumentException("RAG generation requires retrievalQuery or description");
        }
        List<String> chunks = chunks(source, chunkSize, overlap);
        double[] queryVector = vector(query);
        List<List<String>> bm25Corpus = mode == GenerationContextMode.BM25_RAG
                ? chunks.stream().map(this::terms).toList() : List.of();
        List<ScoredChunk> selected = new ArrayList<>();
        for (int index = 0; index < chunks.size(); index++) {
            String chunk = chunks.get(index);
            selected.add(new ScoredChunk(index, mode == GenerationContextMode.BM25_RAG
                    ? bm25(query, bm25Corpus.get(index), bm25Corpus) : cosine(queryVector, vector(chunk)), chunk));
        }
        selected.sort(Comparator.comparingDouble(ScoredChunk::score).reversed()
                .thenComparingInt(ScoredChunk::index));
        selected = selected.stream().limit(topK).toList();
        if (mode == GenerationContextMode.COVERAGE_RAG) {
            selected = CoverageRetriever.select(chunks, query, topK).stream()
                    .map(h -> new ScoredChunk(h.index(), h.relevance(), chunks.get(h.index()))).toList();
            if (selected.isEmpty()) throw new IllegalArgumentException("No lexically supported evidence found for the requested concepts");
        }
        StringBuilder context = new StringBuilder();
        for (ScoredChunk chunk : selected) {
            if (!context.isEmpty()) context.append("\n\n");
            context.append("[SOURCE_CHUNK_").append(chunk.index() + 1)
                    .append(" score=").append(String.format(Locale.ROOT, "%.4f", chunk.score()))
                    .append("]\n").append(chunk.text());
        }
        return result(jobId, mode, mode == GenerationContextMode.COVERAGE_RAG
                ? "TFIDF_FACET_COVERAGE_V1" : mode == GenerationContextMode.AUDITED_RAG
                ? "LOCAL_HASH_COSINE_AUDIT_V1" : mode == GenerationContextMode.EVIDENCE_RAG
                ? "LOCAL_HASH_COSINE_EVIDENCE_V1" : mode == GenerationContextMode.BM25_RAG
                    ? "BM25_K1_1_2_B_0_75_V1" : RETRIEVAL_METHOD, provider, model, chunkSize, overlap, topK,
                source.length(), selected, context.toString(), now, chunks.size());
    }

    private PreparedContext result(UUID jobId, GenerationContextMode mode, String method,
                                   String provider, String model, int chunkSize, int overlap, int topK,
                                   int sourceCharacters, List<ScoredChunk> selected, String context, Instant now) {
        int total = mode == GenerationContextMode.NO_CONTEXT ? 0 : selected.size();
        return result(jobId, mode, method, provider, model, chunkSize, overlap, topK,
                sourceCharacters, selected, context, now, total);
    }

    private PreparedContext result(UUID jobId, GenerationContextMode mode, String method,
                                   String provider, String model, int chunkSize, int overlap, int topK,
                                   int sourceCharacters, List<ScoredChunk> selected, String context,
                                   Instant now, int totalChunks) {
        List<RetrievedChunk> traceChunks = selected.stream()
                .map(chunk -> new RetrievedChunk(chunk.index(), round(chunk.score()), chunk.text().length()))
                .toList();
        GenerationTrace trace = new GenerationTrace(jobId, mode, method, provider, model, chunkSize,
                overlap, topK, totalChunks, selected.size(), sourceCharacters, context.length(),
                traceChunks, now);
        return new PreparedContext(context, trace);
    }

    private List<String> chunks(String source, int chunkSize, int overlap) {
        String[] tokens = source.split("\\s+");
        List<String> values = new ArrayList<>();
        int step = chunkSize - overlap;
        for (int start = 0; start < tokens.length; start += step) {
            int end = Math.min(tokens.length, start + chunkSize);
            values.add(String.join(" ", Arrays.copyOfRange(tokens, start, end)));
            if (end == tokens.length) break;
        }
        return values;
    }

    private List<String> terms(String value) {
        return Arrays.stream(java.text.Normalizer.normalize(value, java.text.Normalizer.Form.NFC)
                .toLowerCase(Locale.ROOT).split("[^\\p{L}\\p{N}]+"))
                .filter(t -> !t.isBlank()).toList();
    }

    private double bm25(String query, List<String> tokens, List<List<String>> documents) {
        double average = documents.stream().mapToInt(List::size).average().orElse(1);
        double score = 0;
        for (String term : new java.util.HashSet<>(terms(query))) {
            long frequency = tokens.stream().filter(term::equals).count();
            long df = documents.stream().filter(d -> d.contains(term)).count();
            double idf = Math.log(1 + (documents.size() - df + 0.5) / (df + 0.5));
            score += idf * frequency * 2.2 / (frequency + 1.2 * (0.25 + 0.75 * tokens.size() / Math.max(1, average)));
        }
        return score;
    }

    private double[] vector(String value) {
        double[] result = new double[VECTOR_DIMENSION];
        for (String token : value.toLowerCase(Locale.ROOT).split("[^\\p{L}\\p{N}]+")) {
            if (!token.isBlank()) result[Math.floorMod(token.hashCode(), result.length)]++;
        }
        double norm = Math.sqrt(Arrays.stream(result).map(number -> number * number).sum());
        if (norm > 0) for (int i = 0; i < result.length; i++) result[i] /= norm;
        return result;
    }

    private double cosine(double[] left, double[] right) {
        double score = 0;
        for (int i = 0; i < left.length; i++) score += left[i] * right[i];
        return score;
    }

    private JsonNode parse(String json) {
        try {
            return json == null ? mapper.createObjectNode() : mapper.readTree(json);
        } catch (Exception exception) {
            throw new IllegalArgumentException("Invalid generation request JSON", exception);
        }
    }

    private GenerationContextMode mode(String value, String documentText) {
        if (value == null || value.isBlank()) {
            return documentText == null || documentText.isBlank()
                    ? GenerationContextMode.NO_CONTEXT : GenerationContextMode.FULL_DOCUMENT;
        }
        try {
            return GenerationContextMode.valueOf(value);
        } catch (IllegalArgumentException exception) {
            throw new IllegalArgumentException("Unsupported contextMode", exception);
        }
    }

    private int bounded(int value, int minimum, int maximum, String field) {
        if (value < minimum || value > maximum) throw new IllegalArgumentException(field + " is out of range");
        return value;
    }

    private String text(JsonNode node, String field) {
        String value = node.path(field).asString(null);
        return value == null || value.isBlank() ? null : value.trim();
    }

    private double round(double value) {
        return Math.round(value * 1_000_000d) / 1_000_000d;
    }

    private record ScoredChunk(int index, double score, String text) { }
    public record PreparedContext(String sourceText, GenerationTrace trace) { }
}
