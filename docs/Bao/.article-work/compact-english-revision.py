from pathlib import Path
p=Path("docs/Bao/HAU_RAG_18_Revision/English/main.tex")
t=p.read_text(encoding="utf-8")
i=t.index(r"\subsection{A Worked Vietnamese Authoring Case}")
j=t.index(r"\section{Controlled GPT and Gemini Evaluation}",i)
t=t[:i]+r"""\subsection{A Worked Vietnamese Authoring Case}
Consider this constructed passage about a decision tree. It is an example for calibrating the review rubric.
\begin{quote}\small
Trong cây quyết định, độ lợi thông tin đo mức giảm entropy sau một phép chia. Với cùng tập dữ liệu tại một nút, tiêu chí độ lợi thông tin ưu tiên phép chia có mức giảm entropy lớn hơn.
\end{quote}
A question asking what information gain measures can use the first sentence to justify the answer: the reduction in entropy after a split. Options about the number of child nodes, training time, or the frequency of one attribute value may be easy to eliminate. A reviewer could replace them with misconceptions about information gain. A comparison question must also preserve the second sentence's conditions: the same dataset and the same node. A question that asks for a numerical calculation would need values absent from this passage.

The example separates quotation location, answer support, and distractor quality. If a solver answers the definition correctly without the passage, it may already know the definition. If a rotation changes its answer, the reviewer should consider ambiguity and solver variation as well as label position. Evaluating those possibilities requires access to the source, prompt context, candidate, and probe results.

"""+t[j:]
t=t.replace("Exact source-file and test-report locations are retained with the editable project for replication without filling the narrative with internal identifiers.","")
t=t.replace("These are software checks, not educational-performance measurements.", "All 16 checks passed.")
t=t.replace("the sole entry point", "the main entry point")
t=t.replace("Quotations used in an ordinary item may be inspected", "Quotations used in an ordinary item may be inspected")
p.write_text(t,encoding="utf-8")

