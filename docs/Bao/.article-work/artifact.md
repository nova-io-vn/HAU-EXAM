# Template execution contract

- Reference: `D:\Exam\docs\Bao\csnt_format.doc`
- SHA-256: `CAA2D41B880D7DA10A4FE1832DC9F0A84BDCE40A28197637AB6D7D179FD9810B`
- Reference type: legacy Microsoft Word binary document
- Intended pattern: IEEE-style scientific manuscript, inferred from recoverable template text describing title, abstract, keywords, authors, affiliations, two-column figure/table rules, equations, acknowledgments, and references.
- Preservation rule: the reference remains unchanged. The output is a new editable `.docx`.

## Page and typography system

- Page: A4 portrait.
- Margins: compact conference-paper margins, approximately 17 mm left/right and 18 mm top/bottom.
- Title block: one column, centered.
- Main text: two columns with a narrow gutter.
- Main font: Times New Roman, 10 pt.
- Title: Times New Roman, 16 pt, bold.
- Author line: Times New Roman, 11 pt.
- Affiliations and email: Times New Roman, 9 pt.
- Section headings: compact uppercase/bold hierarchy derived from IEEE conference conventions.
- Body: justified, single-spaced, first-line indentation.
- Tables: column-width tables with visible gray borders and light-gray header fill.

## Content flow

1. English title.
2. Authors, affiliations, and email addresses supplied by the user.
3. Abstract and keywords.
4. Introduction.
5. Related work.
6. Research questions and hypotheses.
7. HAU Exam RAG architecture.
8. Experimental methodology.
9. Planned result tables and analysis protocol.
10. Discussion, validity threats, and conclusion.
11. References.

## Fidelity limitations

- Exact pagination and proprietary binary styles from the legacy `.doc` could not be extracted in the sandbox.
- The output follows the recoverable IEEE-style structure rather than claiming byte-level template fidelity.
- The source file must remain byte-for-byte unchanged.
