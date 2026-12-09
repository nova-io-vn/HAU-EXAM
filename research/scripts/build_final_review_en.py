"""Build the English manuscript from the approved Vietnamese numerical tables."""

import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from plot_manuscript_figures import BLUE, TEAL, plt, read_table
import plot_manuscript_figures as plots
from build_revised_paper import MODES, PAPER, PROVIDERS

STEM = "HAU_RAG_LNCS_EN_FINAL_REVIEW"
CONDITIONS = ("No context", "Full text", "Hashed cosine", "BM25",
              "Aspect-aware retrieval", "Evidence prompting")
WORDS = {
    **dict(zip(MODES.values(), CONDITIONS, strict=True)),
    "Cosine trên véc-tơ băm": "Hashed cosine",
    "Kiểm tra cấu trúc": "Structural checks",
    "Đối chiếu trích dẫn": "Citation screening",
    "Giữ tất cả": "Keep all", "Tổng": "Total", "Gộp": "Combined",
    "Điều kiện đối chiếu": "Baseline", "Điều kiện": "Condition", "Kết quả": "Outcome",
    "Đúng, duy nhất": "Correct and unique", "Đúng": "Correct", "Dùng ngay": "Ready",
    "Cận dưới": "Lower", "Cận trên": "Upper", "Chênh lệch": "Difference",
    "Mô hình": "Model", "Trả về": "Returned", "Cấu trúc": "Valid",
    r"Không áp\\trần chung": r"No shared\\token cap",
    "Bộ chọn": "Selector", "Cấu hình": "Configuration", "Bao phủ từ vựng": "Lexical coverage",
    "Tương đồng giữa các đoạn": "Inter-passage similarity", "Vào": "Input", "Ra": "Output",
    "GPT, ước tính": "GPT, estimated", "Gemini, hạn mức miễn phí": "Gemini, free tier",
    "Tổng phí": "Total cost", r"Câu dùng\\ngay": r"Ready\\questions",
    r"Phí/câu\\dùng ngay": r"Cost per\\ready question",
    "Quy tắc": "Rule", "Giữ lại": "Retained", "Bắt lỗi": "Errors detected",
    "Loại câu đúng": "Correct rejected", "Ngẫu nhiên": "Random",
    "Mã": "ID", "Học liệu": "Learning material", "Yêu cầu": "Requested",
    "Giải tích II, bản 2017": "Calculus II, 2017 edition",
    "Giải tích II, bản 2009": "Calculus II, 2009 edition",
    "Hệ thống thông tin quản lý": "Management information systems",
    "CNTT và truyền thông cho phát triển": "Information and communication technology for development",
    "Toán cao cấp": "Advanced mathematics",
    "Giáo trình Lịch sử Đảng, bản 2019": "Party history textbook, 2019 edition",
    "Kinh tế chính trị Mác--Lênin": "Marxist--Leninist political economy",
    "Bài giảng Kinh tế vĩ mô": "Macroeconomics lecture notes",
    "Kỹ thuật thi công, bản scan": "Construction methods, scanned copy",
    "Lịch sử Đảng, chuyên đề DOCX": "Party history, thematic DOCX",
}
CAPTIONS = {
    "yield": "Returned and structurally valid questions as fractions of the number requested in each condition.",
    "quality": "Quality by condition. A correct key identifies the only correct answer. Task-cluster intervals are expressed as percentages.",
    "paired": r"Aspect-aware retrieval minus each baseline, in percentage points. The bounds are 95\% bootstrap intervals.",
    "keys": "Marked answer positions in the returned questions.",
    "retrieval": "Facts retained out of 18 supported reference facts. The condition without a shared cap still allows at most two passages.",
    "ablation": r"Ablation across the eight tasks. Both medians are on a \(0\)--\(1\) scale.",
    "tokens": "Token totals for runs with recorded API usage.",
    "cost": "Generation cost in USD. Per-question costs use the number of ready-to-use questions in the corresponding model--condition combination.",
    "filter": "Screening results. Retained counts are out of 48. Detection and false rejection are evaluated on the 43 questions with determinate assessments.",
    "materials": "The ten learning-material files and numbers of requested and returned questions in the operational log. The two Calculus II editions belong to the same source family.",
}


def translate_table(table, key):
    pattern = "|".join(re.escape(x) for x in sorted(WORDS, key=len, reverse=True))
    result = re.sub(r"\\caption\{.+\}", lambda _: rf"\caption{{{CAPTIONS[key]}}}", table)
    result = re.sub(pattern, lambda match: WORDS[match[0]], result)
    return re.sub(r"(?<=\d),(?=\d)", ".", result)


def translate_bibliography(source):
    source = source.replace("Bản ghi công bố của UIT", "UIT publication record")
    source = source.replace("Tạp chí Khoa học Trường Đại học Mở Hà Nội, số đặc biệt",
                            "Journal of Science Hanoi Open University, special issue")
    source = source.replace("Học liệu tiếng Việt dùng cho nhiệm vụ Tân Trào và Đồng Khởi.",
                            "Vietnamese-language source for the Tân Trào and Đồng Khởi tasks.")
    source = source.replace("Viện Toán ứng dụng và Tin học, Trường Đại học Bách khoa Hà Nội",
                            "School of Applied Mathematics and Informatics, Hanoi University of Science and Technology")
    return source.replace(r"Trang PDF\ ", "PDF pp. ")


def draw_figures():
    plots.OUT = PAPER / "figures/en"
    plots.OUT.mkdir(exist_ok=True, parents=True)
    plt.rcParams.update({"pdf.fonttype": 42, "font.family": "DejaVu Sans", "font.size": 9,
                        "axes.spines.top": False, "axes.spines.right": False,
                        "axes.axisbelow": True, "grid.color": "#dde2e8"})
    colors = ((BLUE, -.22), (TEAL, .22))
    positions = {row["model"]: row for row in read_table("manuscript_answer_positions.csv")
                 if row["population"] == plots.COMPARISON_SAMPLE and row["condition"] == "Tổng"}
    fig, ax = plt.subplots(figsize=(4.85, 2.38), layout="constrained")
    for name, (color, offset) in zip(PROVIDERS.values(), colors, strict=True):
        counts = positions[name]
        total = int(counts["returned"])
        rates = [100 * int(counts[a]) / total for a in "ABCD"]
        bars = ax.barh([i + offset for i in range(4)], rates, height=.29, color=color,
                       label=f"{name} ({total} questions)")
        ax.bar_label(bars, labels=[f"{x:.1f}%" for x in rates], padding=5, fontsize=8)
    ax.set(xlim=(0, 100), xticks=(0, 25, 50, 75, 100), yticks=range(4), yticklabels=list("ABCD"),
           xlabel="Share of returned questions (%)")
    ax.invert_yaxis()
    ax.grid(axis="x")
    fig.legend(loc="outside upper center", ncols=2, frameon=False, fontsize=8)
    plots.save(fig, "answer_positions.pdf")

    usage = {(row["provider"], row["condition"]): row for row in read_table("comparison_cost_and_latency.csv")}
    fig, axes = plt.subplots(ncols=2, sharey=True, figsize=(5.6, 3), layout="constrained")
    for ax, (field, title, limit, ticks) in zip(axes, (
        ("input_tokens", "Input", 47000, (0, 20000, 40000)),
        ("output_tokens", "Output", 17500, (0, 5000, 10000, 15000)),
    ), strict=True):
        for (provider, name), (color, offset) in zip(PROVIDERS.items(), colors, strict=True):
            totals = [int(usage[provider, m][field]) for m in MODES]
            bars = ax.barh([i + offset for i in range(len(MODES))], totals, height=.29,
                           label=name, color=color)
            ax.bar_label(bars, labels=[f"{n:,}" for n in totals], padding=5, fontsize=8)
        ax.set(title=title, xlim=(0, limit), xticks=ticks, yticks=range(len(MODES)), yticklabels=CONDITIONS)
        ax.xaxis.set_major_formatter(lambda n, _: f"{n:,.0f}")
        ax.grid(axis="x")
    axes[0].invert_yaxis()
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside upper center", ncols=2, frameon=False)
    fig.supxlabel("API-reported tokens", fontsize=9)
    plots.save(fig, "token_usage_by_model.pdf")


def main():
    source = (PAPER / "HAU_RAG_LNCS_VI_FINAL_REVIEW.tex").read_text(encoding="utf-8")
    template = (PAPER / "manuscript_final_review_en.tex").read_text(encoding="utf-8")
    tables = re.findall(r"\\begin\{table\}.*?\\end\{table\}", source, re.S)
    fragments = {}
    for table in tables:
        key = re.search(r"\\label\{tab:([^}]+)\}", table)[1]
        translated = translate_table(table, key)
        old_numbers = re.findall(r"\d+", table[table.index(r"\begin{tabularx}"):])
        new_numbers = re.findall(r"\d+", translated[translated.index(r"\begin{tabularx}"):])
        assert old_numbers == new_numbers, key
        fragments[key] = translated
    fragments["references"] = translate_bibliography(re.search(
        r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}", source, re.S)[0])
    assert set(fragments) == set(re.findall(r"@@([a-z]+)@@", template))
    rendered = re.sub(r"@@([a-z]+)@@", lambda match: fragments[match[1]], template)
    assert set(re.findall(r"\\cite\{([^}]+)\}", rendered)) == set(re.findall(r"\\cite\{([^}]+)\}", source))
    output = PAPER / f"{STEM}.tex"
    output.write_text(rendered, encoding="utf-8")
    draw_figures()
    with ZipFile(PAPER / "HAU_EXAM_LNCS_English.zip", "w", compression=ZIP_DEFLATED) as bundle:
        bundle.write(output, "main.tex")
        for path in (Path("llncs.cls"), Path("LLNCS-LICENSE-README.md"),
                     Path("figures/en/answer_positions.pdf"), Path("figures/en/token_usage_by_model.pdf")):
            bundle.write(PAPER / path, path.as_posix())


if __name__ == "__main__":
    main()
