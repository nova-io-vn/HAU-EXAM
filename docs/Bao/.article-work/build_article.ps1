$ErrorActionPreference = 'Stop'

$output = 'D:\Exam\docs\Bao\RAG_MCQ_Vietnamese_Educational_Materials_Draft.docx'
$work = 'D:\Exam\docs\Bao\.article-work\package'

function XmlEscape([string]$value) {
    if ($null -eq $value) { return '' }
    return [System.Security.SecurityElement]::Escape($value)
}

function RunXml([string]$text, [bool]$bold = $false, [bool]$italic = $false,
                [int]$size = 20, [bool]$superscript = $false) {
    $properties = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman"/>'
    $properties += "<w:sz w:val=`"$size`"/><w:szCs w:val=`"$size`"/>"
    if ($bold) { $properties += '<w:b/><w:bCs/>' }
    if ($italic) { $properties += '<w:i/><w:iCs/>' }
    if ($superscript) { $properties += '<w:vertAlign w:val="superscript"/>' }
    return "<w:r><w:rPr>$properties</w:rPr><w:t xml:space=`"preserve`">$(XmlEscape $text)</w:t></w:r>"
}

function ParagraphXml([string]$text, [string]$style = 'Normal', [string]$align = 'both',
                      [int]$before = 0, [int]$after = 80, [bool]$bold = $false,
                      [bool]$italic = $false, [int]$size = 20, [bool]$firstIndent = $true,
                      [bool]$keepNext = $false) {
    $indent = if ($firstIndent) { '<w:ind w:firstLine="240"/>' } else { '' }
    $keep = if ($keepNext) { '<w:keepNext/>' } else { '' }
    $pPr = "<w:pPr><w:pStyle w:val=`"$style`"/>$keep<w:jc w:val=`"$align`"/><w:spacing w:before=`"$before`" w:after=`"$after`" w:line=`"240`" w:lineRule=`"auto`"/>$indent</w:pPr>"
    return "<w:p>$pPr$(RunXml $text $bold $italic $size)</w:p>"
}

function HeadingXml([string]$text, [int]$level = 1) {
    if ($level -eq 1) {
        return ParagraphXml $text.ToUpperInvariant() 'Heading1' 'center' 160 80 $true $false 20 $false $true
    }
    return ParagraphXml $text 'Heading2' 'left' 120 50 $true $false 20 $false $true
}

function TableXml([string[]]$headers, [object[][]]$rows, [int[]]$widths) {
    $grid = ($widths | ForEach-Object { "<w:gridCol w:w=`"$_`"/>" }) -join ''
    $xml = '<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblLayout w:type="fixed"/>' +
           '<w:tblBorders><w:top w:val="single" w:sz="4" w:color="B7B7B7"/>' +
           '<w:left w:val="single" w:sz="4" w:color="B7B7B7"/><w:bottom w:val="single" w:sz="4" w:color="B7B7B7"/>' +
           '<w:right w:val="single" w:sz="4" w:color="B7B7B7"/><w:insideH w:val="single" w:sz="4" w:color="D9D9D9"/>' +
           '<w:insideV w:val="single" w:sz="4" w:color="D9D9D9"/></w:tblBorders>' +
           '<w:tblCellMar><w:top w:w="70" w:type="dxa"/><w:left w:w="80" w:type="dxa"/>' +
           '<w:bottom w:w="70" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr>' +
           "<w:tblGrid>$grid</w:tblGrid>"
    $xml += '<w:tr><w:trPr><w:tblHeader/></w:trPr>'
    for ($i = 0; $i -lt $headers.Count; $i++) {
        $xml += "<w:tc><w:tcPr><w:tcW w:w=`"$($widths[$i])`" w:type=`"dxa`"/><w:shd w:fill=`"E7E6E6`"/><w:vAlign w:val=`"center`"/></w:tcPr>" +
                (ParagraphXml ([string]$headers[$i]) 'TableText' 'center' 0 0 $true $false 16 $false $false) + '</w:tc>'
    }
    $xml += '</w:tr>'
    foreach ($row in $rows) {
        $xml += '<w:tr>'
        for ($i = 0; $i -lt $headers.Count; $i++) {
            $align = if ($i -eq 0 -or $headers.Count -le 3) { 'left' } else { 'center' }
            $xml += "<w:tc><w:tcPr><w:tcW w:w=`"$($widths[$i])`" w:type=`"dxa`"/><w:vAlign w:val=`"center`"/></w:tcPr>" +
                    (ParagraphXml ([string]$row[$i]) 'TableText' $align 0 0 $false $false 16 $false $false) + '</w:tc>'
        }
        $xml += '</w:tr>'
    }
    return $xml + '</w:tbl><w:p><w:pPr><w:spacing w:after="80"/></w:pPr></w:p>'
}

if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force }
New-Item -ItemType Directory -Path "$work\_rels", "$work\docProps", "$work\word" -Force | Out-Null

$body = New-Object System.Text.StringBuilder
[void]$body.Append((ParagraphXml 'Evaluating Retrieval-Augmented Generation for Multiple-Choice Question Generation from Vietnamese Educational Materials' 'Title' 'center' 0 120 $true $false 32 $false $true))

$authorRuns = (RunXml 'Bao Dinh Quoc' $true $false 22) + (RunXml '(1)' $false $false 16 $true) +
              (RunXml ', Trung Tran' $true $false 22) + (RunXml '(2)' $false $false 16 $true)
[void]$body.Append("<w:p><w:pPr><w:pStyle w:val=`"Author`"/><w:jc w:val=`"center`"/><w:spacing w:after=`"70`"/></w:pPr>$authorRuns</w:p>")
[void]$body.Append((ParagraphXml '(1) Faculty of Information Technology, Hanoi Architectural University, Hanoi, Vietnam' 'Affiliation' 'center' 0 10 $false $false 18 $false $false))
[void]$body.Append((ParagraphXml '(2) Faculty of Information Technology, Electric Power University, Hanoi, Vietnam' 'Affiliation' 'center' 0 10 $false $false 18 $false $false))
[void]$body.Append((ParagraphXml 'dqbao.dev@gmail.com, trungt@epu.edu.vn' 'Affiliation' 'center' 0 100 $false $true 18 $false $false))

# End the one-column title section and continue with a two-column body.
$singleSection = '<w:p><w:pPr><w:sectPr><w:type w:val="continuous"/><w:pgSz w:w="11907" w:h="16840"/>' +
                 '<w:pgMar w:top="1020" w:right="936" w:bottom="1020" w:left="936" w:header="500" w:footer="500" w:gutter="0"/>' +
                 '<w:cols w:num="1"/></w:sectPr></w:pPr></w:p>'
[void]$body.Append($singleSection)

$abstract = 'Automatic multiple-choice question generation can reduce the effort required to construct assessment items, but large language models may produce questions that are unsupported by the source material, ambiguous, or weakly aligned with a course taxonomy. This paper presents a reproducible framework for evaluating Retrieval-Augmented Generation (RAG) in the generation of Vietnamese multiple-choice questions from educational documents. The framework is implemented in the HAU Exam microservice platform and separates three experimental conditions: generation without document context, generation with the full document, and generation with top-k retrieved chunks. Each generation job records the context strategy, retrieval method, chunk size, overlap, top-k value, provider, model, and retrieved-chunk scores. The evaluation protocol combines retrieval metrics, automatic structural checks, source-grounded quality criteria, and blinded expert assessment of correctness, relevance, answerability, distractor quality, difficulty, and linguistic clarity. The manuscript specifies research questions, hypotheses, dataset construction, annotation procedures, and statistical analysis while leaving empirical result cells open until the controlled experiment is completed. The proposed design supports a fair comparison of RAG configurations and creates an auditable basis for studying Vietnamese educational question generation.'
[void]$body.Append((ParagraphXml ('Abstract-' + $abstract) 'Abstract' 'both' 0 70 $false $false 18 $false $false))
[void]$body.Append((ParagraphXml 'Keywords-Retrieval-Augmented Generation, multiple-choice question generation, Vietnamese educational materials, large language models, educational assessment.' 'Abstract' 'both' 0 100 $false $true 18 $false $false))

[void]$body.Append((HeadingXml 'I. Introduction'))
[void]$body.Append((ParagraphXml 'Constructing a reliable multiple-choice question (MCQ) bank is labor intensive because subject experts must select assessable knowledge, formulate an unambiguous stem, identify one defensible answer, design plausible distractors, and verify the resulting item against the learning material. Automated question generation can assist this process, but it does not remove the need for evidence, review, and quality control. In Vietnamese higher education, the challenge is amplified by specialized terminology, compound words, diacritics, mixed Vietnamese-English course content, and the limited availability of public domain-specific evaluation datasets.'))
[void]$body.Append((ParagraphXml 'Large language models can generate fluent questions from short instructions, yet fluency alone does not guarantee factual faithfulness. A model may introduce facts that do not occur in the course material, combine concepts from unrelated chapters, or produce distractors that are obviously incorrect. Retrieval-Augmented Generation (RAG) addresses part of this risk by retrieving passages from an external knowledge source and conditioning generation on those passages [1]. The key empirical question is not whether RAG can be connected to the generator, but whether it measurably improves the quality and traceability of Vietnamese MCQs under controlled conditions.'))
[void]$body.Append((ParagraphXml 'This study uses the HAU Exam platform as an experimental environment. The platform manages educational documents, asynchronous AI jobs, generated questions, review histories, and role-based workflows. Its AI service now supports three context strategies - NO_CONTEXT, FULL_DOCUMENT, and RAG - and persists a trace of the actual provider, model, chunking configuration, and retrieved passages used for every generation job. This design makes it possible to compare outputs without changing the question review workflow or inventing results in the user interface.'))
[void]$body.Append((ParagraphXml 'The contribution of this work is threefold. First, it defines an evaluation protocol that separates retrieval performance from generated-item quality. Second, it provides a reproducible software design in which model and retrieval metadata are immutable at the job level. Third, it proposes a Vietnamese expert-annotation rubric and statistical analysis plan suitable for a controlled study of educational MCQ generation.'))

[void]$body.Append((HeadingXml 'II. Related Work'))
[void]$body.Append((HeadingXml 'A. Retrieval-Augmented Generation' 2))
[void]$body.Append((ParagraphXml 'Lewis et al. introduced RAG as a combination of parametric generation and non-parametric memory accessed through retrieval [1]. The approach enables a generator to condition its output on evidence retrieved from an external corpus. Dense Passage Retrieval (DPR) demonstrated that dual-encoder representations can retrieve semantically related passages for open-domain question answering and can outperform strong sparse baselines in several settings [2]. These findings motivate retrieval-based grounding, but they do not directly establish that RAG improves educational MCQs or that a retriever trained for English open-domain questions transfers reliably to Vietnamese course materials.'))
[void]$body.Append((HeadingXml 'B. Automatic Multiple-Choice Question Generation' 2))
[void]$body.Append((ParagraphXml 'Automatic MCQ generation involves more than producing an interrogative sentence. A complete item contains a stem, one correct option, plausible distractors, and often an explanation or evidence reference. Reviews of MCQ generation systems identify answer selection, question formulation, distractor generation, and quality evaluation as distinct stages [5], [6]. The RACE dataset further illustrates that multiple-choice reading comprehension can require reasoning rather than surface matching [7]. Consequently, this study evaluates structural validity, content grounding, and distractor quality separately.'))
[void]$body.Append((HeadingXml 'C. Vietnamese Language Processing and RAG Evaluation' 2))
[void]$body.Append((ParagraphXml 'PhoBERT shows the value of language-specific pretraining for Vietnamese natural language processing [3]. Vietnamese segmentation and terminology should therefore be considered when choosing an embedding model or tokenization strategy. For evaluation, RAGAS separates retrieval and generation dimensions such as context relevance and faithfulness [4]. This study adopts that separation but adds educational criteria that require human judgment, including curriculum relevance, cognitive level, answer uniqueness, and distractor plausibility.'))

[void]$body.Append((HeadingXml 'III. Research Questions and Hypotheses'))
[void]$body.Append((ParagraphXml 'RQ1: Does RAG improve the factual faithfulness and source traceability of Vietnamese MCQs compared with generation without document context and generation using the full document?'))
[void]$body.Append((ParagraphXml 'RQ2: How do chunk size, overlap, and top-k retrieval affect retrieval relevance and final MCQ quality?'))
[void]$body.Append((ParagraphXml 'RQ3: Does RAG reduce invalid or unusable items, including questions with multiple correct answers, unsupported correct answers, or implausible distractors?'))
[void]$body.Append((ParagraphXml 'RQ4: What trade-off does RAG create among quality, latency, context length, and generation cost?'))
[void]$body.Append((ParagraphXml 'H1: The RAG condition will achieve higher source-grounding and expert correctness scores than NO_CONTEXT. H2: RAG will use less prompt context than FULL_DOCUMENT while maintaining or improving item quality. H3: Moderate chunk sizes and small top-k values will outperform extreme configurations because they provide focused evidence without excessive context noise. These hypotheses must be tested rather than assumed.'))

[void]$body.Append((HeadingXml 'IV. System Architecture'))
[void]$body.Append((HeadingXml 'A. Service Boundary and Data Flow' 2))
[void]$body.Append((ParagraphXml 'HAU Exam follows a microservice architecture. The AI Service owns educational documents, extraction, chunking, retrieval configuration, provider invocation, job state, and generation traces. The Question Service owns taxonomy, questions, options, review status, approval history, and assignment progress. RabbitMQ transports asynchronous generation events, while REST APIs are used for synchronous queries. This separation prevents the AI Service from bypassing question validation or approval.'))
[void]$body.Append((ParagraphXml 'A generation request creates an AI job and returns immediately. A background consumer extracts document text, prepares the selected context, invokes the configured model, validates the structured JSON output, and stores the result. The Question Service imports validated questions as drafts. Subject administrators retain responsibility for disciplinary review before a question can enter the approved bank.'))
[void]$body.Append((HeadingXml 'B. Experimental Context Strategies' 2))
$conditionRows = @(
    @('NO_CONTEXT', 'Instruction only', 'Baseline for unsupported generation'),
    @('FULL_DOCUMENT', 'Complete extracted text', 'Tests long-context generation'),
    @('RAG', 'Top-k retrieved chunks', 'Tests focused evidence grounding')
)
[void]$body.Append((TableXml @('Condition','Context supplied','Purpose') $conditionRows @(1250,1700,1800)))
[void]$body.Append((ParagraphXml 'The current reproducible retriever uses a deterministic hashed-term vector and cosine similarity, identified in the trace as LOCAL_HASH_COSINE_V1. This baseline is inexpensive and repeatable. A dense Vietnamese retriever may be added as a separate experimental arm, but its results must not be merged with the deterministic baseline because the retrieval methods represent different independent variables.'))
[void]$body.Append((HeadingXml 'C. Generation Trace and Reproducibility' 2))
[void]$body.Append((ParagraphXml 'For each question-generation job, the system stores context mode, retrieval method, provider, model, chunk size, overlap, top-k, total chunk count, retrieved chunk count, source length, context length, chunk indices, retrieval scores, and creation time. It does not store API keys, raw embedding vectors, or a duplicate of the full source text. Historical job details use the stored provider and model snapshot rather than the current runtime setting, preventing later configuration changes from corrupting experimental metadata.'))

[void]$body.Append((HeadingXml 'V. Experimental Methodology'))
[void]$body.Append((HeadingXml 'A. Corpus Construction' 2))
[void]$body.Append((ParagraphXml 'The evaluation corpus should contain Vietnamese educational materials from multiple subjects and document structures, such as lecture notes, textbook chapters, and instructor-approved handouts. Documents must be legally usable for research and stripped of unnecessary personal information. Each document is associated with subject, chapter, and topic identifiers. The corpus should be divided at the document level so that passages from one document do not leak across development and test sets.'))
[void]$body.Append((ParagraphXml 'A recommended initial design is 30-50 documents from at least three subject areas, with balanced document lengths and a manually identified set of assessable concepts. The final article must report document count, page count, token count, subject distribution, and exclusion criteria. These quantities are intentionally not fabricated in this draft.'))
[void]$body.Append((HeadingXml 'B. Controlled Generation Design' 2))
[void]$body.Append((ParagraphXml 'Each source unit is processed under all three context strategies using the same provider, model, prompt schema, requested difficulty distribution, temperature, and question count. The paired design controls for source difficulty and enables within-document comparison. RAG configurations vary chunk size, overlap, and top-k according to a pre-registered grid. The generation order should be randomized, and reviewers should not see the condition label. Failed jobs, retries, and invalid JSON outputs remain part of the operational analysis rather than being silently discarded.'))
$factorRows = @(
    @('Context mode', 'NO_CONTEXT; FULL_DOCUMENT; RAG'),
    @('Chunk size', '300; 500; 800 tokens'),
    @('Overlap', '0; 50; 80 tokens'),
    @('Top-k', '1; 3; 5'),
    @('Model', 'Fixed within the main experiment'),
    @('Replicates', '[Enter planned runs per configuration]')
)
[void]$body.Append((TableXml @('Factor','Levels') $factorRows @(1700,3050)))
[void]$body.Append((HeadingXml 'C. Evaluation Metrics' 2))
$metricRows = @(
    @('Retrieval', 'Recall@k, MRR, nDCG@k, context precision'),
    @('Structure', 'Valid JSON, four options, one keyed answer'),
    @('Grounding', 'Answer support and faithfulness to source'),
    @('Item quality', 'Relevance, clarity, answerability, distractors'),
    @('Operation', 'Latency, context characters, failure rate, cost')
)
[void]$body.Append((TableXml @('Dimension','Measures') $metricRows @(1450,3300)))
[void]$body.Append((ParagraphXml 'Retrieval relevance is evaluated against passages marked by experts as sufficient evidence for each target concept. Generated-item validity is checked automatically before expert review. Human reviewers then rate each item on a five-point scale for factual correctness, curriculum relevance, linguistic clarity, uniqueness of the correct answer, distractor plausibility, and difficulty suitability. An item is usable only when the stem is answerable from the source, exactly one option is defensible, and no option depends on information absent from the material.'))
[void]$body.Append((HeadingXml 'D. Human Annotation Protocol' 2))
[void]$body.Append((ParagraphXml "At least two reviewers with subject knowledge independently assess each item. Items are shown in randomized order without model or retrieval labels. Reviewers receive a rubric with examples of unsupported claims, ambiguous stems, trivial distractors, and difficulty mismatch. Inter-rater agreement should be reported using weighted Cohen's kappa for ordinal dimensions and a suitable agreement statistic for binary usability. Disagreements are resolved only after independent scores have been recorded."))
[void]$body.Append((HeadingXml 'E. Statistical Analysis' 2))
[void]$body.Append((ParagraphXml 'The primary analysis compares paired outputs from the same source unit. If ordinal scores do not satisfy parametric assumptions, the Friedman test can compare the three context conditions, followed by paired Wilcoxon signed-rank tests with Holm correction. Binary usability may be analyzed with a mixed-effects logistic model or a paired categorical test, depending on sample size. The report should include confidence intervals and effect sizes rather than relying only on p-values. Retrieval hyperparameters should be selected on the development set and evaluated once on the held-out test set.'))

[void]$body.Append((HeadingXml 'VI. Results and Analysis'))
[void]$body.Append((ParagraphXml 'This section is reserved for measured results after the controlled experiment. Values marked TBD must be replaced with exported job traces and blinded review scores. The paper should report all attempted runs, including failures, to avoid survivorship bias.'))
$resultRows = @(
    @('NO_CONTEXT', 'TBD', 'TBD', 'TBD', 'TBD'),
    @('FULL_DOCUMENT', 'TBD', 'TBD', 'TBD', 'TBD'),
    @('RAG', 'TBD', 'TBD', 'TBD', 'TBD')
)
[void]$body.Append((TableXml @('Condition','Valid %','Grounding','Quality','Latency') $resultRows @(1100,800,950,950,950)))
$humanRows = @(
    @('Correctness', 'TBD', 'TBD', 'TBD'),
    @('Clarity', 'TBD', 'TBD', 'TBD'),
    @('Distractor quality', 'TBD', 'TBD', 'TBD'),
    @('Usable items', 'TBD', 'TBD', 'TBD')
)
[void]$body.Append((TableXml @('Criterion','No context','Full doc.','RAG') $humanRows @(1600,1050,1050,1050)))
[void]$body.Append((ParagraphXml 'The final analysis should connect retrieval behavior to item-level outcomes. For example, a high retrieval score does not necessarily imply that the correct evidence was retrieved, and a faithful question may still have weak distractors. Error analysis should therefore classify retrieval misses, evidence misuse, unsupported answers, multiple-correct-answer cases, language defects, taxonomy mismatch, and difficulty mismatch. Representative examples may be included only after removing sensitive or copyrighted source text beyond what is necessary for analysis.'))

[void]$body.Append((HeadingXml 'VII. Discussion'))
[void]$body.Append((ParagraphXml 'The central comparison distinguishes access to information from effective use of information. NO_CONTEXT measures how much the model relies on parametric knowledge. FULL_DOCUMENT tests whether broad context is sufficient, but long inputs may dilute relevant evidence or exceed provider limits. RAG attempts to focus the prompt on a small evidence set. If RAG improves grounding without improving distractors, the result would indicate that retrieval helps factual support but does not solve the complete MCQ construction problem.'))
[void]$body.Append((ParagraphXml 'The deterministic retriever offers reproducibility and low operational cost, but lexical hashing may miss Vietnamese paraphrases and semantically related passages with little token overlap. A dense Vietnamese encoder could improve semantic matching, while also introducing model-version, embedding, and index-management variables. The article should therefore report the retriever as carefully as the generator.'))
[void]$body.Append((ParagraphXml 'From a system perspective, RAG does not replace authorization or academic review. Generated questions remain drafts, faculty scope is enforced by backend services, and approval history remains immutable. These controls are important because a technically grounded question may still violate curriculum scope or assessment policy.'))

[void]$body.Append((HeadingXml 'VIII. Threats to Validity'))
[void]$body.Append((ParagraphXml 'Construct validity may be limited if automatic metrics are treated as substitutes for educational quality. The study mitigates this risk by combining retrieval measures, structural checks, and expert ratings. Internal validity may be affected by provider nondeterminism, rate limits, retries, or prompt changes; immutable job traces and fixed configurations reduce these threats. External validity is limited by the selected subjects, institutions, and document styles. Conclusions should not be generalized to all Vietnamese education without a broader corpus. Reviewer familiarity with the source material and disagreement about difficulty are additional threats that require a documented rubric and agreement analysis.'))

[void]$body.Append((HeadingXml 'IX. Conclusion'))
[void]$body.Append((ParagraphXml 'This paper defines a reproducible approach for evaluating RAG in Vietnamese MCQ generation. The HAU Exam implementation supports controlled comparison among no-context, full-document, and retrieved-context generation while preserving the actual provider, model, retrieval configuration, and chunk-level evidence metadata for each job. The proposed protocol evaluates retrieval quality, item validity, source grounding, expert-rated educational quality, and operational cost. The next step is to execute the registered experiment, replace the open result cells with measured values, and report both statistically significant effects and practical effect sizes.'))

[void]$body.Append((HeadingXml 'References'))
$references = @(
    '[1] P. Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks," in Advances in Neural Information Processing Systems 33, 2020, pp. 9459-9474.',
    '[2] V. Karpukhin et al., "Dense Passage Retrieval for Open-Domain Question Answering," in Proc. EMNLP, 2020, pp. 6769-6781, doi: 10.18653/v1/2020.emnlp-main.550.',
    '[3] D. Q. Nguyen and A. T. Nguyen, "PhoBERT: Pre-trained Language Models for Vietnamese," in Findings of EMNLP, 2020, pp. 1037-1042.',
    '[4] S. Es, J. James, L. Espinosa-Anke, and S. Schockaert, "RAGAS: Automated Evaluation of Retrieval Augmented Generation," in Proc. EACL System Demonstrations, 2024, pp. 150-158.',
    '[5] D. Rao and S. K. Saha, "Automatic Multiple Choice Question Generation From Text: A Survey," IEEE Trans. Learning Technologies, vol. 13, no. 1, pp. 14-25, 2020.',
    '[6] G. Kurdi, J. Leo, B. Parsia, U. Sattler, and S. Al-Emari, "A Systematic Review of Automatic Question Generation for Educational Purposes," Int. J. Artif. Intell. Educ., vol. 30, pp. 121-204, 2020.',
    '[7] G. Lai, Q. Xie, H. Liu, Y. Yang, and E. Hovy, "RACE: Large-scale ReAding Comprehension Dataset From Examinations," in Proc. EMNLP, 2017, pp. 785-794.',
    '[8] A. Vaswani et al., "Attention Is All You Need," in Advances in Neural Information Processing Systems 30, 2017, pp. 5998-6008.'
)
foreach ($reference in $references) {
    [void]$body.Append((ParagraphXml $reference 'Reference' 'both' 0 35 $false $false 16 $false $false))
}

$finalSection = '<w:sectPr><w:pgSz w:w="11907" w:h="16840"/><w:pgMar w:top="1020" w:right="936" w:bottom="1020" w:left="936" w:header="500" w:footer="500" w:gutter="0"/><w:cols w:num="2" w:space="360"/><w:docGrid w:linePitch="240"/></w:sectPr>'

$documentXml = @"
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>$($body.ToString())$finalSection</w:body>
</w:document>
"@

$stylesXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman"/><w:sz w:val="20"/><w:szCs w:val="20"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="80" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:pPr><w:jc w:val="both"/><w:spacing w:after="80" w:line="240" w:lineRule="auto"/><w:ind w:firstLine="240"/></w:pPr><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:next w:val="Author"/><w:qFormat/><w:pPr><w:keepNext/><w:jc w:val="center"/><w:spacing w:after="120"/><w:ind w:firstLine="0"/></w:pPr><w:rPr><w:b/><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="32"/><w:szCs w:val="32"/><w:color w:val="000000"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Author"><w:name w:val="Author"/><w:basedOn w:val="Normal"/><w:next w:val="Affiliation"/><w:pPr><w:jc w:val="center"/><w:ind w:firstLine="0"/></w:pPr><w:rPr><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Affiliation"><w:name w:val="Affiliation"/><w:basedOn w:val="Normal"/><w:pPr><w:jc w:val="center"/><w:ind w:firstLine="0"/></w:pPr><w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Abstract"><w:name w:val="Abstract"/><w:basedOn w:val="Normal"/><w:pPr><w:jc w:val="both"/><w:ind w:firstLine="0"/></w:pPr><w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="Heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:jc w:val="center"/><w:spacing w:before="160" w:after="80"/><w:ind w:firstLine="0"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="20"/><w:szCs w:val="20"/><w:color w:val="000000"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="Heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="50"/><w:ind w:firstLine="0"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:i/><w:sz w:val="20"/><w:szCs w:val="20"/><w:color w:val="000000"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="TableText"><w:name w:val="Table Text"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="0" w:line="200" w:lineRule="auto"/><w:ind w:firstLine="0"/></w:pPr><w:rPr><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Reference"><w:name w:val="Reference"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="35" w:line="200" w:lineRule="auto"/><w:ind w:left="280" w:hanging="280"/></w:pPr><w:rPr><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr></w:style>
</w:styles>
'@

$settingsXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:zoom w:percent="100"/><w:defaultTabStop w:val="720"/><w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>
'@

$fontTableXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:fonts xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:font w:name="Times New Roman"><w:family w:val="roman"/><w:pitch w:val="variable"/></w:font></w:fonts>
'@

$contentTypes = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/><Override PartName="/word/fontTable.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.fontTable+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/><Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/></Types>
'@

$rootRels = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/></Relationships>
'@

$documentRels = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/fontTable" Target="fontTable.xml"/></Relationships>
'@

$coreXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>Evaluating Retrieval-Augmented Generation for Multiple-Choice Question Generation from Vietnamese Educational Materials</dc:title><dc:creator>Bao Dinh Quoc; Trung Tran</dc:creator><dc:subject>Retrieval-Augmented Generation and Vietnamese MCQ generation</dc:subject><dc:description>Editable scientific manuscript draft</dc:description><cp:lastModifiedBy>Bao Dinh Quoc; Trung Tran</cp:lastModifiedBy><dcterms:created xsi:type="dcterms:W3CDTF">2026-11-09T00:00:00Z</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">2026-11-09T00:00:00Z</dcterms:modified></cp:coreProperties>
'@

$appXml = @'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Application>Microsoft Office Word</Application><DocSecurity>0</DocSecurity><ScaleCrop>false</ScaleCrop><Company>Hanoi Architectural University</Company><AppVersion>16.0000</AppVersion></Properties>
'@

$files = @{
    '[Content_Types].xml' = $contentTypes
    '_rels\.rels' = $rootRels
    'word\document.xml' = $documentXml
    'word\styles.xml' = $stylesXml
    'word\settings.xml' = $settingsXml
    'word\fontTable.xml' = $fontTableXml
    'word\_rels\document.xml.rels' = $documentRels
    'docProps\core.xml' = $coreXml
    'docProps\app.xml' = $appXml
}
foreach ($entry in $files.GetEnumerator()) {
    $path = Join-Path $work $entry.Key
    $parent = Split-Path -Parent $path
    if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
    [IO.File]::WriteAllText($path, $entry.Value, [Text.UTF8Encoding]::new($false))
}

if (Test-Path -LiteralPath $output) { Remove-Item -LiteralPath $output -Force }
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($work, $output, [System.IO.Compression.CompressionLevel]::Optimal, $false)
Write-Output $output
