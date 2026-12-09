package com.aiservice.application.service;

import java.text.Normalizer;
import java.util.*;

/** Deterministic lexical facet coverage with redundancy penalty; not a neural retriever. */
public final class CoverageRetriever {
    private CoverageRetriever() { }
    public record Hit(int index, double relevance, double marginalGain) { }

    public static List<Hit> select(List<String> passages, String query, int limit) {
        if (limit < 1 || limit > 20) throw new IllegalArgumentException("Invalid retrieval depth");
        List<Map<String, Double>> vectors = new ArrayList<>();
        List<List<String>> corpus = passages.stream().map(CoverageRetriever::terms).toList();
        Map<String, Integer> frequencies = new HashMap<>();
        for (var tokens : corpus) for (String token : new HashSet<>(tokens)) frequencies.merge(token, 1, Integer::sum);
        for (var tokens : corpus) vectors.add(vector(tokens, frequencies, corpus.size()));
        List<Map<String, Double>> facets = Arrays.stream(query.split("[;；\\n]+"))
                .filter(s -> !s.isBlank()).limit(20)
                .map(s -> vector(terms(s), frequencies, corpus.size())).toList();
        if (facets.isEmpty()) throw new IllegalArgumentException("Retrieval intent is required");
        double[] covered = new double[facets.size()];
        List<Hit> selected = new ArrayList<>();
        Set<Integer> used = new HashSet<>();
        while (selected.size() < Math.min(limit, passages.size())) {
            Hit best = null;
            for (int i = 0; i < vectors.size(); i++) {
                if (used.contains(i)) continue;
                double gain = 0, relevance = 0, redundancy = 0;
                for (int f = 0; f < facets.size(); f++) {
                    double similarity = cosine(facets.get(f), vectors.get(i));
                    relevance = Math.max(relevance, similarity);
                    gain += Math.max(0, similarity - covered[f]) / facets.size();
                }
                if (relevance <= 0) continue;
                for (Hit hit : selected) redundancy = Math.max(redundancy, cosine(vectors.get(i), vectors.get(hit.index())));
                double utility = 0.75 * gain + 0.25 * relevance - 0.25 * redundancy;
                if (utility <= 0) continue;
                if (best == null || utility > best.marginalGain()) best = new Hit(i, relevance, utility);
            }
            if (best == null) break;
            selected.add(best);
            used.add(best.index());
            for (int f = 0; f < facets.size(); f++) covered[f] = Math.max(covered[f], cosine(facets.get(f), vectors.get(best.index())));
        }
        return List.copyOf(selected);
    }

    private static List<String> terms(String text) {
        String[] tokens = Normalizer.normalize(text, Normalizer.Form.NFC).toLowerCase(Locale.ROOT)
                .split("[^\\p{L}\\p{N}]+");
        List<String> features = new ArrayList<>();
        String previous = null;
        for (String token : tokens) {
            if (token.isBlank()) continue;
            features.add("u:" + token);
            if (previous != null) features.add("b:" + previous + " " + token);
            previous = token;
        }
        return features;
    }

    private static Map<String, Double> vector(List<String> tokens, Map<String, Integer> df, int count) {
        Map<String, Double> result = new HashMap<>();
        for (String token : tokens) result.merge(token, 1.0, Double::sum);
        result.replaceAll((term, tf) -> (1 + Math.log(tf)) * (1 + Math.log((count + 1.0) / (df.getOrDefault(term, 0) + 1.0))));
        double norm = Math.sqrt(result.values().stream().mapToDouble(v -> v * v).sum());
        if (norm > 0) result.replaceAll((term, value) -> value / norm);
        return result;
    }

    private static double cosine(Map<String, Double> left, Map<String, Double> right) {
        return left.entrySet().stream().mapToDouble(e -> e.getValue() * right.getOrDefault(e.getKey(), 0.0)).sum();
    }
}
