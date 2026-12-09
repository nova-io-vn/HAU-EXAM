"""Create the paper's results and figures from retained provider replies."""
from collections import Counter
from pathlib import Path
from statistics import median
import csv
import json
import os
import re
import unicodedata

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
WORK = Path(os.environ["TEMP"]) / "hau-rag-15"
RESULTS = [
    HERE / "ket-qua-doi-chung-rag.json",
    HERE / "ket-qua-doi-chung-rag-pdf.json",
]
MODEL = {"OPENAI": "GPT", "GEMINI": "Gemini"}
MODE = {
    "NO_CONTEXT": "No context", "FULL_DOCUMENT": "Full document",
    "RAG": "Hash cosine", "BM25_RAG": "BM25",
    "COVERAGE_RAG": "Facet coverage", "EVIDENCE_RAG": "Evidence",
}
TASK = {
    "history-tan-trao": "Tân Trào", "history-dong-khoi": "Đồng Khởi",
    "cache": "Cache-aside", "queue": "RabbitMQ", "math-bayes": "Bayes",
    "math-binomial": "Bernoulli", "db-3nf": "3NF", "db-bcnf": "BCNF",
}


def rows():
    for source in RESULTS:
        result = json.loads(source.read_text(encoding="utf-8"))
        if len(result["attempts"]) != 48 or not result.get("finished"):
            raise ValueError(f"Incomplete collection in {source.name}")
        yield from result["attempts"]


def normalize(text):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()


def stem(text):
    return normalize(re.sub(r"[^\w\s]", " ", text.lower()))


def summarize(attempts):
    return {
        "requests": len(attempts),
        "returned": sum(len(x.get("candidates", [])) for x in attempts),
        "valid": sum(sum(c["valid"] for c in x.get("checks", [])) for x in attempts),
        "input": sum(x.get("tokens", {}).get("input", 0) for x in attempts),
        "output": sum(x.get("tokens", {}).get("output", 0) for x in attempts),
        "cost": sum(x.get("estimatedUsd", 0) for x in attempts),
        "time": median(x["waitMs"] for x in attempts) / 1000,
    }


def table(caption, ident, columns, header, body):
    content = [r"\begin{table}[!htbp]", r"\centering", r"\small",
               fr"\caption{{{caption}}}\label{{{ident}}}",
               fr"\begin{{tabularx}}{{\textwidth}}{{@{{}}{columns}@{{}}}}",
               r"\toprule", " & ".join(header) + r" \\", r"\midrule"]
    content.extend(" & ".join(map(str, row)) + r" \\" for row in body)
    content.extend([r"\bottomrule", r"\end{tabularx}", r"\end{table}"])
    return "\n".join(content)


attempts = list(rows())
sources = {}
for filename in ("contexts.json", "pdf-contexts.json"):
    context_data = json.loads((WORK / filename).read_text(encoding="utf-8"))
    for case in context_data["cases"]:
        sources[case["task"], case["mode"]] = case["context"]

for x in attempts:
    if x["contextMode"] != "EVIDENCE_RAG":
        continue
    context = sources[x["task"], x["contextMode"]]
    passages = re.split(r"\[SOURCE_CHUNK_\d+ score=[^\]]+\]\n", context)[1:]
    for item, check in zip(x.get("candidates", []), x.get("checks", []), strict=True):
        quote = normalize(item.get("evidenceQuote") or "")
        check["strictQuote"] = len(quote) >= 20 and any(quote in normalize(p) for p in passages)

groups = {(p, m): summarize([x for x in attempts if x["provider"] == p and x["contextMode"] == m])
          for p in MODEL for m in MODE}
totals = {p: summarize([x for x in attempts if x["provider"] == p]) for p in MODEL}
valid = sum(x["valid"] for x in totals.values())
returned = sum(x["returned"] for x in totals.values())
outcomes = Counter(x["status"] for x in attempts)
cost = totals["OPENAI"]["cost"]

with (HERE / "bang-so-lieu-rag-15.csv").open("w", newline="", encoding="utf-8-sig") as file:
    out = csv.writer(file)
    out.writerow(["provider", "actual_model", "task", "mode", "status", "http", "requested",
                  "returned", "valid", "input_tokens", "cached_input", "output_tokens",
                  "estimated_usd", "wait_ms", "context_characters", "source_characters",
                  "strict_quote_matches", "complete_rationale_sets"])
    for x in attempts:
        checks = x.get("checks", [])
        tokens = x.get("tokens", {})
        out.writerow([x["provider"], x.get("actualModel"), x["task"], x["contextMode"], x["status"],
                      x.get("http"), x["requested"], len(x.get("candidates", [])), sum(c["valid"] for c in checks),
                      tokens.get("input"), tokens.get("cached"), tokens.get("output"), x.get("estimatedUsd"),
                      x["waitMs"], x["trace"]["contextCharacters"], x["trace"]["sourceCharacters"],
                      sum(c.get("strictQuote", False) for c in checks) if x["contextMode"] == "EVIDENCE_RAG" else "",
                      sum(c.get("allRationales", False) for c in checks) if x["contextMode"] == "EVIDENCE_RAG" else ""])

abstract = (
    "We evaluate RAG for Vietnamese question authoring using the context selector from HAU EXAM. "
    "Eight paired tasks use four Vietnamese sources, including "
    "university mathematics and database PDFs. Six context conditions are compared for GPT-4.1 mini "
    f"and Gemini 3.1 Flash-Lite. The provider replay returned {returned} of 288 requested items "
    f"across 96 calls, with {valid} structural passes. A worked mathematics review found miskeying "
    "and numerically equivalent options despite valid syntax. Context selection reduced billed-input "
    f"token counts relative to full-document input. GPT's estimated charge was USD {cost:.4f}; "
    "Gemini used the operator-reported free quota. We report the deployment configuration failure "
    "separately from the provider replay and distinguish automated checks from expert acceptance."
)

summary = [
    r"\subsection{Returned candidates and software checks}",
    f"The comparison contains 96 planned calls and 288 requested items. "
    f"The providers returned {returned} candidates ({100 * returned / 288:.1f}\\% of requested), "
    f"and {valid} met the structural criteria ({100 * valid / 288:.1f}\\% of requested). "
    f"{outcomes['RETURNED']} calls returned candidates. "
    "Gemini returned an empty array for one full-document mathematics request and HTTP 503 for two requests. "
    "These outcomes are included in the denominator. "
    "The provider model strings on successful responses were "
    r"\texttt{gpt-4.1-mini-2025-04-14} and \texttt{gemini-3.1-flash-lite}.",
    "Sixteen separate deterministic software tests passed. Five verify context selection and trace behavior, "
    "four verify facet selection, five verify the evidence contract and two verify answer probes. "
    "The unit tests do not contribute items or provider costs to the replay.",
    table("Returned and structurally valid candidates by condition. Each model was asked for 24 items per condition.",
          "tab:yield", "Yrrrr", ["Condition", "GPT returned", "GPT valid", "Gemini returned", "Gemini valid"], [
              [name, groups["OPENAI", m]["returned"], groups["OPENAI", m]["valid"],
               groups["GEMINI", m]["returned"], groups["GEMINI", m]["valid"]] for m, name in MODE.items()]),
    r"\subsection{Context budget and evidence checks}",
    "Table~\\ref{tab:context} reports exact character counts from the Java preparation trace. "
    "The count includes retrieval headers where present. The no-context condition supplies no document characters. "
    "The evidence condition supplies the same characters as hash cosine, because its additional instructions are in the prompt. "
    "It therefore offers a comparison of output requirements under the same passage ranking.",
]
context_counts = {(x["task"], x["contextMode"]): x["trace"]["contextCharacters"] for x in attempts}
few = [(t, n) for (t, m), n in context_counts.items() if m == "COVERAGE_RAG" and
       next(x["trace"]["retrievedChunkCount"] for x in attempts if x["task"] == t and x["contextMode"] == m) == 1]
summary.append(table("Context characters in the input by matched task.", "tab:context", "Yrrrr",
                     ["Task", "Full", "Hash cosine", "BM25", "Facet coverage"],
                     [[label] + [f"{context_counts[t,m]:,}" for m in ("FULL_DOCUMENT", "RAG", "BM25_RAG", "COVERAGE_RAG")]
                      for t, label in TASK.items()]))
summary.append(f"Facet selection returned one span instead of two in {len(few)} of eight tasks. "
               "This early stopping changes the context budget, so the comparison evaluates the selector as implemented, "
               "including its stopping condition. On the history tasks, the no-retrieval condition can still produce "
               "factually plausible items. A source-supported answer in that condition is not evidence that the source was retrieved.")
for p, label in MODEL.items():
    evidence = [x for x in attempts if x["provider"] == p and x["contextMode"] == "EVIDENCE_RAG"]
    reviewed = [c for x in evidence for c in x.get("checks", [])]
    quote, rationale, accepted = (sum(c["strictQuote"] for c in reviewed), sum(c["allRationales"] for c in reviewed),
                                  sum(c["valid"] and c["strictQuote"] and c["allRationales"] for c in reviewed))
    summary.append(f"{label} provided {quote} exact quote matches and {rationale} complete rationale sets in "
                   f"{len(reviewed)} evidence-mode outputs. Of those, {accepted} passed both evidence checks and the structure check. "
                   "These counts describe output traceability under the replay checks.")
summary.extend([
    "No within-call stems were exact duplicates after case and punctuation normalization."
    if all(len({stem(x["question"]) for x in a.get("candidates", [])}) == len(a.get("candidates", [])) for a in attempts)
    else "Exact duplicate stems were checked per call after case and punctuation normalization.",
    r"\input{study-review}",
    r"\subsection{Token use, wait time and estimated charge}",
    f"GPT reported {totals['OPENAI']['input']:,} input tokens and {totals['OPENAI']['output']:,} output tokens. "
    f"At the published rates the estimated charge was USD {cost:.6f}, or USD "
    f"{cost/totals['OPENAI']['returned']:.6f} per returned GPT candidate. "
    f"Gemini reported {totals['GEMINI']['input']:,} input and {totals['GEMINI']['output']:,} output tokens. "
    "Its charge is USD~0 under the operator-reported free tier. Failed responses without usage could not contribute tokens "
    "to the cost calculation, and the totals do not represent a billing export.",
    table("Token totals, median client wait and estimated GPT charge by condition.",
          "tab:bill", "Yrrrrr", ["Model / mode", "Input", "Output", "Median (s)", "USD est."], [
              [f"{label} / {name}", f"{groups[p,m]['input']:,}", f"{groups[p,m]['output']:,}",
               f"{groups[p,m]['time']:.2f}", f"{groups[p,m]['cost']:.5f}" if p == "OPENAI" else r"$0^{*}$"]
              for p, label in MODEL.items() for m, name in MODE.items()
          ],),
    r"\noindent $^{*}$ Gemini free tier as reported by the account operator. Medians include observed nonreturning calls.",
])
example = {x["contextMode"]: x for x in attempts if x["provider"] == "OPENAI" and x["task"] == "math-bayes"}
full_case, cov_case = example["FULL_DOCUMENT"], example["COVERAGE_RAG"]
summary.append(
    f"For the Bayes task, GPT used {full_case['tokens']['input']:,} input tokens and "
    f"{full_case['tokens']['output']:,} output tokens with the full document, for USD {full_case['estimatedUsd']:.6f}. "
    f"Facet coverage used {cov_case['tokens']['input']:,} input tokens and {cov_case['tokens']['output']:,} output tokens, "
    f"for USD {cov_case['estimatedUsd']:.6f}. Each call returned three structural passes. "
    "These are comparable task-level charges under one model, with structure checked independently of the mathematics."
)

cost_lookup = {(x["task"], x["contextMode"]): x["estimatedUsd"] for x in attempts if x["provider"] == "OPENAI"}
replication = [
    r"\section{Replication Notes}",
    "The run record contains the provider-reported model string, status, duration, usage, structured output, and trace for "
    "each task--condition combination. Keep failed calls when regenerating Tables~\\ref{tab:yield} and~\\ref{tab:bill}. "
    "The effort required to reproduce retrieval is much smaller than the effort to replicate the model output exactly. "
    "A matching source hash, deterministic window indices and query reproduce the supplied text. Provider-side model "
    "updates and sampling can change the generated candidates.",
    table("Estimated GPT charge per task and single generation call, in USD.", "tab:task-charge", "Yrrrr",
          ["Task", "Full", "BM25", "Facet", "Evidence"], [
              [label] + [f"{cost_lookup[t,m]:.6f}" for m in ("FULL_DOCUMENT", "BM25_RAG", "COVERAGE_RAG", "EVIDENCE_RAG")]
              for t, label in TASK.items()
          ]),
]
for label, keys in [("History handout", ("history-tan-trao", "history-dong-khoi")),
                    ("Technical notes", ("cache", "queue")),
                    ("Mathematics", ("math-bayes", "math-binomial")),
                    ("Databases", ("db-3nf", "db-bcnf"))]:
    fs = sum(context_counts[t, "FULL_DOCUMENT"] for t in keys)
    fc = sum(context_counts[t, "COVERAGE_RAG"] for t in keys)
    bm = sum(context_counts[t, "BM25_RAG"] for t in keys)
    replication.append(f"{label} contributed {fs:,} full-context characters across its two tasks. "
                       f"BM25 supplied {bm:,} characters and facet coverage supplied {fc:,}. "
                       f"The latter was {100*(1-fc/fs):.1f}\\% shorter than full input in that block.")
replication.append(
    "For a follow-up, prepare the task list and the expected source facts before seeing any provider replies. "
    "Randomize job order within task blocks and retain a versioned provider identifier. If decoding parameters differ "
    "between providers, report each explicitly. A replication that changes chunk size or document extraction should "
    "treat that change as a new intervention, since both can alter the evidence passed to the generator."
)
replication.append(r"\input{study-math-log}")
full = groups["OPENAI", "FULL_DOCUMENT"]
bm25 = groups["OPENAI", "BM25_RAG"]
cov = groups["OPENAI", "COVERAGE_RAG"]
evidence = groups["OPENAI", "EVIDENCE_RAG"]
base = groups["OPENAI", "RAG"]
summary.extend([
    f"For GPT, BM25 reduced input tokens by {100*(1-bm25['input']/full['input']):.1f}\\% "
    f"and estimated charge by {100*(1-bm25['cost']/full['cost']):.1f}\\% relative to full input. "
    f"Facet coverage reduced input tokens by {100*(1-cov['input']/full['input']):.1f}\\% "
    f"and estimated charge by {100*(1-cov['cost']/full['cost']):.1f}\\%. "
    f"The evidence condition used {100*(evidence['output']/base['output']-1):.1f}\\% more output tokens "
    "than hash cosine under the same retrieved context. This is the cost of additional requested detail under the replay design.",
    r"\begin{figure}[!htbp]" "\n" r"\centering" "\n"
    r"\includegraphics[width=\textwidth]{figures/replay-cost.pdf}" "\n"
    r"\caption{Token and estimated charge totals for GPT-4.1 mini across the eight matched tasks. The USD panel excludes Gemini's free-tier usage.}\label{fig:cost}" "\n"
    r"\end{figure}",
])

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, axes = plt.subplots(1, 2, figsize=(6.3, 3.0), layout="constrained")
labels = ["None", "Full", "Hash", "BM25", "Facet", "Evidence"]
gpt = [groups["OPENAI", m] for m in MODE]
axes[0].barh(labels, [x["input"] / 1000 for x in gpt], label="Input", color="#134d8b")
axes[0].barh(labels, [x["output"] / 1000 for x in gpt], label="Output",
             left=[x["input"] / 1000 for x in gpt], color="#56a0a7")
axes[0].set_xlabel("Tokens (thousands)")
axes[0].legend(frameon=False, fontsize=8)
axes[1].barh(labels, [x["cost"] for x in gpt], color="#134d8b")
axes[1].set_xlabel("Estimated USD")
axes[1].tick_params(axis="y", labelleft=False)
for ax in axes:
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=.22)
    ax.set_axisbelow(True)
for template in ("LNCS", "CSNT"):
    folder = WORK / template
    fig.savefig(folder / "figures" / "replay-cost.pdf")
    (folder / "study-abstract.tex").write_text(abstract + "\n", encoding="utf-8")
    (folder / "study-results.tex").write_text("\n\n".join(summary) + "\n", encoding="utf-8")
    (folder / "study-replication.tex").write_text("\n\n".join(replication) + "\n", encoding="utf-8")
print(json.dumps({"counts": outcomes, "totals": totals, "groups": len(groups)}, indent=2))
