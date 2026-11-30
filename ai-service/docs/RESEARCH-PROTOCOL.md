# Vietnamese MCQ evidence coverage and behavioral validation

## Research question

Does selecting passages that cover several specified course concepts, combined with provenance requirements and blinded answer reconstruction, improve expert-accepted Vietnamese MCQs per attempted job and reduce reviewer correction time?

This question is more specific than comparing GPT with Gemini or claiming that RAG is better than no context. The unit is a source-concept task, paired across conditions. The contribution is conditional on measurement, not the mere combination of known techniques.

## Implemented conditions

- Existing RAG: fixed overlapping whitespace windows and hashed cosine ranking.
- BM25 RAG: lexical baseline, unchanged window segmentation.
- Coverage RAG: document-local TF-IDF over Unicode unigrams and adjacent bigrams; multiple query facets separated by semicolon/newline; greedy coverage selection penalizing overlap with already selected passages. Accented Vietnamese is NFC-normalized and preserved. This is lexical, not neural or Vietnamese word segmentation.
- Evidence RAG: existing retrieval plus located quotation and complete option rationales.
- Audited RAG: evidence RAG plus three solver calls per question: supplied evidence, no evidence, and cyclic option rotation. Maximum three generated items, at most nine solver calls after the generation call. Reports are persisted inside the structured AI result and displayed on the AI result page.

Coverage utility for candidate passage p is 0.75 times its average incremental facet coverage, plus 0.25 times maximum facet relevance, minus 0.25 times maximum cosine similarity to an already selected passage. Stop at depth k or when no candidate has positive utility. Coefficients are provisional engineering settings, not tuned or validated research parameters. No lexical overlap yields a controlled invalid-context failure, not arbitrary passages.

The two new retrieval and audit conditions remain separate to avoid confounding; a fully crossed selector/validator experiment is NOT yet implemented. No claim of superiority is supported by unit tests. A later factorial API must separate retriever, segmenter, and validator switches before running final ablations.

## Interpretation

Solver prompts omit correctAnswer, explanations, evidenceQuote and all rationales. Rotated answers are mapped back to original option content. Agreement with a generated key is not proof that the key is correct. No-context correctness is a memory/answerability diagnostic, not proof that retrieval was ignored. One rotation is not a comprehensive order-bias estimate. The same runtime model is used by the current provider resolver; this is not an independent cross-provider jury. Freeze settings during experiments. The trace records generation metadata, not a separate model snapshot for every probe.

Malformed solver JSON fails the job. Provider exceptions use existing retry handling. Retries may repeat paid calls; per-call caching/checkpointing is not implemented. Audit calls currently use the existing job transaction boundary. Keep the audit bounded and measure overhead before wider use.

## Required empirical study

1. Freeze source documents, extraction version, model IDs, prompts and time window.
2. Label sufficient passages and target concepts independently before generation.
3. Measure retrieval coverage, redundancy and context characters with fixed depth and with matched context budgets.
4. Compare baseline vs coverage without changing the validation rule. Compare baseline vs evidence vs audited mode without changing retrieval.
5. Blind experts to condition. Score answer support, semantic uniqueness, distractor plausibility, syllabus relevance and correction time.
6. Report attempted jobs, rejected batches, accepted usable items, latency and calls. A filter that rejects everything must not appear successful.
7. Bootstrap by source document; preserve pairs. Publish negative outcomes and uncertainty.

No real paired GPT/Gemini experiment has been performed by these changes. Deterministic test fixtures are not empirical evidence.

## Prior work and boundaries

- Vietnamese retrieval benchmark spanning multiple paradigms: https://aclanthology.org/2026.findings-eacl.110/
- Late chunking requires contextual token embeddings before pooling; NOT implemented by our lexical selector: https://arxiv.org/abs/2409.04701
- Option-order sensitivity: https://aclanthology.org/2024.findings-naacl.130/
- Context-faithful prompting and abstention: https://aclanthology.org/2023.findings-emnlp.968/
- Retrieval-augmented distractor pretraining: https://aclanthology.org/2024.findings-acl.655/

These sources preclude claims that hybrid retrieval, context sensitivity, answer permutation or distractor grounding were invented here. A defensible claim would concern their measured behavior for Vietnamese course MCQ authoring under a reproducible protocol.

## Originality and detector status

Literature positioning and citation review: performed for the sources above. Corpus-wide plagiarism similarity: not performed. Turnitin/iThenticate: no report obtained. AI text detector: no report obtained. No pass percentage is claimed. Do not upload unpublished manuscripts to third-party detection services without the author's choice of service and authorization. Simulated result tables must not be submitted as measurements.
