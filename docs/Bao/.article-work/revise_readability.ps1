$ErrorActionPreference = 'Stop'
$root = 'D:\Exam\docs\Bao\.article-work'
$paperPath = Join-Path $root 'springer_paper.md'
$paper = [IO.File]::ReadAllText($paperPath)
$map = [ordered]@{
 'LOCAL_HASH_COSINE_V1'='the deterministic hash and cosine retriever'
 'NO_CONTEXT'='No source context'
 'FULL_DOCUMENT'='Full document context'
 'ai_generation_traces'='the generation trace table'
 'QuestionSource.AI'='AI origin'
 'DRAFT'='draft'
 'SYSTEM_ADMIN'='system administrator'
 'SUBJECT_ADMIN'='faculty administrator'
 'USER'='lecturer'
 'SOURCE_CHUNK_'='Source passage '
 'RETRIEVAL_MISS'='missing evidence'
 'PARTIAL_EVIDENCE'='incomplete evidence'
 'UNSUPPORTED_STEM'='unsupported stem'
 'UNSUPPORTED_ANSWER'='unsupported answer'
 'MULTIPLE_CORRECT'='multiple defensible answers'
 'NO_CORRECT_OPTION'='no correct option'
 'TRIVIAL_DISTRACTOR'='implausible distractor'
 'DUPLICATE_OPTION'='duplicate option'
 'LANGUAGE_AMBIGUITY'='ambiguous language'
 'TAXONOMY_MISMATCH'='curriculum mismatch'
 'DIFFICULTY_MISMATCH'='difficulty mismatch'
 'SOURCE_LEAKAGE'='source leakage'
}
foreach ($key in $map.Keys) { $paper = $paper.Replace($key,$map[$key]) }
$paper = $paper.Replace('`','')
$start = $paper.IndexOf('## 4.7 User-Facing System Evidence')
$end = $paper.IndexOf('# 5 Experimental Design',$start)
if ($start -ge 0 -and $end -gt $start) {
 $replacement = @'
## 4.7 Operational Use and Research Value

HAU Exam is available at https://exam.nova.io.vn/. Its generation interface allows lecturers to choose a source document, a subject and chapter, the number and difficulty of questions, and one of the three context strategies. GPT and Gemini are selected through the existing AI settings. Each completed generation remains subject to faculty review. The interface therefore places the experiment inside a realistic question-authoring process.

The research contribution depends on linking each generated item to the evidence supplied to its model and the judgment subsequently made by a reviewer. A login screen or a public landing page cannot establish that link, so these decorative screenshots have been removed. Figures 1 to 5 instead explain the experimental controls, retrieval mechanism, recorded evidence, review flow, and evaluation criteria. Their purpose is to show how the central hypothesis can be tested and why the resulting measurements can be interpreted.

## 4.8 Illustrative Retrieval Calculation

Consider an extracted document containing 1,200 whitespace-separated units. With a passage length of 500 units and an overlap of 80, consecutive passages start at positions 1, 421, and 841; the last passage contains the remaining 360 units. Selecting two passages supplies at most 1,000 units before source labels are added, compared with 1,200 units in the full-document condition. This is an analytical example computed from the implemented segmentation rule, rather than a measured provider result. It demonstrates how passage length, overlap, and retrieval depth jointly determine context size.

The example also exposes two methodological cautions. Whitespace units in Vietnamese often correspond to syllables rather than complete words, and they do not equal the subword tokens billed by GPT or Gemini. Furthermore, overlapping passages can repeat evidence. A smaller retrieved context therefore does not automatically mean more informative context or lower billed cost. Retrieval relevance, redundancy, actual provider usage, and item quality must be measured separately.

The causal contrast is specific: within a fixed model and source task, does selecting evidence improve the generated question relative to supplying the complete document or no document? Comparing this contrast between GPT and Gemini then tests whether the value of retrieval depends on the generator. A model with stronger parametric knowledge may score well without evidence while still producing weak source traceability. A model that follows retrieved evidence closely may improve factual support without improving distractor quality. These are distinct findings with different implications for an academic question bank.

'@
 $paper = $paper.Substring(0,$start) + $replacement + "`r`n" + $paper.Substring($end)
}
$paper = $paper.Replace('Fig. 7. Evaluation model','Fig. 5. Evaluation model')
$paper = $paper.Replace('The open result tables in this draft are a deliberate safeguard against inventing favorable values before the experiment.','The simulated numerical tables are illustrative only. They cannot establish a favorable or unfavorable effect and must be replaced before scientific submission.')
[IO.File]::WriteAllText($paperPath,$paper,[Text.UTF8Encoding]::new($false))

# Keep the diagrams consistent with the readable terminology.
$figPath = Join-Path $root 'make_figures.ps1'
$fig = [IO.File]::ReadAllText($figPath)
$fig = $fig.Replace('LOCAL_HASH_COSINE_V1','Hash and cosine')
$fig = $fig.Replace('NO_CONTEXT','No source context').Replace('FULL_DOCUMENT','Full document context')
$fig = $fig.Replace('ai_generation_traces','the generation trace table')
$fig = $fig.Replace('Immutable job-linked metadata','Job-linked metadata')
$fig = $fig.Replace('DRAFT','draft')
[IO.File]::WriteAllText($figPath,$fig,[Text.UTF8Encoding]::new($false))

# Table labels use the same names as the prose.
$builderPath = Join-Path $root 'build_springer_article.ps1'
$builder = [IO.File]::ReadAllText($builderPath)
$builder = $builder.Replace("'NO_CONTEXT'","'No source'").Replace("'FULL_DOCUMENT'","'Full document'")
$builder = $builder.Replace('NO_CONTEXT; FULL_DOCUMENT; RAG','No source; Full document; RAG')
$builder = $builder.Replace('SIMULATED EXAMPLE ONLY','Simulated example only')
$builder = $builder.Replace('contextMode','context strategy').Replace('chunkSize','passage size').Replace('topK','retrieval depth')
$builder = $builder.Replace('totalChunks','total passages').Replace('retrievedChunks','selected passages')
$builder = $builder.Replace('createdAt','creation time')
$builder = $builder.Replace('w:val="000000"','w:val="000000"')
[IO.File]::WriteAllText($builderPath,$builder,[Text.UTF8Encoding]::new($false))
Write-Output 'Revised prose, figure labels, and table terminology.'
