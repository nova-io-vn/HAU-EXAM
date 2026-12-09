from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
import json,re
base = Path("docs/Bao/HAU_RAG_18_Revision")
en = base / "English/main.tex"
j = json.loads(Path("docx/Bao/ket-qua-pilot-rag.json").read_text(encoding="utf-8"))
modes = ["NO_CONTEXT","FULL_DOCUMENT","RAG","BM25_RAG","COVERAGE_RAG","EVIDENCE_RAG","AUDITED_RAG"]
by_key = {(a["provider"], a["contextMode"]): a for a in j["attempts"]}
assert len(by_key) == 14 and all(a["status"] == "COMPLETED" and a["candidateCount"] == 1 for a in by_key.values())
labels_en = ["No context","Full document","Hash-cosine","BM25","Coverage","Evidence","Audited"]
labels_vi = ["Không ngữ cảnh","Toàn văn","Hash-cosine","BM25","Độ bao phủ","Bằng chứng","Kiểm tra lại"]
def wait(ms, vi):
    s = str((Decimal(ms)/1000).quantize(Decimal(".01"), rounding=ROUND_HALF_UP))
    return s.replace(".", "{,}") if vi else s
def table(vi=False):
    rows = []
    for mode,label in zip(modes, labels_vi if vi else labels_en):
        gem = by_key["GEMINI", mode]
        gpt = by_key["OPENAI", mode]
        fields = ["retrievedChunkCount","contextCharacters"]
        assert all(gem["trace"][f] == gpt["trace"][f] for f in fields)
        rows.append(" & ".join([label,*[str(gem["trace"][f]) for f in fields],wait(gem["observedWaitMs"], vi),wait(gpt["observedWaitMs"], vi)]) + r"\\")
    c = "Ngữ cảnh và thời gian chờ phía máy khách trong pilot. Mỗi ô thời gian là một tác vụ." if vi else "Supplied context and client-observed waiting time. Each time cell represents one job."
    hdr = "Điều kiện & Số đoạn & Số ký tự & Gemini (giây) & GPT (giây)" if vi else "Condition & Passages & Characters & Gemini (s) & GPT (s)"
    return r"""\begin{table}[!htbp]
\caption{"""+c+r"""}\label{tab:pilot}
\centering\small
\begin{tabularx}{\textwidth}{@{}Yrrrr@{}}\toprule
"""+hdr+r"""\\\midrule
"""+ '\n'.join(rows)+r"""
\bottomrule
\end{tabularx}
\end{table}"""
def replace_between(text,start,end,new):
    a = text.index(start)
    return text[:a] + new.rstrip() + "\n\n" + text[text.index(end,a+len(start)):]
english = en.read_text(encoding="utf-8").replace("HAU Exam","HAU EXAM")
english = replace_between(english,r"\begin{abstract}",r"\keywords",r"""\begin{abstract}
Retrieving a relevant passage for a multiple-choice question does not guarantee that the question has a unique supported answer or plausible distractors. We study these problems in HAU EXAM, a system for authoring questions from Vietnamese educational materials. The implementation separates concept-coverage retrieval, validation of source quotations and option rationales, and three answer probes that test agreement with the generated key and stability under option rotation. Sixteen focused software checks passed. In a local pilot on one Vietnamese history document and one authoring task, GPT-4.1 mini and Gemini 3.1 Flash-Lite each produced one structurally valid candidate in all seven conditions (14 of 14 jobs overall). A preliminary, unblinded review of four candidates gave scores from 8 to 9 out of 10 and identified ambiguous wording and weak distractors. The pilot establishes feasibility for this task. A document-level paired study with blinded reviewers is needed to estimate effects on usable question yield, review effort, and cost.""")
english = replace_between(english,"The evidence reported here is deliberately bounded.",r"\section{Related Work",r"""We report two kinds of evidence. Sixteen deterministic checks verify specific software behaviors. A single-task pilot compares the execution of seven conditions with two named model versions and provides inspectable examples of answer and distractor errors. The larger, blinded experiment in Sections 6 and 7 remains a protocol. It defines how to measure educational utility while keeping faculty approval in the workflow.""")
english = english.replace(r"$0\leq o<L$",r"$0\leq o\leq\min(500,L-1)$")
english = english.replace("Blinded Answer Reconstruction","Answer Reconstruction with the Key Hidden").replace("a more expensive semantic retriever", "a semantic retriever")
english = replace_between(english,r"\subsection{What Can and Cannot Be Concluded}",r"\section{Limitations and Threats",r"""\subsection{Local Pilot and Experimental Record}
On 30 November 2026, we ran a pilot on local Docker using a Vietnamese history document (\emph{Lịch sử đảng.docx}). We requested one Vietnamese question at medium difficulty per job, with the same task for both models. The topic was the National Conference at Tân Trào and the August Revolution of 1945. The retrieval query listed two facets: the conference and the August 1945 General Uprising. The export stores the source SHA-256, task parameters, job traces, and candidate outputs. The source was split into nine overlapping windows for retrieval conditions, using 500 whitespace-delimited units per window, 80 units of overlap, and maximum depth three.

The initial connectivity and output checks revealed distinct implementation problems. GPT-4.1 mini passed the connection check, but all seven submitted generation jobs failed structured-output validation. Gemini 2.5 Flash failed its connection check and had no submitted generation jobs. A rerun after the provider adapter changes used \texttt{gpt-4.1-mini} and \texttt{gemini-3.1-flash-lite}. All 14 submitted jobs completed and returned one validated candidate each. Because the Gemini model changed, results from the two runs do not estimate an adapter-only effect.

\subsection{Context Size and Client Waiting Time}
Table~\ref{tab:pilot} reports trace and timing data from the rerun. Coverage selected one passage, index 2, for both models. Hash-cosine selected indexes 2, 7 and 6, and BM25 selected 2, 3 and 8. All three retrieved the same first passage. Coverage supplied 2,483 characters, about 65.6\% fewer than hash-cosine for this task, including the context formatting recorded by the service. This is a change in supplied text length; the study has no independent evidence-span labels or billed token counts for this pilot.

__TABLE__

The unrounded median client wait across the seven jobs was 21.376 seconds for Gemini and 4.669 seconds for GPT. Each model and condition was run once, sequentially. The times include queuing and polling and may reflect transient provider and network conditions. The observations document what occurred during the run. They do not estimate a general latency difference between the models or rank the retrieval methods by processing speed.

\subsection{Preliminary Item Review and Answer Probes}
One reviewer, aware of the model and condition, examined the four candidates from the evidence and audited modes against the source. The review used five dimensions in this order: source support, answer uniqueness, plausible distractors, topic alignment, and clarity. Each dimension was scored from 0 to 2. The Gemini evidence and audited candidates received $(2,2,1,2,2)$ and $(2,1,1,2,2)$, for totals of 9 and 8. The corresponding GPT candidates received $(2,2,1,2,1)$ and $(2,2,2,2,1)$, for totals of 8 and 9. These scores describe four individual candidates.

The Gemini audited question keyed the Japanese military and used the Trần Trọng Kim government as a distractor. Asking explicitly for the opponent named in the passage would remove a possible ambiguity. The GPT candidates used a superlative about the most important decision. Asking for the decision stated in the passage would make the criterion explicit. Both audited candidates agreed with the generated key with and without evidence and retained the same option content after rotation. The solver used the same runtime provider as generation. Stable answers thus coexisted with issues a reviewer could identify.

\subsection{Implications for the Larger Study}
The trace documents a reduction in supplied characters and illustrates why structural validation and answer stability are insufficient proxies for review quality. The protocol should retain failed jobs, check whether coverage leaves out necessary corroborating passages, and measure the effort to replace ambiguous stems or weak distractors. Retries can repeat provider calls, and a batch can fail validation because of one invalid item. Actual usage and invoices were not collected in this run, so it supports no monetary cost estimate or cost-saving claim.""".replace("__TABLE__",table()))
english = replace_between(english,r"\section{Conclusion}",r"\begin{thebibliography}",r"""\section{Conclusion}
HAU EXAM combines three separable interventions for Vietnamese multiple-choice question authoring: concept-coverage retrieval, a source-evidence contract, and answer reconstruction with the generated key hidden. Sixteen checks verified selected software behaviors. On a single Vietnamese history task, all 14 jobs completed after the adapter changes, and the coverage mode supplied one passage where the two lexical baselines supplied three. The four preliminary item reviews identified distractor and wording problems, including in items whose answers stayed stable under rotation.

The next step is a frozen-corpus study with paired tasks, documented model versions, independent blinded reviewers, and measured provider usage. Usable items per requested item, correction time, and cost per usable item are the outcomes needed to judge whether these interventions improve authoring practice.""")
english = english.replace(r"\setlength{\emergencystretch}{1.5em}",r"""\setlength{\emergencystretch}{2em}
\hyphenpenalty=10000
\exhyphenpenalty=10000""")
en.write_text(english,encoding="utf-8")
(base.parent / ".article-work" / "pilot-table-vi.tex").write_text(table(True),encoding="utf-8")

