"""Create the vector figures included in the Vietnamese LNCS manuscript."""

import csv
from itertools import combinations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.text import Annotation
from matplotlib.ticker import FuncFormatter
from build_revised_paper import (
    COMPARISON_SAMPLE, MODES, PAPER, PROVIDERS, RESEARCH, VERIFICATION_LABELS,
    statistics,
)


OUT = PAPER / "figures"
BLUE = "#285379"
TEAL = "#28796d"
ORANGE = "#b66133"
GREY = "#7c8490"
CONDITION_LABELS = ["Không ngữ cảnh", "Toàn văn", "Cosine véc-tơ băm",
                    "BM25", "Theo khía cạnh", "Yêu cầu căn cứ"]


def read_table(name):
    with (RESEARCH / "tables" / name).open(encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


def save(fig, filename):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax in fig.axes:
        labels = [label.get_window_extent(renderer) for label in ax.texts
                  if isinstance(label, Annotation)]
        ticks = [label.get_window_extent(renderer) for label in ax.get_xticklabels() if label.get_visible()]
        bars = [bar.get_window_extent(renderer) for bar in ax.patches]
        assert not any(label.overlaps(bar) for label in labels for bar in bars), filename
        assert not any(first.overlaps(second) for first, second in combinations(labels, 2)), filename
        assert not any(first.overlaps(second) for first, second in combinations(ticks, 2)), filename
        assert all(ax.bbox.contains(label.x1, label.y1) for label in labels), filename
    fig.savefig(OUT / filename, bbox_inches="tight", pad_inches=.06)
    plt.close(fig)


def question_quality():
    ratings = statistics("returned_review_709")["quality_by_condition"]
    y = list(range(len(MODES)))
    fig, axes = plt.subplots(ncols=2, sharey=True, sharex=True, figsize=(5.5, 3.0), layout="constrained")
    for ax, (provider, model) in zip(axes, PROVIDERS.items(), strict=True):
        for metric, name, color, offset in (
            ("right_unique", "Đáp án đúng, duy nhất", BLUE, -.22),
            ("ready_content", "Dùng ngay về nội dung", TEAL, .22),
        ):
            bars = ax.barh([i + offset for i in y], [ratings[mode][provider][metric] for mode in MODES],
                           height=.29, color=color, label=name)
            ax.bar_label(bars, padding=5, fontsize=8)
        ax.set(title=model, xlim=(0, 28), xticks=(0, 6, 12, 18, 24), yticks=y,
               yticklabels=CONDITION_LABELS)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x")
    axes[0].invert_yaxis()
    handles, names = axes[0].get_legend_handles_labels()
    fig.legend(handles, names, loc="outside upper center", ncols=2, frameon=False)
    fig.supxlabel("Số câu trên 24 câu yêu cầu mỗi mô hình và điều kiện", fontsize=9)
    save(fig, "quality_by_model.pdf")


def positions():
    series = {row["model"]: row for row in read_table("manuscript_answer_positions.csv")
              if row["population"] == COMPARISON_SAMPLE and row["condition"] == "Tổng"}
    fig, ax = plt.subplots(figsize=(4.85, 2.38), layout="constrained")
    for model, color, offset in (
        (PROVIDERS["OPENAI"], BLUE, -.22),
        (PROVIDERS["GEMINI"], TEAL, .22),
    ):
        row = series[model]
        n = int(row["returned"])
        shares = [100 * int(row[answer]) / n for answer in "ABCD"]
        bars = ax.barh([i + offset for i in range(4)], shares, height=.29, color=color,
                       label=f"{model} ({n} câu)")
        values = [f"{share:.1f}%".replace(".", ",") for share in shares]
        ax.bar_label(bars, labels=values, padding=5, fontsize=8)
    ax.set(xlim=(0, 100), xticks=(0, 25, 50, 75, 100), yticks=range(4), yticklabels=list("ABCD"),
           xlabel="Tỷ lệ câu được đánh dấu ở từng vị trí (%)")
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x")
    ax.invert_yaxis()
    handles, names = ax.get_legend_handles_labels()
    fig.legend(handles, names, loc="outside upper center", ncols=2, frameon=False)
    save(fig, "answer_positions.pdf")


def token_usage():
    usage = {(row["provider"], row["condition"]): row for row in read_table("comparison_cost_and_latency.csv")}
    y = list(range(len(MODES)))
    fig, axes = plt.subplots(ncols=2, sharey=True, figsize=(5.6, 3.0), layout="constrained")
    for ax, (field, title, limit, ticks) in zip(axes, (
        ("input_tokens", "Đầu vào", 47000, (0, 20000, 40000)),
        ("output_tokens", "Đầu ra", 17500, (0, 5000, 10000, 15000)),
    ), strict=True):
        for provider, label, color, offset in (
            ("OPENAI", "GPT-4.1 mini", BLUE, -.22),
            ("GEMINI", "Gemini 3.1 Flash-Lite", TEAL, .22),
        ):
            totals = [int(usage[provider, mode][field]) for mode in MODES]
            bars = ax.barh([i + offset for i in y], totals, height=.29, color=color, label=label)
            ax.bar_label(bars, labels=[f"{n:,}".replace(",", "\u202f") for n in totals],
                         padding=5, fontsize=8)
        ax.set(title=title, xlim=(0, limit), xticks=ticks, yticks=y, yticklabels=CONDITION_LABELS)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda n, _: f"{n:,.0f}".replace(",", "\u202f")))
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x")
    axes[0].invert_yaxis()
    handles, names = axes[0].get_legend_handles_labels()
    fig.legend(handles, names, loc="outside upper center", ncols=2, frameon=False)
    fig.supxlabel("Số token do API báo", fontsize=9)
    save(fig, "token_usage_by_model.pdf")


def evidence_budget():
    budgets = statistics("returned_review_709")["retrieval"]["fixed"]
    caps = [128, 192, 256]
    fig, ax = plt.subplots(figsize=(4.75, 2.05), layout="constrained")
    for method, label, color, marker, style in (
        ("BM25_RAG", "BM25", TEAL, "s", "--"),
        ("MMR", "MMR", GREY, "D", ":"),
        ("COVERAGE_RAG", "Theo khía cạnh", BLUE, "o", "-"),
    ):
        y = [budgets[str(cap)][method] for cap in caps]
        ax.plot(caps, y, marker=marker, color=color, label=label, linestyle=style,
                markerfacecolor="white", markeredgewidth=1.3, linewidth=1.4)
    ax.set(xlabel="Trần token ngữ cảnh", ylabel="Số dữ kiện (tối đa 18)", xticks=caps,
           ylim=(0, 18.5), yticks=(0, 4, 8, 12, 16, 18))
    ax.grid(axis="y")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=3, frameon=False)
    save(fig, "evidence_budget.pdf")


def verifier():
    data = statistics("returned_review_709")["verification"]
    row = data["metrics"]["V2"]
    fig, ax = plt.subplots(figsize=(4.7, 1.5), layout="constrained")
    caught, false = row["true_defect_detected"], row["good_rejected"]
    baseline = 100 * (caught + false) / data["decided"]
    bars = ax.barh([0, 1], [100 * caught / data["defects"], 100 * false / data["good"]],
                   height=.43, color=[TEAL, ORANGE])
    ax.axvline(baseline, color=GREY, linestyle="--", label="Lọc ngẫu nhiên (cùng số câu loại)")
    ax.bar_label(bars, labels=[f'{caught}/{data["defects"]}', f'{false}/{data["good"]}'],
                 padding=6, fontsize=8)
    ax.set(yticks=[0, 1], yticklabels=["Phát hiện lỗi", "Loại câu đúng"], xlim=(0, 60),
           xticks=(0, 10, 20, 30, 40, 50, 60), xlabel="Tỷ lệ (%)")
    ax.invert_yaxis()
    ax.grid(axis="x")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=8)
    save(fig, "verification_tradeoff.pdf")


def main():
    OUT.mkdir(exist_ok=True)
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42,
        "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
        "grid.color": "#dde2e8", "grid.linewidth": .55,
    })
    question_quality()
    positions()
    evidence_budget()
    token_usage()
    verifier()


if __name__ == "__main__":
    main()
