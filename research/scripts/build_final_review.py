"""Verify operational counts and link archived retrieval and question reviews."""

from collections import Counter, defaultdict
import re
import unicodedata

from analyze_returned_review import data_rows, load_workbook, measured
from build_controlled_paper import BM25, FACET, assemble, read_csv, render
from build_revised_paper import ARCHIVE, PROVIDERS, RESEARCH, ROOT, read_json

STEM = "HAU_RAG_LNCS_VI_FINAL_REVIEW"
REFERENCES = {
    "tyndall": r"\bibitem{tyndall} Tyndall, E., Gayheart, C., Some, A., Genz, J., Wagner, T., Langhals, B.: Impact of retrieval augmented generation and large language model complexity on undergraduate exams created and taken by AI agents. Data \& Policy 7, e57 (2025). \url{https://doi.org/10.1017/dap.2025.10024}",
    "ngo": r"\bibitem{ngo} Ngọ Văn Sơn, Bùi Anh Tuấn, Nguyễn Quang Ánh: Tạo sinh câu hỏi trắc nghiệm theo chuẩn đầu ra học phần dựa trên mô hình ngôn ngữ lớn và thang nhận thức Bloom. Tạp chí Khoa học Trường Đại học Mở Hà Nội, số đặc biệt 16A (2026). \url{https://doi.org/10.59266/houjs.2026.1437}",
    "s2g": r"\bibitem{s2g} Li, M., Zou, J., Lv, X., Zhang, C., Zhou, G.: S2G-RAG: Structured Sufficiency and Gap Judging for Iterative Retrieval-Augmented QA. In: ACL, pp. 25846--25862 (2026). \url{https://doi.org/10.18653/v1/2026.acl-long.1185}",
    "feng": r"\bibitem{feng} Feng, W., et al.: Exploring Automated Distractor Generation for Math Multiple-choice Questions via Large Language Models. In: Findings of NAACL, pp. 3067--3082 (2024). \url{https://doi.org/10.18653/v1/2024.findings-naacl.193}",
}


def normalize(value):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", value or "")).strip().casefold()


def verify_experimental_structure():
    totals = Counter()
    for suffix in ("", "-pdf"):
        archive = read_json(ROOT / f"docx/Bao/ket-qua-doi-chung-rag{suffix}.json")["attempts"]
        for run in archive:
            for item, check in zip(run.get("candidates", []), run.get("checks", []), strict=True):
                options = item.get("options", [])
                unique_texts = {normalize(opt.get("content")) for opt in options}
                valid = (bool(normalize(item.get("question"))) and bool(normalize(item.get("explanation")))
                         and item.get("difficulty") == "MEDIUM" and len(options) == 4
                         and {opt.get("label") for opt in options} == set("ABCD")
                         and len(unique_texts) == 4 and "" not in unique_texts
                         and item.get("correctAnswer") in set("ABCD"))
                assert valid == check["valid"]
                totals[run["provider"]] += valid
    assert totals == {"OPENAI": 144, "GEMINI": 131}


def operational_structure():
    data = read_json(ARCHIVE / "HAU_RAG_Ket_qua_10_Hoc_Lieu.json")
    counts = defaultdict(Counter)
    assert len(data["jobs"]) == 83 and len(data["sources"]) == 10
    for row in data["questions"]:
        opts = row["options"]
        normalized = set(map(normalize, opts.values()))
        valid = (bool(row["stem"].strip()) and set(opts) == set("ABCD") and len(normalized) == 4
                 and "" not in normalized and row["key"] in opts)
        assert valid == row["structurePassed"], row["id"]
        counts[row["model"]].update(returned=1, valid=int(valid))
    for job in data["jobs"]:
        counts[job["model"]].update(requested=job["requested"], job_output=job["returned"])
    gpt, gemini = (counts[m] for m in ("gpt-4.1-mini", "gemini-3.1-flash-lite"))
    assert (gpt["returned"], gpt["requested"], gemini["returned"], gemini["requested"]) == (264, 280, 76, 88)
    assert all(r["job_output"] == r["returned"] for r in (gpt, gemini))
    invalid = [q for q in data["questions"] if not q["structurePassed"]]
    assert len(invalid) == 1 and invalid[0]["model"] == "gpt-4.1-mini"
    assert invalid[0]["structureIssues"] == ["Trùng phương án khi bỏ phân biệt hoa/thường"]
    return {"OPS_GPT_VALID": gpt["valid"], "OPS_GEMINI_VALID": gemini["valid"]}


def evidence_link():
    data = read_json(RESEARCH / "evaluation/faculty_review_crosswalk_private.json")
    book = load_workbook(
        RESEARCH / "outputs/kiem_chung_709/Toan_bo_709_cau_hoi_Da_cham.xlsx", data_only=True, read_only=True)
    sources = data_rows(book, "Câu thí nghiệm")
    grades = data_rows(book, "Chấm thí nghiệm")
    required = {data["reference_fact_ids"][code] for code, row in data_rows(book, "Dữ kiện truy hồi").items()
                if row[4] == "Có"}
    coverage = {(row["task"], row["mode"]): required.intersection(row["covered_ids"].split())
                for row in read_csv("tables/phase07_evidence_coverage.csv")}
    outcomes = defaultdict(Counter)
    for code, row in grades.items():
        meta = data["rows"][code]
        result = measured(row, meta, sources[code])
        outcomes[meta["task"], meta["provider"], meta["condition"]].update(
            {key: result[key] for key in ("ready_content", "right_unique", "returned")})

    tasks = sorted({t for t, _, _ in outcomes})
    assert len(tasks) == 8
    better = [t for t in tasks if len(coverage[t, BM25]) > len(coverage[t, FACET])]
    assert better == ["cache", "db-3nf", "queue"]
    assert coverage["queue", BM25] - coverage["queue", FACET] == {"T5", "T6"}
    assert coverage["db-3nf", BM25] - coverage["db-3nf", FACET] == {"D1"}
    assert coverage["history-dong-khoi", BM25] == coverage["history-dong-khoi", FACET] == {"H3", "H4"}

    def summed(task_subset, mode, field):
        return sum(outcomes[t, provider, mode][field] for t in task_subset for provider in PROVIDERS)

    def matched(baseline):
        pairs = [(t, provider) for t in tasks for provider in PROVIDERS
                 if all(outcomes[t, provider, m]["returned"] == 3 for m in (baseline, FACET))]
        values = {(m, field): sum(outcomes[t, provider, m][field] for t, provider in pairs)
                  for m in (baseline, FACET) for field in ("ready_content", "right_unique")}
        return len(pairs) * 3, values

    ready_diff = {t: summed([t], BM25, "ready_content") - summed([t], FACET, "ready_content") for t in tasks}
    ref_free = "NO_CONTEXT"
    bm25_n, bm25 = matched(BM25)
    no_n, no_context = matched(ref_free)
    assert bm25[BM25, "right_unique"] == bm25[FACET, "right_unique"]
    assert no_context[ref_free, "right_unique"] == no_context[FACET, "right_unique"]
    return {
        "BETTER_FACT_READY_DIFF": sum(ready_diff[t] for t in better),
        "TOTAL_READY_DIFF": sum(ready_diff.values()),
        "BM25_MATCH_N": bm25_n,
        "BM25_MATCH_READY": bm25[BM25, "ready_content"],
        "FACET_BM25_MATCH_READY": bm25[FACET, "ready_content"],
        "BM25_MATCH_UNIQUE": bm25[BM25, "right_unique"],
        "NO_MATCH_N": no_n,
        "NO_MATCH_UNIQUE": no_context[ref_free, "right_unique"],
        "NO_MATCH_READY": no_context[ref_free, "ready_content"],
        "FACET_NO_MATCH_READY": no_context[FACET, "ready_content"],
    }


def main():
    verify_experimental_structure()
    fields = {**assemble(), **operational_structure(), **evidence_link()}
    render("manuscript_final_review.tex", STEM, fields, REFERENCES)


if __name__ == "__main__":
    main()
