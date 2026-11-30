# Evidence-constrained generation

Opt-in `contextMode=EVIDENCE_RAG` uses the same retrieval and chunking as the existing RAG arm. This holds retrieval constant while studying the effect of output constraints. It requires the same source document and retrieval intent as RAG. Other request parameters and role/faculty authorization are unchanged.

Each generated question must contain `evidenceQuote` and `optionRationales: [{label, reason}]`. The selected source passages are passed to the existing GPT/Gemini provider adapter. Backend checks require a quote of at least 20 normalized characters inside one selected passage, four distinct option texts, labels A/B/C/D, and four nonempty rationales covering those labels. Validation failure uses the existing INVALID_AI_OUTPUT failure path, with no successful result publication or question import.

The threshold 20 is an engineering guard against empty/trivial citations, not a validated scientific threshold. NFC and whitespace normalization preserve Vietnamese accents. Citation presence does not establish entailment. Rationale presence does not establish distractor falsity or plausibility. This version does not implement semantic verification, repair loops, BM25, heading-aware extraction, or a second model as judge.

Trace method is `LOCAL_HASH_COSINE_EVIDENCE_V1`; context mode distinguishes this arm. Extra evidence fields remain in AI structured results; the normal Question Service import may not display these fields. Reviewers must inspect the AI result when scoring provenance. No database migration is required because trace context mode/method are strings and structured results are JSON.

## Evaluation

Compare existing RAG vs evidence-constrained RAG on the same document/concept, model version, retrieval query, chunking, top-k, and requested count. Report all failures, not only surviving outputs. Primary outcome: expert-supported, uniquely answerable items per attempted generation. Secondary: fabricated-quote rate, expert distractor validity, reviewer correction time, latency, and rejected-batch rate. An entire invalid batch currently fails; report this cost explicitly.

Before claiming algorithmic novelty, implement and evaluate BM25 plus heading-based passages as a separate strong baseline. Existing hashed retrieval is weaker than that baseline and cannot establish superiority. Add ablations for citation-only and rationale-only constraints before attributing any gain to the complete method.

## Prior work

- Yu et al. 2024, retrieval augmented pretraining and knowledge graphs for distractors: https://aclanthology.org/2024.findings-acl.655/
- Yu et al. 2024, TF distractor generation and retrieval-based evaluation: https://aclanthology.org/2024.inlg-main.16/
- Benedetto et al. 2025, distractor evaluation survey: https://aclanthology.org/2025.bea-1.5/
- Self-RAG, retrieval and self-reflection: https://proceedings.iclr.cc/paper_files/paper/2024/hash/25f7be9694d7b32d5cc670927b8091e1-Abstract-Conference.html

This is a testable system extension, not a claim to have invented retrieval, citations, or distractor explanations.
