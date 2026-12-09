"""Typeset the approved English manuscript with the supplied LNCS template."""

import re
from pathlib import Path
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZipFile

RESEARCH = Path(__file__).resolve().parents[1]
PAPER = RESEARCH / "paper"
TEMPLATE = RESEARCH / "LaTeX2e+Proceedings+Template+ZIP (1)"
OUTPUT = PAPER / "springer_lncs_submission"
FIGURES = ("figures/en/answer_positions.pdf", "figures/en/token_usage_by_model.pdf")


def split_at(text, marker):
    before, found, after = text.partition(marker)
    if not found:
        raise ValueError(f"Missing section marker: {marker}")
    return before, after


def scaffold(sample, title):
    header = sample.split(r"\begin{document}", 1)[0]
    assert r"\documentclass[runningheads]{llncs}" in header
    assert r"\usepackage{newtxtext}" in header and r"\usepackage[varvw]{newtxmath}" in header
    header = header.replace(r"\usepackage[T1]{fontenc}", r"\usepackage[T5,T1]{fontenc}")
    return header + r"""
\usepackage{iftex,booktabs,tabularx,array,amsmath,xurl,xcolor,float}
\usepackage[hidelinks]{hyperref}
\renewcommand\UrlFont{\color{blue}\rmfamily}
\urlstyle{rm}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
% Set Vietnamese names in an encoding that preserves their diacritics.
\ifPDFTeX
  \newcommand{\viet}[1]{{\fontencoding{T5}\fontfamily{cmr}\selectfont#1}}
\else
  \newcommand{\viet}[1]{#1}
\fi
% Suppress automatically inserted hyphens without changing the text area.
\AtBeginDocument{\hyphenpenalty=10000\relax\setlength{\emergencystretch}{3em}}
\begin{document}
""" + rf"""\title{{{title}}}
\titlerunning{{RAG for Vietnamese Multiple-Choice Question Writing}}
\renewcommand{{\lastandname}}{{,}}
\author{{Bao Dinh Quoc\inst{{1}} \and Tuan Pham Trong\inst{{1}} \and Trung Tran\inst{{2*}}}}
\authorrunning{{B. Q. Dinh et al.}}
\institute{{Faculty of Information Technology, Hanoi Architectural University, Hanoi, Vietnam \and
Faculty of Computing and Digital Technologies for Energy, Electric Power University, Hanoi, Vietnam\\
\email{{dqbao.dev@gmail.com}}\\
\email{{tuanpt@hau.edu.vn}}\\
\email{{trungt@epu.edu.vn}}\\
\textsuperscript{{*}}Corresponding Author}}
\maketitle

"""


def add_descriptions(body):
    diagrams = {
        "design": "Flowchart from learning materials and eight tasks through six context conditions and API generation to evaluation.",
        "positions": "Horizontal bars show the distribution of marked answer positions. GPT most often marked A, while Gemini most often marked B.",
        "tokens": "Two grouped bar panels compare input and output token totals for GPT and Gemini across six context conditions. Full text has the largest input total for both models.",
    }
    for key, alt_text in diagrams.items():
        pattern = rf"(\\caption\{{[^\n]+\}}\n\\label\{{fig:{key}\}})"
        body, count = re.subn(pattern, lambda m: rf"\Description{{{alt_text}}}" + "\n" + m[1], body)
        assert count == 1
    return body


def manuscript(source, sample):
    title = re.search(r"^\\title\{(.+)\}$", source, re.M)[1]
    _, original = split_at(source, r"\begin{abstract}")
    original = r"\begin{abstract}" + original
    body, rest = split_at(original, r"\begin{thebibliography}{99}")
    references, appendix = split_at(rest, r"\end{thebibliography}")
    _, appendix = split_at(appendix, r"\section{HAU EXAM Operational Data}")
    operations, appendix = split_at(appendix, r"\section{Additional Configurations}")
    configurations, formulas = split_at(appendix, r"\section{Additional Diagnostic Analysis of Formulas}")
    formulas, _ = split_at(formulas, r"\end{document}")

    body = body.replace(r"Appendix~\ref{sec:deployment}", r"Sect.~\ref{sec:deployment}")
    # Allow the workflow diagram to move to the top of the following page.
    # Its tighter padding keeps the original text size and fits the proceedings limit.
    before, diagram = split_at(body, r"\begin{figure}[H]")
    diagram, after = split_at(diagram, r"\end{figure}")
    diagram = diagram.replace(r"\setlength{\fboxsep}{4pt}", r"\setlength{\fboxsep}{1.5pt}")
    diagram = diagram.replace(r".86\linewidth", r".95\linewidth")
    body = before + r"\begin{figure}[!htb]" + diagram + r"\end{figure}" + after
    _, keywords_and_body = split_at(body, r"\keywords{")
    abstract = (
        "We evaluate how retrieval affects the quality and cost of generating multiple-choice "
        "questions from Vietnamese learning materials. Using HAU EXAM, we compared six context "
        "conditions on eight tasks with GPT-4.1 mini and Gemini 3.1 Flash-Lite. We recorded token "
        "use and assessed structural validity, the correctness and uniqueness of answers, and "
        "whether quotations from the supplied passages supported the marked answer. Subject-matter "
        "instructors reviewed the assessment forms. Of the 288 requested questions, 164 met the "
        "criteria for use without revision. Compared with full-text prompting, aspect-aware "
        "retrieval reduced input tokens by nearly 90\\% on the matched tasks and lowered estimated "
        "GPT generation costs by 53.9\\%. BM25 yielded 31 of 48 ready-to-use questions, compared "
        "with 24 of 48 for aspect-aware retrieval. The error analysis identified questions that "
        "omitted necessary assumptions and questions that attributed evidence to the wrong event. "
        "These results show how retrieval can reduce generation costs and why readiness for an "
        "item bank requires separate checks of the question, its options, and the evidence "
        "supporting its answer. The findings are limited to eight tasks and one generation run "
        "per model, task, and condition."
    )
    assert 150 <= len(abstract.split()) <= 250
    body = r"\begin{abstract}" + "\n" + abstract + "\n\n" + r"\keywords{" + keywords_and_body
    body = body.replace(r"\section{Evaluation Design}",
                        r"\subsection{Additional Configurations}" + configurations + r"\section{Evaluation Design}", 1)
    body = body.replace(r"\section{Error Analysis}",
                        r"\subsection{HAU EXAM Operational Data}" + operations + r"\section{Error Analysis}", 1)
    body = body.replace(r"\section{Discussion and Limitations}",
                        r"\subsection{Diagnostic Analysis of Formula Extraction}" + formulas +
                        r"\section{Discussion and Limitations}", 1)
    body = add_descriptions(body)

    references = re.sub(r"\\url\{https://doi.org/([^}]+)\}", lambda m: rf"\doi{{{m[1]}}}", references)
    references = re.sub(r"^\\(?:raggedright|fontsize.*|setlength.*)\s*$", "", references, flags=re.M)
    credits = r"""% Complete this required declaration before submission with author-confirmed information.
% \begin{credits}
% \subsubsection{\ackname} Optional funding and acknowledgments.
% \subsubsection{\discintname} Author-confirmed disclosure of interests.
% \end{credits}

"""
    rendered = (scaffold(sample, title) + body + credits + r"\begin{thebibliography}{99}" + "\n"
                + references.strip() + "\n" + r"\end{thebibliography}" + "\n")
    for name in (
        "Tân Trào", "Đồng Khởi", "Lê Anh Vũ", "Ngọ Văn Sơn", "Bùi Anh Tuấn", "Nguyễn Quang Ánh",
        "Trịnh Trọng Tín", "Ngô Hoàng Lan Anh", "Nguyễn Hoàng Tú Trinh", "Lý Doãn Duy Khanh",
        "Lịch sử Đảng", "Bài giảng tóm lược ôn thi tuyển sinh sau đại học 2015",
        "Sở Bưu chính Viễn thông Thành phố Hà Nội", "Giáo trình Cơ sở dữ liệu",
        "Bùi Xuân Diệu", "Bài giảng Giải tích II",
    ):
        rendered = rendered.replace(name, rf"\viet{{{name}}}")
    assert not re.search(r"\\appendix|Appendix~", rendered)
    old_tables = re.findall(r"\\begin\{tabularx\}.*?\\end\{tabularx\}", source, re.S)
    new_tables = re.findall(r"\\begin\{tabularx\}.*?\\end\{tabularx\}", rendered, re.S)
    assert sorted(old_tables) == sorted(new_tables)
    return rendered + "\\end{document}\n"


def main():
    source = (PAPER / "HAU_RAG_LNCS_EN_FINAL_REVIEW.tex").read_text(encoding="utf-8")
    sample = (TEMPLATE / "samplepaper.tex").read_text(encoding="utf-8")
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / "main.tex").write_text(manuscript(source, sample), encoding="utf-8")
    files = ("main.tex", "llncs.cls", "splncs04.bst", *FIGURES)
    for name in files[1:]:
        path = OUTPUT / name
        path.parent.mkdir(exist_ok=True, parents=True)
        copyfile((TEMPLATE if name in ("llncs.cls", "splncs04.bst") else PAPER) / name, path)
    with ZipFile(PAPER / "HAU_EXAM_Springer_LNCS_225.zip", "w", compression=ZIP_DEFLATED) as bundle:
        for name in files:
            bundle.write(OUTPUT / name, name)


if __name__ == "__main__":
    main()
