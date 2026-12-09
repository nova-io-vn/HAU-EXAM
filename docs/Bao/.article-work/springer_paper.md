ABSTRACT:Automatic multiple-choice question generation can reduce the effort required to build assessment banks, but a fluent item is not necessarily correct, answerable, or supported by the teaching material. This paper presents an implementation-grounded protocol for evaluating Retrieval-Augmented Generation (RAG) for Vietnamese multiple-choice question generation in HAU Exam. The platform supports runtime selection between OpenAI GPT models and Google Gemini models, as well as three context strategies: No source context, Full document context, and RAG. Its current reproducible RAG baseline segments extracted text by token count, maps Unicode letter and digit tokens into a 256-dimensional hash vector, ranks chunks by cosine similarity, and supplies the top-k chunks to the selected generator. A job-linked trace records context mode, retrieval method, provider, model, chunk size, overlap, top-k, source and context lengths, and selected-chunk scores. Generated objects are schema-validated, imported through an idempotent event flow, and remain drafts until faculty review. The proposed experiment treats model family and context strategy as separate factors, comparing GPT and Gemini under matched document, prompt, taxonomy, and decoding conditions. It evaluates retrieval, structural validity, grounding, educational item quality, reviewer agreement, and operational cost. A clearly labeled simulated example is provided only to demonstrate result reporting; it is not an observed system result and must be replaced before submission.
KEYWORDS:Retrieval-Augmented Generation, multiple-choice question generation, Vietnamese educational materials, educational assessment, reproducible AI systems, microservices.

# 1 Introduction

Constructing a reliable multiple-choice question (MCQ) bank is labor intensive. A subject specialist must identify assessable knowledge, write a stem that is complete and unambiguous, provide one defensible answer, design plausible distractors, assign a suitable difficulty, and check that the item belongs to the intended subject, chapter, and topic. The process is especially demanding when course materials are heterogeneous and when a question bank is expected to support later matrix-based exam generation. Large language models can accelerate drafting, yet they can also introduce unsupported claims, merge concepts from unrelated chapters, or produce options that make the keyed answer obvious. Fluency therefore cannot be used as a proxy for educational validity.

RAG offers a practical way to condition generation on retrieved evidence instead of relying only on the model's parametric memory [1]. The central research problem is not whether a retriever can be connected to a generator, but whether retrieval improves Vietnamese MCQs under controlled conditions. A retrieved passage may be irrelevant, incomplete, or misused; a grounded stem may still contain weak distractors. The evaluation must therefore separate retrieval quality from generation quality and must preserve enough evidence to reproduce each output.

This work uses HAU Exam as the experimental system. HAU Exam manages educational documents, subject taxonomies, asynchronous AI jobs, question drafts, professional review, approval history, assignments, exam matrices, notifications, and role-scoped access. Its architecture provides a useful boundary: the AI Service may propose structured questions, but it cannot approve them or write directly to the Question Service database. That separation allows the research configuration to change without weakening academic governance.

<!-- PAGE -->
# 1 Introduction continued

The paper makes four contributions. First, it documents an implemented comparison among No source context, Full document context, and RAG and proposes a matched comparison across GPT and Gemini. Second, it describes a deterministic lexical retrieval baseline, the deterministic hash and cosine retriever, precisely enough to reproduce it rather than calling it a dense retriever. Third, it introduces a job-level generation trace that freezes the provider, model, context strategy, chunk parameters, and selected chunk evidence at execution time. Fourth, it proposes an evaluation protocol connecting retrieval metrics to expert judgments of correctness, answerability, relevance, distractor quality, linguistic clarity, and difficulty.

The distinction between implementation evidence and research results is important. The current code and focused tests establish that the three context modes exist, that No source context does not leak document text, that RAG selects a bounded top-k set, that invalid context requests are rejected, and that historical job details use the stored provider and model. These observations show that the platform can execute a controlled experiment. They do not establish that RAG is more effective. Effectiveness requires a corpus, repeated generation, blinded annotation, and statistical analysis. Tables 5 and 6 below contain explicitly simulated numbers only to illustrate how a GPT-by-Gemini result table could be read. They are not HAU Exam measurements and must be deleted or replaced with audited exports before any submission.

The remainder of the paper is organized as follows. Section 2 reviews RAG, automatic question generation, Vietnamese language processing, and evaluation. Section 3 states the research questions and hypotheses. Section 4 describes the HAU Exam implementation. Section 5 specifies the controlled experimental design. Section 6 defines metrics and annotation. Section 7 describes implementation verification and data collection. Section 8 reserves the empirical analysis. Sections 9 and 10 discuss interpretation and validity threats, and Section 11 concludes.

The scope is question generation from Vietnamese teaching materials, not automated examination, student testing, or grading. The generated objects are candidate assessment items that must pass the same professional workflow as manually authored questions. This scope constrains the claims: a higher grounding score would indicate better evidence use, not automatic pedagogical approval.

<!-- PAGE -->
# 2 Background and Related Work

## 2.1 Retrieval-Augmented Generation

Lewis et al. formulated RAG as a combination of parametric generation and non-parametric memory retrieved from an external corpus [1]. The approach is attractive when evidence changes over time or when a model must answer from sources that were not represented reliably in pretraining. Dense Passage Retrieval (DPR) showed that dual-encoder representations can retrieve passages for open-domain question answering and outperform strong sparse baselines in several settings [2]. Later work expanded RAG into modular pipelines involving query transformation, hybrid retrieval, re-ranking, context compression, and post-generation verification [9]. These developments make it necessary to describe the retriever and its configuration explicitly; the term RAG alone does not identify an experiment.

Retrieval and generation have different failure modes. A retriever can miss the relevant passage, rank a partial passage above a complete one, or return redundant context. A generator can ignore correct evidence, infer beyond the evidence, or copy a passage without producing a valid assessment item. RAGAS and related frameworks separate dimensions such as context relevance, faithfulness, and answer relevance [4]. For educational MCQs, these dimensions must be extended because one item contains a stem, a keyed answer, distractors, and an implicit cognitive demand.

Sparse and lexical retrieval remain meaningful baselines. BM25 provides a probabilistic term-matching model that is still competitive and interpretable [10]. Dense sentence encoders such as Sentence-BERT support semantic similarity but add training-data, model-version, and language-coverage variables [11]. The current HAU Exam implementation uses a deterministic hashed-term vector rather than BM25 or a neural embedding. Reporting this accurately matters: a lexical baseline may be reproducible and inexpensive while missing Vietnamese paraphrases with low surface overlap.

The comparison in this paper therefore evaluates an implemented retrieval baseline, not RAG in the abstract. A future dense Vietnamese retriever can be added as a separate arm, but its results must not be merged with the deterministic hash and cosine retriever because the retrieval mechanism is an independent variable.

# 2 Background and Related Work continued

## 2.2 Automatic Multiple-Choice Question Generation

Automatic question generation has evolved from rule-based transformation to neural sequence generation and large language models. Surveys identify answer selection, question formulation, distractor generation, and quality evaluation as distinct tasks [5], [6]. In an MCQ, the quality of the stem cannot compensate for an unsupported keyed answer, and a correct answer does not make distractors plausible. Evaluation based only on text similarity to a reference question is therefore insufficient.

The RACE dataset illustrates that examination questions may require reasoning over a passage rather than extracting an adjacent phrase [7]. Educational item generation also has constraints that open-domain question answering does not: the item should align with a curriculum location, have an intended difficulty, contain exactly one defensible answer, and avoid clues created by option length or grammar. Earlier template-based work showed that automatic systems can generate usable candidates when linguistic analysis and domain constraints are combined [12], while later neural systems improve fluency but can weaken controllability.

Distractor quality is a recurring bottleneck. A distractor should be incorrect for a principled reason, semantically related to the target concept, and plausible to a learner who holds a common misconception. Random entities or obviously unrelated statements inflate apparent validity while producing little assessment value. The proposed rubric therefore rates distractors independently from factual correctness. It also records multiple-correct-answer cases, because an item that admits two defensible options is unusable even when the intended answer is supported.

## 2.3 Vietnamese Educational Language

Vietnamese adds language-specific considerations. Words can contain multiple space-separated syllables, terminology frequently mixes Vietnamese and English, and diacritics are semantically important. PhoBERT demonstrates the benefit of Vietnamese-specific pretraining and segmentation choices [3]. A simple token hash may remain reproducible, but it does not model synonymy, paraphrase, or compositional semantics. The experiment must therefore include error categories for lexical retrieval misses and should not generalize a result from one retriever to all Vietnamese RAG systems.

Course documents also vary in structure. Lecture slides contain short fragments; textbooks contain long prose; instructor handouts mix definitions, examples, formulas, and images. Document type, subject area, and length should be treated as blocking variables or reported covariates rather than hidden sources of variation.

<!-- PAGE -->
# 2 Background and Related Work continued

## 2.4 Evaluation Principles and Research Gap

Automatic metrics are useful only when their construct is clear. Recall@k measures whether relevant evidence appears among retrieved chunks. Mean reciprocal rank rewards early placement of the first relevant result. nDCG@k accounts for graded relevance and position [13]. Context precision measures how much retrieved content is useful. None of these metrics establishes that the resulting MCQ is correct or pedagogically sound. Conversely, an expert may rate an item highly even when the retriever returned irrelevant chunks if the model relied on parametric knowledge. Both outcomes must be visible.

Text-overlap metrics such as ROUGE and semantic similarity metrics such as BERTScore can compare generated and reference text [14], but an MCQ often has many valid phrasings. The main educational outcomes should therefore be expert judgments supported by automatic structural checks. Agreement statistics are necessary because relevance and difficulty are subjective. Weighted Cohen's kappa can summarize ordinal agreement between two reviewers [15], while raw agreement should also be reported to prevent misleading interpretation under prevalence imbalance.

The research gap addressed here has three parts. First, there is limited implementation-grounded evidence for Vietnamese MCQ generation from real higher-education materials. Second, published RAG evaluations often emphasize answer generation, whereas MCQs require coordinated evaluation of stem, answer, and distractors. Third, many system reports omit the exact runtime context, provider, or retrieved chunks, making later reproduction difficult. HAU Exam addresses the third gap at the system level and provides an experimental substrate for the first two.

The claim tested by this study is deliberately narrow: under a fixed generator and prompt contract, does the implemented retrieval condition improve source-grounded Vietnamese MCQ quality relative to no context and full-document context? The design does not assume a positive result. Full document context may outperform RAG when the source is short, and No source context may appear fluent while failing traceability. Negative and mixed results remain informative because they reveal where retrieval helps and where it does not.

<!-- PAGE -->
# 3 Research Questions and Hypotheses

RQ1 asks whether RAG improves factual correctness, answer support, and source traceability compared with No source context and Full document context. The primary comparison is paired at the document-concept level so that all conditions receive the same source, requested count, difficulty, language, and output schema.

RQ2 asks how chunk size, overlap, and top-k affect retrieval relevance and final item quality. The implemented API accepts chunk sizes from 100 to 2,000 tokens, overlap from zero to less than the chunk size, and top-k from one to twenty. The main study uses a smaller pre-registered grid to control multiplicity and operational cost.

RQ3 asks whether RAG reduces invalid or unusable items. Invalidity includes malformed structured output, fewer or more than the required options, missing keyed answers, multiple correct answers, unsupported correct answers, and questions that cannot be answered from the supplied evidence. Unusability additionally includes trivial distractors, unclear language, taxonomy mismatch, and unsuitable difficulty.

RQ4 asks whether the effect of context strategy differs between GPT and Gemini. The models must be treated as a factor, not pooled as though they were interchangeable. RQ5 asks what trade-off each model-context pair creates among quality, latency, prompt context, failure rate, and provider usage. A quality improvement may be operationally unattractive if it requires substantially more context or produces unstable retrieval. Conversely, a small reduction in latency is not meaningful if grounding deteriorates.

H1 predicts that RAG will obtain higher grounding and traceability scores than No source context. H2 predicts that RAG will use fewer context characters than Full document context while maintaining or improving expert-rated correctness. H3 predicts that moderate chunk sizes and small top-k values will outperform extreme configurations by balancing evidence completeness and noise. H4 predicts that retrieval quality will correlate positively with grounding but only moderately with distractor quality, because retrieval supports factual evidence more directly than misconception design. H5 predicts a model-by-context interaction: the relative benefit of RAG may differ between GPT and Gemini because the models may differ in instruction following, context use, and structured-output reliability. This hypothesis is exploratory until the chosen model versions and sample size are fixed.

These hypotheses are directional but falsifiable. They should be tested on a held-out set after retrieval parameters are chosen on development data. A failure to reject a hypothesis is not evidence that all RAG configurations are equivalent; confidence intervals and effect sizes are required.

<!-- PAGE -->
# 4 HAU Exam System Architecture

HAU Exam is deployed at https://exam.nova.io.vn/ and follows a fixed microservice architecture with Eureka, Gateway, Auth, User, Question, Exam, AI, and Notification services. The public deployment endpoint returned HTTP 200 and the HAU Exam page title during this revision. Gateway provides external routing, JWT checks, CORS, rate limiting, and correlation identifiers. Domain authorization remains within the owning service. The User Service owns profiles, roles, and faculty scope. The Question Service owns subject taxonomy, question status, options, review history, assignments, and coverage. The AI Service owns documents, extraction, retrieval, provider invocation, AI jobs, and generation traces. Notification centralizes persisted notifications, WebSocket delivery, and email.

[[FIGURE:figure-architecture.png|Fig. 1. Implemented HAU Exam service boundary for RAG-assisted question generation. The diagram is derived from the current service ownership and event contracts.]]

The boundary is methodologically relevant. AI results are not inserted through a cross-database shortcut. The AI Service stores a validated result and publishes an ai.generation.completed event containing safe context identifiers and a result reference. The Question Service resolves that reference through an internal REST adapter, validates the structured items, and imports each question as AI origin with status draft. Redelivered events are deduplicated by event and source identifiers. Academic status transitions remain in the Question Service.

Database-per-service ownership prevents an experiment from silently modifying approved questions or user profiles. It also clarifies provenance: the generation trace belongs to the AI job, while the later review record belongs to the question. The link is logical, not a cross-service foreign key. This distinction should be preserved when exporting the research dataset.

# 4 HAU Exam System Architecture continued

## 4.1 Asynchronous AI Job Processing

A question-generation request is accepted by the AI API and returns an asynchronous job identifier. The job contains the requesting user, optional source document, faculty and taxonomy context, generation type, and request JSON. A background consumer processes the job. It checks inbox idempotency, moves a pending job to processing, extracts source text when a document is present, prepares the selected context, stores a generation trace, invokes the runtime provider, validates the output, stores the result, and publishes completion or failure.

Provider errors are separated into retryable and non-retryable classes. Retryable failures are rethrown to the finite RabbitMQ retry path; exhausted retries produce a terminal safe error. Invalid structured output is not accepted as a successful generation. The job stores error codes suitable for monitoring without exposing API keys, prompts containing secrets, or raw provider responses unnecessarily.

The current provider resolver reads persisted AI settings and routes generation to Gemini or OpenAI-compatible chat completions. The supported-settings list also includes Mistral, so this manuscript's two-provider experiment intentionally selects only GPT and Gemini. The API key is encrypted at rest and is never part of job output. Each job resolves the active provider and model at execution and records the actual values in its generation trace. Historical job details use that stored snapshot rather than the current setting, avoiding retrospective metadata drift. For the experiment, the exact model identifiers must be exported from the trace; the labels “GPT” and “Gemini” alone are too broad for reproducibility because both families change over time.

## 4.2 Structured Output and Governance

The generator is required to return structured JSON containing a question, options, a keyed answer, difficulty, optional topic, and explanation or evidence information when available. A structural validator rejects malformed data before the Question Service sees it. Import does not imply approval. A user or subject administrator reviews the draft, submits it to the professional workflow, and a faculty-scoped subject administrator approves, rejects, or requests revision.

This workflow is not merely an application detail. It is a control against overclaiming AI effectiveness. The experiment can measure automatic validity and expert usability separately, and the production system never equates a successful provider call with an approved assessment item.

# 4 HAU Exam System Architecture continued

## 4.3 Controlled Context Strategies

The Generate API exposes a contextMode field with three values. No source context sends an empty source string to the provider even when a document exists; it is the baseline for parametric generation. Full document context sends the complete extracted text. RAG chunks the source, scores all chunks against a retrieval query, and constructs a context from the top-k results. If context mode is omitted, compatibility behavior selects Full document context when a document exists and No source context otherwise.

[[FIGURE:figure-experiment.png|Fig. 2. Controlled comparison among the three implemented context strategies. The model, prompt schema, requested count, taxonomy target, and output validator are held constant.]]

The request contract validates the research controls. RAG requires a document and a retrieval intent supplied by retrievalQuery, description, or additional requirements. Chunk size is bounded, top-k is bounded, and overlap must remain smaller than the chunk size. A missing document for Full document context or RAG is a controlled invalid request rather than a silent fall back.

For the main experiment, the provider, model, temperature, output language, requested difficulty, and item count should be fixed. The generation order should be randomized to reduce temporal provider effects. The same target concept should be represented in each condition. If an API rate limit or provider outage affects a run, the failure remains in the operational dataset; it should not be replaced selectively without recording the retry.

[[TABLE:conditions]]

The three-way design separates two questions that are often conflated: whether access to the source helps and whether focused retrieval is better than supplying the full source. On short documents, Full document context may be a strong baseline. On long or noisy documents, RAG may reduce irrelevant context. No source context quantifies unsupported fluency and provides a direct grounding contrast.

<!-- PAGE -->
# 4 HAU Exam System Architecture continued

## 4.4 Implemented Retrieval Baseline

the deterministic hash and cosine retriever is deterministic and intentionally simple. Extracted text is split on whitespace into token sequences. A chunk contains a configurable number of tokens and the next chunk begins after chunkSize - overlap tokens. Query and chunk strings are lowercased and split on characters that are not Unicode letters or digits. Each token increments one position in a 256-dimensional vector using the token hash modulo vector length. The vector is L2-normalized, and query-chunk similarity is the dot product, equivalent to cosine similarity after normalization.

All chunks are scored. Results are sorted by descending score and then by ascending chunk index to make ties stable. The top-k chunks are concatenated with source labels and rounded scores. This context, not the full document, is passed to the model in the RAG condition.

[[FIGURE:figure-retriever.png|Fig. 3. Implemented deterministic retrieval path and persisted evidence. The diagram reflects GenerationContextService, not an assumed dense-vector architecture.]]

The design has practical strengths: no external embedding service is required, repeated input produces the same ranking, and each score can be reproduced from source text. It also has limitations. Hash collisions are possible, word order is discarded, and semantic similarity without lexical overlap is missed. Vietnamese multi-syllable words are not explicitly segmented. These limitations motivate comparison with a future dense Vietnamese encoder, but they do not invalidate the baseline if it is reported accurately.

The paper therefore uses the phrase lexical hash-cosine retrieval rather than semantic vector search. This precision prevents the evaluation from attributing the behavior of one retriever to RAG generally.

<!-- PAGE -->
# 4 HAU Exam System Architecture continued

## 4.5 Generation Trace and Evidence Model

Each generation job has at most one persisted trace in the generation trace table. The trace includes job ID, context mode, retrieval method, provider, model, chunk size, overlap, top-k, total chunk count, retrieved chunk count, source character count, context character count, a JSON list of selected chunk indices, scores and lengths, and creation time. Database constraints enforce valid parameter ranges and non-negative counts.

The trace deliberately avoids secrets and large duplicated data. It does not store provider API keys, full raw embeddings, or the entire extracted document. The document remains under AI Service ownership, and the trace stores enough selection metadata to reconstruct the context when the source version is retained. For publication-quality reproducibility, an export should additionally include a source checksum or immutable corpus version; this is a recommended extension to the research export, not a claim about the current table.

[[TABLE:trace]]

Historical metadata is necessary because runtime configuration can change. If a job generated with model A is viewed after an administrator selects model B, the job must still report model A. The query service first reads the stored trace and only falls back to current runtime metadata for legacy jobs without a trace. This behavior is covered by a focused test.

The trace also supports item-level error analysis. A retrieval miss can be connected to the selected chunk indices; context cost can be estimated from context characters; and model drift can be controlled by grouping runs by provider and model snapshot. The trace does not itself prove evidence relevance. Expert relevance labels or a gold passage set remain necessary.

Implementation traceability is therefore a prerequisite for the experiment, not the outcome of the experiment. It enables later statistical analysis without silently reconstructing configuration from mutable settings.

<!-- PAGE -->
# 4 HAU Exam System Architecture continued

## 4.6 Event Flow, Idempotency and Review

The asynchronous path uses reference-based events. The completion event carries the job, requester, faculty, subject, chapter, optional topic, and result reference. It does not embed the document or a large generated payload. The Question Service obtains the result through an authenticated internal API. This preserves service ownership and reduces message size.

[[FIGURE:figure-lifecycle.png|Fig. 4. Asynchronous generation, reference-based import, and professional review lifecycle implemented in HAU Exam.]]

RabbitMQ delivery can repeat. The AI consumer checks processed event identifiers, and the question importer deduplicates by event and job-source identifiers. A redelivery therefore does not create a second draft. Failed external calls use finite retry and dead-letter queues rather than infinite retry. These behaviors protect both production integrity and experimental counts.

The review path records who submitted and reviewed a question, the transition from one status to another, comments or revision reasons, and timestamps. For the study, the review decision can be analyzed as an operational outcome, but it should not replace blinded research annotation because production reviewers may know the author or context condition. Research items should be exported under randomized identifiers and reviewed without condition labels.

The system also enforces faculty scope. A subject administrator may review only questions in the assigned faculty. An AI-generated question does not bypass this scope. Such controls reduce the risk that an experiment accidentally promotes an item outside the responsible academic unit.

The lifecycle demonstrates a broader design principle: retrieval augmentation is one component in an assessment-production process. Evidence retrieval, structured generation, validation, professional review, and exam selection solve different problems and should not be collapsed into a single success indicator.

<!-- PAGE -->
# 4 HAU Exam System Architecture continued

## 4.7 Operational Use and Research Value

HAU Exam is available at https://exam.nova.io.vn/. Its generation interface allows lecturers to choose a source document, a subject and chapter, the number and difficulty of questions, and one of the three context strategies. GPT and Gemini are selected through the existing AI settings. Each completed generation remains subject to faculty review. The interface therefore places the experiment inside a realistic question-authoring process.

The research contribution depends on linking each generated item to the evidence supplied to its model and the judgment subsequently made by a reviewer. A login screen or a public landing page cannot establish that link, so these decorative screenshots have been removed. Figures 1 to 5 instead explain the experimental controls, retrieval mechanism, recorded evidence, review flow, and evaluation criteria. Their purpose is to show how the central hypothesis can be tested and why the resulting measurements can be interpreted.

## 4.8 Illustrative Retrieval Calculation

Consider an extracted document containing 1,200 whitespace-separated units. With a passage length of 500 units and an overlap of 80, consecutive passages start at positions 1, 421, and 841; the last passage contains the remaining 360 units. Selecting two passages supplies at most 1,000 units before source labels are added, compared with 1,200 units in the full-document condition. This is an analytical example computed from the implemented segmentation rule, rather than a measured provider result. It demonstrates how passage length, overlap, and retrieval depth jointly determine context size.

The example also exposes two methodological cautions. Whitespace units in Vietnamese often correspond to syllables rather than complete words, and they do not equal the subword tokens billed by GPT or Gemini. Furthermore, overlapping passages can repeat evidence. A smaller retrieved context therefore does not automatically mean more informative context or lower billed cost. Retrieval relevance, redundancy, actual provider usage, and item quality must be measured separately.

The causal contrast is specific: within a fixed model and source task, does selecting evidence improve the generated question relative to supplying the complete document or no document? Comparing this contrast between GPT and Gemini then tests whether the value of retrieval depends on the generator. A model with stronger parametric knowledge may score well without evidence while still producing weak source traceability. A model that follows retrieved evidence closely may improve factual support without improving distractor quality. These are distinct findings with different implications for an academic question bank.

# 5 Experimental Design

## 5.1 Corpus Construction

The corpus should contain legally usable Vietnamese educational materials from at least three subject areas. Candidate formats include lecture notes, textbook chapters, instructor-approved handouts, and slide decks with sufficient extractable text. Each document must be associated with a subject, chapter, and optional topic in the HAU taxonomy. Personally identifiable information, answer keys intended to remain confidential, and unrelated administrative content should be removed before ingestion.

The final paper must report the number of documents, pages, extracted tokens, subjects, document types, and exclusion reasons. A practical initial target is 30 to 50 documents with balanced length categories. Sampling should avoid allowing one very long textbook to dominate the chunk and item counts. Development and test partitions must be created at the document level to prevent near-identical passages from appearing in both sets.

For each document, experts identify a set of target concepts and one or more evidence spans sufficient to answer a question about each concept. These spans form retrieval relevance judgments. Graded relevance can distinguish directly sufficient evidence, partially useful context, and irrelevant content. Annotation guidelines should state whether examples, definitions, formulas, and exceptions count as separate evidence units.

## 5.2 Unit of Analysis

The primary unit is a document-concept-generation replicate. Each unit is processed under No source context, Full document context, and one or more RAG configurations. Generated questions are nested within runs and runs are nested within source documents, so ordinary independent-sample tests are inappropriate. The paired design supports within-source comparisons and mixed-effects analysis when the number of documents is sufficient.

The two-provider experiment fixes one exact GPT model identifier and one exact Gemini model identifier for each registered collection block. The factor structure is context strategy (three levels) crossed with model family (two levels), producing six primary cells. Within a cell, document, concept, question count, difficulty, language, prompt template, taxonomy target, and decoding settings are matched. Provider-specific settings that cannot be made identical must be recorded and disclosed. If either exact model identifier changes during data collection, the new version becomes a separate block; results must not be silently pooled.

<!-- PAGE -->
# 5 Experimental Design continued

## 5.3 Generation Configuration

The pre-registered grid should be small enough to execute completely. A recommended main grid uses chunk sizes 300, 500, and 800; overlap values 0, 50, and 80 where valid; and top-k values 1, 3, and 5. Not every Cartesian combination is necessary. A fractional or staged design can screen parameters on development data and lock one or two configurations for the final test comparison.

[[TABLE:factors]]

The comparison estimates both the average context effect and whether that effect depends on model family. It does not rank “GPT” and “Gemini” as permanent product categories: conclusions apply only to the exact identifiers, dates, prompts, and settings recorded in the trace. Provider APIs can change behavior without changing a user-facing family name, so model identifier and collection window are required reporting fields.

The generation prompt must use the same schema and quality instructions across conditions. The condition should affect only the source context. Requested item count, difficulty, language, taxonomy target, and image allowance remain fixed. Temperature and other provider parameters should be recorded if configurable. If the provider API does not expose deterministic seeding, repeated runs are necessary to estimate generation variance.

The retrieval query should be constructed consistently. One option is an expert-written concept description shared across conditions. Another is the question-generation description entered in the system. Query construction must not use information from generated outputs. Query text, source version, and configuration should be included in the research export.

## 5.4 Randomization and Blinding

Run order should be randomized within document blocks to reduce time-dependent provider effects. Generated items receive random study identifiers that do not reveal condition, provider, or retrieval scores. Reviewers see only the source evidence permitted by the annotation task, the stem, options, and requested taxonomy. For grounding judgments they may inspect the source document or designated evidence; for pure language judgments they should not need condition metadata.

The mapping between study identifiers and job IDs is retained separately by the study operator. Reviewers record scores independently before adjudication. This separation prevents the operational HAU role from leaking the experimental condition into the rating process.

<!-- PAGE -->

## 5.5 Separating the Generator Effect from the Retrieval Effect

The six primary conditions must answer two different questions. The within-model comparison asks how changing the evidence supplied to a fixed generator affects item quality. The between-model comparison asks how two generators behave under the same evidence strategy. For GPT, the first contrast is its RAG score minus its no-source score; for Gemini, the same difference is calculated independently. Comparing those two differences estimates whether the benefit of retrieval depends on the generator. A direct comparison of GPT with RAG against Gemini without context would mix both effects and would not support a conclusion about either model or retrieval.

The exact model names must be taken from job traces. Model families are descriptive groupings, while the recorded identifier is the unit needed for reproduction. A provider update, a different model tier, or a different response-format setting may alter output quality independently of retrieval. The experiment manifest therefore needs one entry per collection block containing the exact model identifier, provider, date range, prompt version, decoding configuration and source version. These are requirements for the planned study; the existing database trace stores only the subset described in Section 4.5.

Provider-specific adapters can also change the prompt sent to the generator. The current system uses separate request construction paths for Gemini and OpenAI. Before collecting the final dataset, the operator should export the assembled instructions from each adapter into a private experiment manifest and compare their meaning. Instructions concerning option count, explanation length, language, difficulty and use of evidence must match. Credentials must be excluded. If one adapter inserts a stronger educational instruction, the resulting difference belongs to the combined adapter and model configuration rather than to the model alone.

Likewise, a uniform temperature value does not guarantee equal randomness across providers. Repeated generation should estimate the variability actually observed within each condition. Seeds should be recorded when a provider supports them, but the paper must not infer determinism from a seed or temperature alone. Comparability rests on matched tasks and transparent settings, supported by replication.

## 5.6 Corpus Eligibility and Extraction Quality

Document selection should distinguish extraction failure from generation failure. A scanned PDF with no recognized text cannot fairly represent a difficult language task for a text-only generator. A slide whose meaning depends on a diagram may be unsuitable even when its title is extracted correctly. Corpus preparation therefore needs an extraction audit before generation. Reviewers compare a sample of extracted passages with the original pages and record missing characters, broken reading order, omitted equations, repeated headers and figure-dependent statements.

Eligible source units should contain enough text to support the target concept independently. The inclusion rule can require a complete definition, explanation or worked example, together with sufficient context to disambiguate key terms. The rule should be applied consistently across conditions. Removing a difficult document after observing poor RAG performance would bias the comparison; extraction exclusions should be decided before model outputs are inspected.

Vietnamese text normalization requires care. Unicode normalization can reconcile equivalent character encodings, while removing diacritics can destroy distinctions needed for retrieval and question interpretation. Repeated page headers may be removed when they are identifiable as layout artifacts, but substantive headings should be retained because they locate passages within a chapter. Any normalization used in the research export must be versioned. The present paper does not claim that all these preprocessing controls already exist in HAU Exam.

Document length should be reported in both extracted characters and whitespace units. These quantities are available or reconstructible from the present generation path. Provider token usage is a separate measurement. The research must not convert whitespace counts into billed tokens using a universal constant, because the relationship varies with Vietnamese segmentation, English terminology and mathematical notation.

# 6 Evaluation Framework

The evaluation model treats retrieval, structure, grounding, educational quality, and operation as separate layers. A failure at an early layer can explain later outcomes but does not mechanically determine them. For example, low retrieval recall can lead to an unsupported answer, while high recall does not guarantee that the generator uses evidence correctly.

[[FIGURE:figure-evaluation.png|Fig. 5. Evaluation model connecting retrieval evidence to item quality while preserving operational and human-assessment dimensions.]]

## 6.1 Retrieval Metrics

Recall@k is the proportion of target concepts for which at least one sufficient evidence chunk appears in the first k results. Reciprocal rank uses the position of the first sufficient chunk. nDCG@k supports graded relevance when multiple chunks contain different levels of evidence [13]. Context precision measures the fraction of retrieved chunks judged useful. Redundancy can be reported as overlap among selected chunks or repeated evidence units.

The chunk boundary can split a definition or example. Therefore, evidence matching should allow a gold span to overlap more than one chunk, and the matching rule must be stated. Retrieval scores from the deterministic hash and cosine retriever are not calibrated probabilities; they are used for ranking and descriptive analysis.

## 6.2 Structural Validity

Automatic checks confirm parseable JSON, required fields, option count, a valid keyed label, one keyed answer, non-empty text, and permitted difficulty values. Duplicate options, exact stem repetition, and answer leakage can be flagged. Structural validity is necessary but weak: a perfectly formed item can still be factually wrong.

## 6.3 Grounding and Traceability

Grounding asks whether the source supports the stem and keyed answer. Reviewers distinguish direct support, reasonable inference, partial support, and unsupported content. Traceability asks whether a reviewer can identify the supporting passage without relying on outside knowledge. Unsupported but true statements still count as ungrounded for this experiment.

# 6 Evaluation Framework continued

## 6.4 Educational Item Rubric

The expert rubric uses five-point ordinal ratings and binary usability. Correctness evaluates the keyed answer against the source. Relevance evaluates alignment with the target concept and curriculum location. Answerability evaluates whether the stem provides enough information. Answer uniqueness evaluates whether exactly one option is defensible. Distractor quality evaluates plausibility, conceptual relation, and absence of obvious clues. Linguistic clarity evaluates Vietnamese grammar, terminology, ambiguity, and unnecessary complexity. Difficulty suitability compares the requested level with the reasoning actually required.

[[TABLE:rubric]]

Reviewers also select error codes. The proposed taxonomy includes missing evidence, incomplete evidence, unsupported stem, unsupported answer, multiple defensible answers, no correct option, implausible distractor, duplicate option, ambiguous language, curriculum mismatch, difficulty mismatch, and source leakage. More than one code may apply.

Binary usability is defined conservatively. An item is usable only when it is structurally valid, answerable from the source, has one defensible answer, contains no major factual error, and has distractors of at least acceptable quality. Items requiring minor language editing may be classified as usable with revision in a secondary analysis, but the primary rule should remain fixed before review.

## 6.5 Operational Metrics

Operational measurements include end-to-end job duration, context characters, source characters, retrieved chunk count, failure code, retry count when available, provider, and model. Monetary cost can be estimated only when token usage and provider pricing are captured reliably; otherwise the paper should report context length and latency without inventing cost. Throughput is secondary because the platform is designed for background jobs rather than interactive completion.

<!-- PAGE -->

# 6 Evaluation Framework continued

## 6.6 Annotation Procedure

At least two reviewers with subject knowledge independently score each item. Training begins with a shared set that is not part of the test sample. Reviewers discuss the rubric using examples of unsupported answers, ambiguous stems, and weak distractors, then complete a pilot round independently. The rubric is revised only before the registered test round.

The annotation form should show the source title, target concept, relevant source passage for grounding tasks, stem, options, keyed answer, and explanation if produced. It should not show context mode, retrieval score, provider name, or job identifier. Reviewer identity is stored separately and resolved to a human-readable name in operational interfaces, but the research export uses anonymous reviewer codes.

Weighted Cohen's kappa is reported for two-reviewer ordinal criteria [15]. For binary usability, Cohen's kappa and raw agreement are reported. If more than two reviewers participate, a suitable multi-rater coefficient should be selected and justified. Confidence intervals should be estimated by bootstrap at the document level so that items from the same document are not treated as fully independent.

Disagreements are adjudicated only after independent ratings are locked. The adjudicated score can support qualitative analysis, while inferential analysis should state whether it uses individual ratings, their mean, or the adjudicated value. Excluding disagreements would bias the sample toward easy items.

## 6.7 Data Quality Checks

Before analysis, the study operator verifies that each item maps to one job trace, that no job is duplicated, that all intended conditions are present, and that failure records are retained. Provider and model snapshots are compared across the experimental block. Source documents are checksummed in the export. Missing annotations and protocol deviations are reported rather than silently imputed.

The resulting dataset should be versioned and stored without provider secrets or copyrighted full documents. Where source redistribution is restricted, the paper can publish hashes, metadata, passage identifiers, derived scores, and annotation instructions while keeping the documents in controlled institutional storage.

<!-- PAGE -->

## 6.8 Explicit Metric Definitions

Let a query represent one target concept, and let its gold evidence set contain all passages judged sufficient by experts. Retrieval recall at depth k is the number of gold evidence passages covered by the selected k passages divided by the total number of gold evidence passages. When relevance is defined at the concept level instead, a binary hit rate should be reported under that name. The two definitions answer different questions: a hit rate asks whether any sufficient evidence was found, whereas passage recall asks how much of the annotated evidence was recovered.

Mean reciprocal rank is the mean, across queries, of one divided by the rank of the first sufficient passage. A query without sufficient evidence in the evaluated ranking receives zero. For graded relevance, discounted cumulative gain sums the gain of each result after discounting by its rank, and normalized discounted cumulative gain divides this value by the gain of an ideal ordering. These definitions follow established information-retrieval evaluation practice [13]. The study must specify the cutoff, relevance scale and handling of queries with no gold evidence.

Grounding can be measured at the claim level. A reviewer decomposes the stem, keyed answer and explanation into factual claims, then marks each as supported, contradicted or unverifiable from the source. Supported-claim proportion is the number of supported claims divided by the total assessable claims. An item with no assessable claims is marked missing for this measure rather than receiving an automatic perfect score. A binary unsupported-answer flag complements this average because a single unsupported keyed answer can invalidate an otherwise grounded item.

Usability rate is the number of items satisfying the registered acceptance rule divided by all generated items presented for evaluation. Two denominators should be reported: all attempted generation requests and all structurally valid generated items. The first captures end-to-end operational yield, while the second isolates educational quality among valid outputs. Reporting only the second would hide a model that frequently fails to produce usable JSON.

## 6.9 Annotation Examples and Decision Rules

The following examples are deliberately constructed for reviewer training and are not generated HAU Exam results. Suppose the teaching source states that a classification model learns from labeled examples. An item asking which learning setting uses labeled examples can be directly supported. If its keyed answer is supervised learning and its alternatives are unsupervised learning, reinforcement learning and clustering, reviewers must still examine whether the alternatives overlap or create an ambiguity in the actual wording. Correctness and distractor quality remain separate judgments.

Now suppose the generated explanation adds a numerical claim about the percentage of training data that should be labeled, while the source gives no such percentage. The stem and keyed answer may remain correct, but the explanation includes an unsupported claim. Reviewers record the unsupported explanation rather than treating the entire output as either wholly correct or wholly incorrect. This distinction identifies whether retrieval helps the assessable item while the model still overextends in its rationale.

For a multiple-answer case, suppose the stem asks which method can learn from data and the options include both supervised and unsupervised learning. Either option is defensible unless the stem restricts the setting. Reviewers mark answer uniqueness as failed even if the system keys only one answer. The existence of a single stored answer label is a structural property; it does not establish semantic uniqueness.

Difficulty labels also require a decision rule. A question that merely recalls a definition should not be rated as difficult because its sentence is long or its terminology is uncommon. Difficulty suitability should reflect the requested cognitive operation: recognition, application to a new situation, comparison or reasoning across evidence. The study does not measure item difficulty in the psychometric sense unless student responses are collected. Expert-assigned difficulty must be described as a judgment of intended demand, not an observed probability of success.

# 7 Statistical Analysis Plan

The primary endpoint is expert-rated grounding or factual correctness, chosen before test-set evaluation. Secondary endpoints include answer uniqueness, distractor quality, binary usability, retrieval recall, context size, and latency. Multiple endpoints require a correction strategy or a clear primary-secondary hierarchy.

For three paired context conditions, the Friedman test can compare ordinal scores when parametric assumptions are not defensible [16]. Significant omnibus results are followed by paired Wilcoxon signed-rank comparisons with Holm correction [17], [18]. Effect sizes and confidence intervals are reported with p-values. When data volume supports it, cumulative-link mixed models can include fixed effects for condition and document type with random intercepts for document and reviewer.

Binary usability can be analyzed with a paired test or mixed-effects logistic regression. A mixed model is preferable when multiple items are generated from each document. Failure rates should include all attempted jobs. Latency often has a skewed distribution and can be summarized by median, interquartile range, and percentile intervals.

Retrieval parameter selection occurs only on development data. The chosen configuration is then evaluated once on the held-out test set. Repeated testing on the test set would overstate performance. If the experiment compares several provider models, the model-condition interaction must be specified; otherwise conclusions apply only to the fixed model used.

Correlation between retrieval scores and item quality is exploratory. Spearman correlation can test monotonic association, but a high score from a lexical retriever does not mean semantic sufficiency. Item-level analysis should connect the exact selected chunks to reviewer evidence judgments.

Power and sample-size calculations should use the primary paired outcome and a plausible minimally important difference. Until a pilot provides variance estimates, the manuscript should describe the planned calculation rather than state an unsupported sample size. The final report must include exclusions, incomplete runs, and deviations from the registered plan.

<!-- PAGE -->


## 7.1 Primary Estimands and Clustered Uncertainty

The primary estimand is the mean within-document change in grounding attributable to context strategy for each generator. A secondary estimand is the difference between those changes across GPT and Gemini. Calculating one average per document before a paired comparison prevents a long source producing many items from dominating the result. Item-level models can retain more information, but their uncertainty calculation must account for clustering within documents and repeated ratings by reviewers.

A document bootstrap samples documents with replacement and retains their associated conditions, replicates, items and ratings together. The statistic is recomputed for each bootstrap sample, preserving the pairing that defines the experiment. Resampling individual items independently would underestimate uncertainty when items share source evidence or prompt instructions. The final paper should state the number of bootstrap repetitions, interval construction and random seed.

Missing outputs need an explicit policy. A failed provider request contributes to the operational failure rate and cannot receive a fictional educational score. For educational comparisons, missing scores should be displayed together with the number of valid outputs. A sensitivity analysis can assign failed requests the least favorable usability outcome to show whether conclusions depend on excluding them. This analysis must be registered before observing which provider has more failures.

The pilot should estimate document-level variance and reviewer disagreement. Those estimates inform the number of documents and replicates needed for a minimally meaningful effect. Increasing generations from a single document cannot replace increasing source diversity. A result based on hundreds of items from two nearly identical lecture notes still has weak evidence of transfer to other teaching materials.

# 8 Implementation Verification and Data Collection

Implementation verification was performed separately from the future corpus experiment. On 9 November 2026, twelve focused AI Service tests covering GenerationContextService, AiJobProcessor, and AiJobQueryService completed with zero failures, zero errors, and zero skipped tests. The tests verify default compatibility with Full document context, bounded top-k selection and trace metadata, rejection of missing RAG intent, absence of document leakage in No source context, provider failure handling, retry exhaustion behavior, and preservation of the historical provider-model snapshot.

These tests are software evidence, not quality results. They establish that the independent variable is represented in code and that expected failure paths are observable. They do not measure retrieval relevance or MCQ quality. The transient provider warnings printed during the processor tests are intentional fixtures that exercise retryable and terminal failure behavior; the Maven result was BUILD SUCCESS.

The database migration creates the generation trace table with a one-to-one job key and constraints for chunk size, overlap, top-k, and non-negative counts. The request DTO independently validates the user-facing bounds. This defense in depth reduces the risk that invalid configurations enter the research dataset through another client.

For data collection, the operator exports one row per job and one row per generated item. Job data include condition, configuration, provider, model, duration, status, and trace. Item data include randomized study ID, taxonomy, generated text, keyed answer, and structural-check outcomes. Annotation data are stored separately and joined by study ID. A run manifest records corpus version, experiment timestamp, code revision, and model configuration.

No completed paired corpus experiment has been documented for the two generators. The verified software tests establish implementation behavior; measured evidence of question quality must come from retained generation records and independent reviewer ratings. Deployment availability alone cannot establish the effectiveness of retrieval.

<!-- PAGE -->


## 8.1 Evidence Chain from Source to Review

A publication-ready record must permit a reader or auditor to follow one candidate question from source document to retrieval selection, generated text and reviewer decision. HAU Exam already records the job identifier, runtime provider and model, selected passage indices and scores, generated structured result and normal draft workflow. The research export should join these through logical references while preserving each service's ownership. Direct reads across service databases are unnecessary for this purpose and would contradict the existing architecture.

Three additional export fields improve reproducibility: a checksum of the extracted source, a version of the prompt template and a study-specific item identifier. They should be described as export requirements until implemented and verified. A checksum establishes that two jobs used the same source bytes; it does not establish that extraction was accurate. The prompt version supports comparison across adapters, while the study identifier permits blinding without losing the operational linkage.

The audit should also distinguish generation completion from question import completion. The AI job can complete after storing a valid result, while a downstream importer can still fail because of an invalid taxonomy or temporary internal API problem. Counting the job as a successfully available question would overstate operational yield. Data collection therefore records accepted requests, completed AI jobs, validated items, imported drafts and reviewed items as separate stages.

This evidence chain gives the platform a concrete research value. It allows a poor item to be examined at its point of failure: absent evidence, misleading selection, ignored evidence, malformed output or insufficient review quality. A single dashboard success rate cannot provide that diagnosis. The analysis can consequently suggest an intervention that targets the observed failure instead of recommending a larger model without supporting evidence.

# 9 Planned Results and Error Analysis

The following tables are illustrative examples, not findings. Their values were manually invented for layout demonstration and are not linked to AI jobs, generated-question records, or reviewer annotations. They must not be cited as experimental evidence. Before submission, replace them with a reproducible export or remove the numbers and retain empty table shells. The final paper should report attempted jobs, successful structured outputs, imported drafts, annotated items, and exclusions for all six model-context cells.

[[TABLE:results]]

[[TABLE:human-results]]

The main analysis should connect retrieval and generation. A RAG item with a retrieval miss but a correct answer suggests parametric knowledge; it is correct but not evidence-grounded. A retrieved relevant chunk followed by an unsupported answer indicates generation misuse. A grounded answer with trivial distractors indicates that retrieval solved evidence access but not item construction. These cases should not be merged into a single average score. Results should be stratified by model family before estimating a pooled RAG effect; otherwise a strong result from one provider could mask a null or harmful effect from the other.

The numerical example below is fabricated solely to demonstrate the planned layout and interpretation. It is not derived from HAU Exam jobs, human ratings, or a completed experiment. Every value must be replaced or the table removed before submission.

Qualitative examples should be selected by a pre-defined rule, such as the most common error classes and representative median cases, not only the best outputs. Source quotations should be limited to what is necessary and should respect copyright. Each example should show condition, evidence identifier, stem, options, reviewer judgment, and error code without exposing user identities.

The numeric examples are not accompanied by p-values, confidence intervals, or significance claims because no independent observations exist. After measurement, the final results should include document-clustered confidence intervals and practical interpretation. A statistically significant 0.1-point change on a five-point scale may be operationally unimportant. Conversely, a modest improvement in binary usability could matter if it reduces reviewer workload. Time saved must be measured rather than inferred from item counts.

If no condition dominates, the system may support a policy based on document length: Full document context for short sources and RAG for long sources. Such a conclusion requires interaction analysis and should not be inserted before data are observed.

<!-- PAGE -->

## 9.1 Reading the Simulated Example Correctly

Tables 5 and 6 illustrate reporting structure only. Their invented values cannot establish that GPT is better than Gemini or that retrieval improves either model. The numerical ordering was chosen to make the table understandable and is not a prediction. In particular, no variability, sample independence or reviewer agreement is available from those values. Statistical testing them would create a misleading impression of experimental support.

When real observations replace the table, the discussion should first inspect whether the grounding difference is consistent across documents. If improvement occurs only in long sources, document length may moderate the retrieval effect. If both models improve factual support but distractor ratings remain unchanged, retrieval may be supplying evidence without improving the design of incorrect alternatives. If the two models respond differently, adapter instructions and exact model versions must be examined before attributing the difference to a general family property.

An operationally useful result should connect quality to review effort. Reviewers can record whether an item needs no correction, a minor language correction, a factual revision, replacement of distractors or complete rejection. Correction time may be collected as a separate prospective measure. It should not be reconstructed from score averages after the experiment. The most valuable configuration may be the one yielding more acceptable items per reviewer hour, provided its evidence support remains adequate.

## 9.2 Positioning Against Prior Evaluation Work

Guinet et al. study automated evaluation of retrieval-augmented language models using task-specific exam generation [21]. That direction motivates the use of generated assessment items as an evaluation instrument. HAU Exam addresses a complementary educational question: whether generated Vietnamese MCQs themselves are supported, usable and aligned with a course taxonomy. This distinction determines the required expert labels and prevents transferring benchmark accuracy directly into a claim of pedagogical validity.

RAGAs evaluates several components of retrieval-augmented generation [4], whereas the present framework adds answer uniqueness, distractor plausibility and difficulty suitability. These additions are justified by the structure of an MCQ rather than by a desire to accumulate metrics. A relevant answer generated from retrieved evidence can still make a poor examination item when the incorrect options are absurd or the stem admits two defensible answers.

The contribution of HAU Exam should therefore be stated as an implemented experimental environment plus a domain-specific evaluation protocol. Empirical claims about effectiveness remain conditional on the completed study. This framing is narrower than claiming a new general retrieval algorithm, but it is defensible from the available code and produces results that academic reviewers can interpret and reproduce.

# 10 Discussion

The experiment distinguishes access to information from effective use of information. No source context measures reliance on parametric memory and can reveal unsupported fluency. Full document context tests whether a model can locate relevant evidence inside a broad context. RAG tests whether a deterministic retriever can focus the context. A positive RAG result would support focused evidence selection under the studied configuration, not a universal claim about all retrievers or models.

The implemented lexical retriever offers reproducibility and low operational complexity. These properties are valuable for a first controlled study because they reduce infrastructure variance. Its limitations are equally important. Hash collisions, absence of explicit Vietnamese word segmentation, and lack of semantic paraphrase modeling may cap recall. If RAG fails, the failure may belong to the retriever rather than to retrieval augmentation as a paradigm. The error analysis and gold passage labels are needed to separate these explanations.

The HAU Exam governance workflow strengthens ecological validity. Generated items enter the same taxonomy and review process as manually authored questions. The platform records provider and retrieval evidence without exposing secrets, and service boundaries prevent AI code from approving content. However, production review decisions are not fully blinded, so the study uses a separate annotation protocol.

The research trace can support future comparisons. A dense Vietnamese encoder, BM25, or hybrid retrieval can be introduced under a new retrieval-method identifier while retaining the same condition and item-quality framework. Model changes can be analyzed as a separate factor because historical traces freeze the actual model. This extensibility is preferable to replacing the baseline and losing comparability.

From an educational perspective, the desired outcome is not maximum generation volume. It is a higher proportion of reviewable, evidence-supported items with clear reasons for rejection when they fail. The final discussion should therefore connect statistical effects to reviewer workload, correction severity, and the governance cost of false confidence.

## 10.1 A More Specific Research Contribution

Retrieval and improved distractors already have substantial prior work. Yu et al. combine retrieval augmented pretraining with knowledge graph information for distractor generation [22]. Their contribution concerns model pretraining and knowledge integration; this study does not reproduce that training method. The present implementation instead introduces explicit evidence and explanation requirements at inference time, within a Vietnamese question-authoring workflow. This is an application-specific experimental hypothesis, not an assertion of priority over earlier distractor research.

Yu et al. also propose a retrieval-based evaluation approach for true-false multiple-choice questions [23]. Their task and evaluation motivate stronger comparisons than lexical overlap. Our proposed endpoint remains reviewer-supported item usability and correction effort for four-option Vietnamese questions. These endpoints must be measured independently rather than inferred from a retrieval score. Benedetto et al. review how generated distractors are evaluated and identify disagreement about suitable evaluation approaches [24]. Consequently, explanatory text for an option is treated as an artifact for inspection, not as proof that the option is a good distractor.

The candidate contribution is a controlled study of evidence constraints on the complete item: one located source quotation, four distinct answer options, and a reason for each option. GPT and Gemini are evaluated under the same retrieval condition with and without these requirements. The question is whether those constraints improve supported, uniquely answerable items per attempted request and reduce reviewer correction time. A positive result would support this workflow under the tested corpus and versions. A negative result could expose generation failures or excessive rejection costs. Neither outcome can be established from invented numerical examples.

## 10.2 Implemented Evidence Contract and Its Limits

The AI Service now offers an optional evidence-constrained RAG condition. It retains the existing hashed retrieval and passage selection, then requires an exact source quotation of at least twenty normalized characters and a nonempty rationale for every option. The validator checks the quotation inside a single selected passage after Unicode NFC and whitespace normalization. It also requires exactly four distinct option texts with the labels A through D. A missing or fabricated quotation, a repeated option, or an incomplete explanation set causes the job to fail through the existing invalid-output path before completion is published.

This check establishes quotation provenance and completeness of the requested fields. It cannot establish entailment, semantic uniqueness, distractor plausibility, or pedagogical difficulty. Twenty characters is an engineering threshold and has not been empirically optimized. The generated explanations may still be wrong. An expert therefore evaluates the quoted evidence and explanations independently. The additional fields remain in the structured AI result; their display in the normal question-review interface is a remaining integration limitation.

The current implementation rejects an entire invalid batch. Consequently, educational quality among accepted items must be reported together with accepted yield among all attempted requests. Otherwise, rejecting difficult cases could create an apparent quality improvement while increasing total authoring effort. An appropriate primary measure is usable, evidence-supported questions per attempted generation, accompanied by failure rate and reviewer time. Automated repair and a second semantic verifier remain future extensions rather than completed features.

## 10.3 Baselines and Ablation Requirements

The system also exposes a BM25 retrieval condition with k1 equal to 1.2 and b equal to 0.75, using the same existing passage segmentation. This supplies a stronger lexical comparator than the original hash representation, but it is not yet the heading-based baseline requested for the final study. Heading-aware extraction, stable section provenance and sentence-aware context boundaries must be implemented and audited before that comparator can be claimed. BM25 and heading chunking themselves are established methods, not the proposed novelty.

The first completed comparison should hold retrieval fixed and vary the evidence contract, isolating its effect. A subsequent experiment crosses BM25 and heading-based passages with the contract. Citation-only and rationale-only ablations are needed to distinguish the source of any gain; those switches are not yet exposed by the current application. Include source-removal controls, paraphrased concepts and ambiguous-option cases. Measure whether a quotation is present separately from whether it supports the keyed answer, and whether an explanation exists separately from whether it correctly refutes a distractor.

The additional software checks are useful for reproducibility, but no live paired GPT/Gemini corpus study has been completed in this revision. The revised contribution is therefore an implemented initial evidence contract plus a falsifiable study design. Claims of higher effectiveness, lower cost or research novelty require the strong baseline, ablations and independent annotations described above.


## 10.4 Coverage Selection and Behavioral Diagnostics

The current revision adds an optional coverage-oriented selector. It represents passages using document-local term weights over Unicode unigrams and adjacent bigrams, preserving Vietnamese diacritics through NFC normalization. The author may separate requested concepts by semicolons or line breaks. The selector greedily rewards additional concept coverage and penalizes redundancy with selected passages. It stops at the requested depth or when no positive-utility passage remains. If no lexical evidence is found, generation fails with an explicit context error. The algorithm is lexical; adjacent bigrams are not a Vietnamese word segmenter or a learned semantic embedding.

The provisional selection utility weights mean incremental concept coverage by 0.75, maximum concept relevance by 0.25 and maximum similarity to selected passages by minus 0.25. These coefficients are engineering choices requiring development-set tuning and ablation. The mechanism builds on established coverage and diversification ideas; its inclusion does not establish algorithmic novelty. The relevant question is whether it reduces repeated evidence and improves accepted questions under an equal context budget, especially when several related concepts are requested. A multi-domain Vietnamese retrieval benchmark [25] supplies an important point of comparison and cautions against extrapolating from a single course.

A separate audited generation condition tests each generated item by solving it with supplied context, without context and after cyclically rotating the options. Solver prompts omit the generated key, explanation and quoted evidence. The rotated answer is mapped back to original option content. These observations are stored with the AI result and shown to the user. To bound cost, this condition accepts at most three questions and makes three additional solver calls per item. The existing generator is also the current solver; this is not an independent cross-model jury.

Option-order effects have already been studied [26], and context faithfulness and abstention have established prior work [27]. The HAU implementation uses these as diagnostics for generated Vietnamese assessment items. A correct no-context answer is compatible with pre-existing model knowledge and does not prove that the retrieved evidence was ignored. A stable response under one rotation does not establish semantic uniqueness. Repeated same-order controls, several permutations, independent expert labels and source-removal controls are required before drawing stronger conclusions.

Coverage selection and behavioral auditing are currently separate experimental conditions, not a completed fully crossed experiment. The audit uses the original retrieval path, while the coverage selector changes retrieval alone. This separation supports initial controlled comparisons. A later factorial study should vary retrieval, citation constraints and solver checks independently, keep the exact provider/model versions fixed and report failures alongside quality. Calls may repeat after a retry, and separate per-probe model snapshots are not yet persisted; collection therefore requires frozen runtime settings and explicit cost accounting.

The additional deterministic tests verify Vietnamese normalization, selection of distinct requested concepts, omission of duplicate passages, absence of arbitrary retrieval when lexical evidence is missing, hidden answer keys in solver prompts and correct label mapping after rotation. Such tests verify implementation behavior. No live corpus experiment currently demonstrates higher educational quality or lower reviewer workload. The contribution remains a falsifiable design and working prototype whose effectiveness must be established empirically.


# 10 Threats to Validity

Construct validity is threatened when automatic metrics are treated as substitutes for educational quality. The design mitigates this threat by separating retrieval, structure, grounding, and expert judgment. Nonetheless, each rating dimension requires examples and decision rules. Difficulty is particularly subjective and may depend on the learner population rather than document complexity alone.

Internal validity may be affected by provider nondeterminism, prompt changes, transient failures, rate limits, and model updates. Fixed configurations, randomized run order, repeated generation, and immutable traces reduce these risks. If the provider changes a model behind a stable name, the study may still experience hidden drift; collection should occur in a compact time window and report dates.

External validity is limited by the selected university, subjects, document types, and Vietnamese educational style. Results from architecture or information-technology materials may not transfer to law, design studios, or mathematics. The corpus must be described well enough for readers to judge transferability. A multi-institution corpus would improve generalization but may introduce licensing and taxonomy differences.

Conclusion validity depends on adequate sample size and correct handling of clustered observations. Items from the same document are correlated, and ratings from the same reviewer are correlated. Mixed-effects models or document-level bootstrap intervals are therefore preferable to treating every item as independent. Multiple parameter comparisons require correction.

Implementation validity concerns whether the experimental label matches the actual execution. The job trace, request validation, and focused tests reduce this threat. The current retriever name and algorithm must remain visible in the final article. Describing it as a neural embedding retriever would be inaccurate.

Finally, there is a risk of selective reporting. Failed jobs, invalid JSON, weak items, and negative hypotheses must remain in the dataset. The simulated numerical tables are illustrative only. They cannot establish a favorable or unfavorable effect and must be replaced before scientific submission.

<!-- PAGE -->
# 11 Conclusion

This paper presents an implementation-grounded protocol for evaluating RAG in Vietnamese multiple-choice question generation. HAU Exam provides runtime GPT and Gemini selection, three controlled context modes, a deterministic lexical hash-cosine retriever, asynchronous AI processing, structured-output validation, job-level generation traces, idempotent import, and faculty-scoped professional review. These features make the system suitable for a reproducible comparison without changing the production governance model.

The proposed evaluation does not reduce effectiveness to one score. It measures retrieval relevance, structural validity, source grounding, educational item quality, reviewer agreement, latency, context size, and failures. It also distinguishes evidence that the system is implemented correctly from evidence that RAG improves question quality. Focused implementation tests pass, while the displayed illustrative values remain explicitly simulated until replaced by measured corpus results.

The immediate next step is to freeze a legally usable Vietnamese corpus, identify target concepts and evidence spans, pre-register the parameter grid and primary endpoint, execute paired runs, and collect blinded expert ratings. The final article should replace the result shells with exported measurements, report all attempted runs, and interpret practical effect sizes alongside statistical significance.

The system design supports later research extensions. Dense Vietnamese retrieval, hybrid lexical-semantic retrieval, query rewriting, re-ranking, and evidence-aware distractor generation can be added as independent experimental arms. Because the trace records the method and model used for every job, these extensions can be compared without rewriting historical evidence.

The expected contribution is therefore both empirical and infrastructural: a defensible answer to whether the tested RAG configuration improves Vietnamese MCQs, and a reusable platform for evaluating future retrieval and generation methods under the same academic review constraints.

<!-- PAGE -->
# References

[1] P. Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks," in Advances in Neural Information Processing Systems 33, 2020, pp. 9459-9474. Source: https://arxiv.org/abs/2005.11401

[2] V. Karpukhin et al., "Dense Passage Retrieval for Open-Domain Question Answering," in Proceedings of EMNLP, 2020, pp. 6769-6781, doi: 10.18653/v1/2020.emnlp-main.550. Source: https://doi.org/10.18653/v1/2020.emnlp-main.550

[3] D. Q. Nguyen and A. T. Nguyen, "PhoBERT: Pre-trained Language Models for Vietnamese," in Findings of EMNLP, 2020, pp. 1037-1042. Source: https://doi.org/10.18653/v1/2020.findings-emnlp.92

[4] S. Es, J. James, L. Espinosa-Anke, and S. Schockaert, "RAGAS: Automated Evaluation of Retrieval Augmented Generation," in Proceedings of EACL System Demonstrations, 2024, pp. 150-158. Source: https://doi.org/10.18653/v1/2024.eacl-demo.16

[5] D. Rao and S. K. Saha, "Automatic Multiple Choice Question Generation From Text: A Survey," IEEE Transactions on Learning Technologies, vol. 13, no. 1, pp. 14-25, 2020. Source: https://doi.org/10.1109/TLT.2018.2889100

[6] G. Kurdi, J. Leo, B. Parsia, U. Sattler, and S. Al-Emari, "A Systematic Review of Automatic Question Generation for Educational Purposes," International Journal of Artificial Intelligence in Education, vol. 30, pp. 121-204, 2020. Source: https://doi.org/10.1007/s40593-019-00186-y

[7] G. Lai, Q. Xie, H. Liu, Y. Yang, and E. Hovy, "RACE: Large-scale ReAding Comprehension Dataset From Examinations," in Proceedings of EMNLP, 2017, pp. 785-794. Source: https://doi.org/10.18653/v1/D17-1082

[8] A. Vaswani et al., "Attention Is All You Need," in Advances in Neural Information Processing Systems 30, 2017, pp. 5998-6008. Source: https://arxiv.org/abs/1706.03762

[9] Y. Gao et al., "Retrieval-Augmented Generation for Large Language Models: A Survey," arXiv:2312.10997, 2023. Source: https://arxiv.org/abs/2312.10997

[10] S. Robertson and H. Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond," Foundations and Trends in Information Retrieval, vol. 3, no. 4, pp. 333-389, 2009. Source: https://doi.org/10.1561/1500000019

# References continued

[11] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks," in Proceedings of EMNLP-IJCNLP, 2019, pp. 3982-3992. Source: https://doi.org/10.18653/v1/D19-1410

[12] R. Mitkov, L. A. Ha, and N. Karamanis, "A Computer-Aided Environment for Generating Multiple-Choice Test Items," Natural Language Engineering, vol. 12, no. 2, pp. 177-194, 2006. Source: https://doi.org/10.1017/S1351324906004177

[13] K. Jarvelin and J. Kekalainen, "Cumulated Gain-Based Evaluation of IR Techniques," ACM Transactions on Information Systems, vol. 20, no. 4, pp. 422-446, 2002. Source: https://doi.org/10.1145/582415.582418

[14] T. Zhang, V. Kishore, F. Wu, K. Q. Weinberger, and Y. Artzi, "BERTScore: Evaluating Text Generation with BERT," in Proceedings of ICLR, 2020. Source: https://openreview.net/forum?id=SkeHuCVFDr

[15] J. Cohen, "A Coefficient of Agreement for Nominal Scales," Educational and Psychological Measurement, vol. 20, no. 1, pp. 37-46, 1960. Source: https://doi.org/10.1177/001316446002000104

[16] M. Friedman, "The Use of Ranks to Avoid the Assumption of Normality Implicit in the Analysis of Variance," Journal of the American Statistical Association, vol. 32, no. 200, pp. 675-701, 1937. Source: https://doi.org/10.1080/01621459.1937.10503522

[17] F. Wilcoxon, "Individual Comparisons by Ranking Methods," Biometrics Bulletin, vol. 1, no. 6, pp. 80-83, 1945. Source: https://doi.org/10.2307/3001968

[18] S. Holm, "A Simple Sequentially Rejective Multiple Test Procedure," Scandinavian Journal of Statistics, vol. 6, no. 2, pp. 65-70, 1979. Source: https://www.jstor.org/stable/4615733

[19] Z. Ji et al., "Survey of Hallucination in Natural Language Generation," ACM Computing Surveys, vol. 55, no. 12, article 248, 2023. Source: https://doi.org/10.1145/3571730

[20] P. E. McKnight and J. Najab, "Mann-Whitney U Test," in The Corsini Encyclopedia of Psychology, Wiley, 2010.

[21] G. Guinet, B. Omidvar-Tehrani, A. Deoras, and L. Callot, Automated Evaluation of Retrieval-Augmented Language Models with Task-Specific Exam Generation, Proceedings of ICML, PMLR 235, pp. 16773-16801, 2024. Source: https://proceedings.mlr.press/v235/guinet24a.html

[22] H. C. Yu et al., Enhancing Distractor Generation for Multiple-Choice Questions with Retrieval Augmented Pretraining and Knowledge Graph Integration, Findings of ACL, pp. 11019-11029, 2024. Source: https://doi.org/10.18653/v1/2024.findings-acl.655

[23] C.-J. Yu et al., Automating True-False Multiple-Choice Question Generation and Evaluation with Retrieval-based Accuracy Differential, INLG, pp. 198-212, 2024. Source: https://doi.org/10.18653/v1/2024.inlg-main.16

[24] L. Benedetto, S. Taslimipoor, and P. Buttery, A Survey on Automated Distractor Evaluation in Multiple-Choice Tasks, BEA, pp. 55-69, 2025. Source: https://doi.org/10.18653/v1/2025.bea-1.5

[25] Which Works Best for Vietnamese? A Practical Study of Information Retrieval Methods across Domains, Findings of EACL, 2026. Source: https://aclanthology.org/2026.findings-eacl.110/

[26] Large Language Models Sensitivity to The Order of Options in Multiple-Choice Questions, Findings of NAACL, 2024. Source: https://aclanthology.org/2024.findings-naacl.130/

[27] Context-faithful Prompting for Large Language Models, Findings of EMNLP, 2023. Source: https://aclanthology.org/2023.findings-emnlp.968/
