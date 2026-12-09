"""Rebuild the controlled-study edition without overwriting the earlier paper."""

import csv
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import factorial, prod
import re

from analyze_returned_review import data_rows, labels, load_workbook, measured, retrieval, verification
from build_revised_paper import (
    MODES, PAPER, PROVIDERS, RESEARCH, ROOT, number, paired_input_totals,
    percent, read_json, statistics, table,
)

STEM = "HAU_RAG_LNCS_VI_THUC_NGHIEM_288"
FACET = "COVERAGE_RAG"
FULL = "FULL_DOCUMENT"
BM25 = "BM25_RAG"
METRICS = ("right_unique", "ready_content")


def read_csv(path):
    with (RESEARCH / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def rounded_interval(weighted, lower=Fraction(1, 40), upper=Fraction(39, 40)):
    def quantile(target):
        running = 0
        total = sum(weighted.values())
        for value in sorted(weighted):
            running += weighted[value]
            if running >= target * total:
                return value
        raise ValueError("Invalid quantile")
    return tuple(quantile(q) for q in (lower, upper))


def exact_bootstrap(*vectors, effect):
    """Enumerate all multisets of task draws, weighting each by its multiplicity."""
    n = len(vectors[0])
    assert all(len(v) == n for v in vectors)
    weighted = Counter()
    for draw in combinations_with_replacement(range(n), n):
        multiplicity = factorial(n) // prod(factorial(k) for k in Counter(draw).values())
        weighted[effect(*(sum(vec[i] for i in draw) for vec in vectors))] += multiplicity
    assert sum(weighted.values()) == n**n
    return rounded_interval(weighted)


def signed_permutation(differences):
    score = abs(sum(differences))
    permutations = product((-1, 1), repeat=len(differences))
    stats = [abs(sum(x * s for x, s in zip(differences, signs, strict=True))) for signs in permutations]
    return Fraction(sum(x >= score for x in stats), len(stats))


def estimate_tenth_microdollars(tokens):
    return (4 * (tokens["input"] - tokens["cached"]) + tokens["cached"] + 16 * tokens["output"])


def quote_summary(notes, workbook):
    counts = Counter()
    rows = data_rows(workbook, "Phiếu căn cứ")
    assert len(rows) == 48
    for code, row in rows.items():
        assert row[3] in {"Khớp", "Không khớp"} and row[4] is not None and row[5] is not None
        if row[3] == "Không khớp":
            continue
        key = notes[code]["original_key"]
        pros, cons = labels(row[4]), labels(row[5])
        assert pros is not None and cons is not None and not (pros & cons)
        stance = "supports" if key in pros else "refutes" if key in cons else "insufficient"
        counts[stance] += 1
        counts["matched"] += 1
    return counts


def assemble():
    calls = [attempt for suffix in ("", "-pdf") for attempt in read_json(
        ROOT / f"docx/Bao/ket-qua-doi-chung-rag{suffix}.json")["attempts"]]
    for row in calls:
        row.setdefault("checks", [])
        row.setdefault("candidates", [])
        row.setdefault("tokens", None)
    tasks = sorted({row["task"] for row in calls})
    assert len(tasks) == 8 and len(calls) == 96
    grouped = {(r["task"], r["provider"], r["contextMode"]): r for r in calls}
    assert set(grouped) == set(product(tasks, PROVIDERS, MODES))
    assert all(r["requested"] == 3 and len(r["checks"]) == len(r["candidates"]) for r in calls)
    assert len({(r["provider"], r["model"]) for r in calls}) == 2
    for r in calls:
        if r["provider"] == "OPENAI":
            calculated = Decimal(estimate_tenth_microdollars(r["tokens"])) / 10_000_000
            assert abs(Decimal(str(r["estimatedUsd"])) - calculated) < Decimal("1e-12")

    workbook = load_workbook(
        RESEARCH / "outputs/kiem_chung_709/Toan_bo_709_cau_hoi_Da_cham.xlsx", data_only=True)
    crosswalk = read_json(RESEARCH / "evaluation/faculty_review_crosswalk_private.json")
    notes = crosswalk["rows"]
    sources = data_rows(workbook, "Câu thí nghiệm")
    grades = data_rows(workbook, "Chấm thí nghiệm")
    assert set(sources) == set(grades)
    reviewed = [dict(code=code, **notes[code], **measured(grade, notes[code], sources[code]))
                for code, grade in grades.items()]
    questions = {r["experiment_id"]: (notes[r["code"]], r) for r in reviewed}
    assert len(questions) == len(reviewed)
    checks = Counter()
    for key, outcome in questions.values():
        checks[key["task"], key["provider"], key["condition"]] += outcome["returned"]
    assert all(checks[k] == len(r["candidates"]) for k, r in grouped.items())

    faculty = statistics("returned_review_709")
    categories = ("returned", "resolved", "correct", "right_unique", "ready_content")
    totals = {m: sum(q[m] for _, q in questions.values()) for m in categories}
    assert totals == faculty["experiment"]
    assert totals["returned"] == 279
    jointly_resolved = ready_agreement = answers_agreement = 0
    early = [r for r in read_csv("evaluation/bank430/paired_quality_a_96.csv") if r["returned"] == "True"]
    for row in early:
        _, current = questions[row["experiment_id"]]
        ready_agreement += (row["ready_content"] == "True") == bool(current["ready_content"])
        if current["resolved"] and row["reference_indeterminate"] == "False":
            jointly_resolved += 1
            answers_agreement += set(i for i in row["reference_options"] if i in "ABCD") == current["choices"]
    unresolved = Counter(q["decision"] for _, q in questions.values() if not q["resolved"])
    decision_counts = Counter(q["decision"] for _, q in questions.values())

    outcomes = Counter()
    for key, row in questions.values():
        for metric in METRICS:
            outcomes[key["task"], key["provider"], key["condition"], metric] += row[metric]
    def aggregate(mode, metric, provider=None):
        providers = (provider,) if provider else PROVIDERS
        return tuple(sum(outcomes[t, p, mode, metric] for p in providers) for t in tasks)

    def point_and_interval(mode, metric):
        vector = aggregate(mode, metric)
        interval = exact_bootstrap(vector, effect=lambda count: count)
        return f"{sum(vector)}/48", "--".join(number(100 * i / 48) for i in interval)

    quality_rows = []
    for mode, label in MODES.items():
        unique, unique_interval = point_and_interval(mode, "right_unique")
        ready, ready_interval = point_and_interval(mode, "ready_content")
        per_model = [f"{sum(aggregate(mode, m, p))}/24" for p in PROVIDERS for m in METRICS]
        quality_rows.append((label, *per_model, unique, unique_interval, ready, ready_interval))
    model_total = {p: {m: sum(sum(aggregate(mode, m, p)) for mode in MODES) for m in METRICS}
                   for p in PROVIDERS}
    quality_rows.append(("Tổng", *(f"{model_total[p][m]}/144" for p in PROVIDERS for m in METRICS),
                         f'{totals["right_unique"]}/288', "--", f'{totals["ready_content"]}/288', "--"))

    paired_rows = []
    paired_p = {}
    for reference, comparison in ((FULL, FACET), ("NO_CONTEXT", FACET), (BM25, FACET)):
        for metric, label in (("right_unique", "Đúng, duy nhất"), ("ready_content", "Dùng ngay")):
            changes = [a - b for a, b in zip(aggregate(comparison, metric), aggregate(reference, metric), strict=True)]
            low, high = exact_bootstrap(changes, effect=lambda v: v)
            fmt = lambda n: number(n * 100 / 48, 1).replace("-", "$-$")
            p_value = number(float(signed_permutation(changes)), 3)
            paired_p[reference, metric] = p_value
            paired_rows.append((MODES[reference], label, fmt(sum(changes)), fmt(low), fmt(high), p_value))

    grouped_usage = {}
    yield_rows, token_rows, ready_cost_rows = [], [], []
    grand = Counter()
    for mode, label in MODES.items():
        usage = []
        for provider in PROVIDERS:
            logs = [grouped[task, provider, mode] for task in tasks]
            used = [r["tokens"] for r in logs if r["tokens"] is not None]
            profile = dict(
                returned=sum(len(r["candidates"]) for r in logs),
                structure=sum(c["valid"] for r in logs for c in r["checks"]),
                token_logs=len(used), input=sum(t["input"] for t in used),
                output=sum(t["output"] for t in used), ready=sum(aggregate(mode, "ready_content", provider)),
                cost=(Decimal(sum(map(estimate_tenth_microdollars, used))) / 10_000_000
                      if provider == "OPENAI" else Decimal(0)),
            )
            grand.update({(provider, k): v for k, v in profile.items()})
            grouped_usage[provider, mode] = profile
            usage.append(profile)
        gpt, gemini = usage
        yield_rows.append((label, *(f"{r[k]}/24" for r in usage for k in ("returned", "structure")),
                           *(f"{sum(r[k] for r in usage)}/48" for k in ("returned", "structure"))))
        token_rows.append((label, *(number(r[k]) for r in usage for k in ("input", "output"))))
        ready_cost_rows.append((label, number(gpt["cost"], 6), gpt["ready"],
                                number(gpt["cost"] / gpt["ready"], 7), gemini["ready"], "0"))
    yield_rows.append(("Tổng", *(f"{grand[p,k]}/144" for p in PROVIDERS for k in ("returned", "structure")),
                       *(f"{sum(grand[p,k] for p in PROVIDERS)}/288" for k in ("returned", "structure"))))
    token_rows.append(("Tổng", *(number(grand[p,k]) for p in PROVIDERS for k in ("input", "output"))))
    amount = grand["OPENAI", "cost"]
    ready_cost_rows.append(("Tổng", number(amount, 6), grand["OPENAI", "ready"],
                            number(amount / grand["OPENAI", "ready"], 7), grand["GEMINI", "ready"], "0"))

    full_micro, facet_micro = (
        [estimate_tenth_microdollars(grouped[t, "OPENAI", mode]["tokens"]) for t in tasks] for mode in (FULL, FACET)
    )
    gpt_savings = exact_bootstrap(full_micro, facet_micro, effect=lambda a, b: Fraction(a-b, a))
    common, shared = paired_input_totals(calls)
    joint_gpt, joint_gemini = (percent(a-b, a) for a,b in shared.values())
    bank = faculty["bank"]
    fact_sheet = data_rows(workbook, "Dữ kiện truy hồi")
    fact_ids = crosswalk["reference_fact_ids"]
    facts = retrieval(fact_sheet, fact_ids)
    assert facts == faculty["retrieval"]
    mmr = {r["task"]: set(map(int, r["indices"].split())) for r in read_csv("tables/offline_ablation.csv")
           if r["word_cap"] == "0" and r["method"] == "MMR"}
    assert set(mmr) == set(tasks) and all(len(v) <= 2 for v in mmr.values())
    verified_facts = {fact_ids[code] for code, row in fact_sheet.items() if row[4] == "Có"}
    facts["natural"]["MMR"] = sum(bool(mmr[r["task"]] & set(r["chunk_indices"]))
                                 for r in read_json(RESEARCH / "experiments/phase07/evidence_units.json")
                                 if r["id"] in verified_facts)
    citation = quote_summary(notes, workbook)
    assert citation["supports"] == 17 and citation["matched"] == 37
    assert sum(citation[k] for k in ("supports", "refutes", "insufficient")) == citation["matched"]

    idf_rows = [(label, facts["natural"][mode], *(facts["fixed"][str(cap)][mode] for cap in (128,192,256)))
                for mode,label in [(m, MODES[m]) for m in ("RAG", BM25, FACET)]
                + [("MMR","MMR"), ("BGE-M3","BGE-M3"), ("BM25+BGE-M3-RRF","BM25 + BGE-M3 (RRF)")]]
    verifier = verification(reviewed, data_rows(workbook, "Phiếu căn cứ"))
    assert verifier == faculty["verification"]
    found, false = [verifier["metrics"]["V2"][k] for k in ("true_defect_detected", "good_rejected")]
    rules = [(label, r["kept"], f'{r["true_defect_detected"]}/{verifier["defects"]}',
              f'{r["good_rejected"]}/{verifier["good"]}',
              percent(r["true_defect_detected"] + r["good_rejected"], verifier["decided"]))
             for label, r in ((label, verifier["metrics"][mode]) for mode, label in
                              (("V0", "Giữ tất cả"), ("V1", "Kiểm tra cấu trúc"), ("V2", "Đối chiếu trích dẫn")))]
    ablation = [(row["method"], number(float(row["median_proxy"]),3), number(float(row["median_redundancy"]),3))
                for row in read_csv("tables/offline_ablation_summary.csv")
                if row["word_cap"] == "0" and row["method"] in {"FULL", "G+R", "MMR"}]
    ablation = [(r"$G+R-D$" if m=="FULL" else r"$G+R$" if m=="G+R" else m, c,d) for m,c,d in ablation]
    materials = read_csv("data/document_inventory.csv")
    assert len(materials) == 10 and all(r["sharing_status"]=="UNVERIFIED" for r in materials)
    docs = [(r["document_id"], r["title"].replace("–","--"), r["requested"], r["returned"]) for r in materials]
    docs.append(("Tổng", "", sum(int(r["requested"]) for r in materials), sum(int(r["returned"]) for r in materials)))
    shift_minors = sum(q["right_unique"] and q["decision"] == "Sửa nhẹ"
                      for k,q in questions.values() if k["condition"] == FACET)
    all_keys = {p: Counter(q["correctAnswer"] for r in calls if r["provider"]==p for q in r["candidates"])
                for p in PROVIDERS}
    key_rows = [(PROVIDERS[p], *(all_keys[p][ch] for ch in "ABCD"), sum(all_keys[p].values())) for p in PROVIDERS]

    return {
        "YIELDS": table(yield_rows, True), "QUALITY": table(quality_rows, True), "TESTS": table(paired_rows),
        "KEYS": table(key_rows), "TOKENS": table(token_rows, True), "COSTS": table(ready_cost_rows, True),
        "RETRIEVAL": table(idf_rows), "ABLATION": table(ablation), "FILTER": table(rules), "DOCS": table(docs, True),
        "RECEIVED": totals["returned"], "STRUCTURE": sum(grand[p,"structure"] for p in PROVIDERS),
        "RESOLVED": totals["resolved"], "CORRECT": totals["correct"], "UNIQUE": totals["right_unique"],
        "READY": totals["ready_content"], "DECISION_READY": decision_counts["Dùng ngay"],
        "DECISION_MINOR": decision_counts["Sửa nhẹ"], "DECISION_MAJOR": decision_counts["Sửa nhiều"] + decision_counts["Loại"],
        "DECISION_UNCLEAR": decision_counts["Cần xác minh"], "UNRESOLVED_MAJOR": unresolved["Sửa nhiều"],
        "UNRESOLVED_UNCLEAR": unresolved["Cần xác minh"],
        "EARLY_RECEIVED": len(early), "JOINTLY_RESOLVED": jointly_resolved,
        "KEY_DIFFER": jointly_resolved - answers_agreement, "READY_AGREE": ready_agreement,
        "COMMON_TASKS": common,
        "GPT_INPUT_SAVING": joint_gpt, "GEMINI_INPUT_SAVING": joint_gemini,
        "GPT_INPUT_EN": joint_gpt.replace(",", "."), "GEMINI_INPUT_EN": joint_gemini.replace(",", "."),
        "SAVINGS": percent(sum(full_micro)-sum(facet_micro), sum(full_micro)),
        "SAVINGS_EN": percent(sum(full_micro)-sum(facet_micro), sum(full_micro)).replace(",", "."),
        "SAVINGS_LOW": number(float(gpt_savings[0] * 100),1), "SAVINGS_HIGH": number(float(gpt_savings[1] * 100),1),
        "FACET_READY": sum(aggregate(FACET, "ready_content")), "BM25_READY": sum(aggregate(BM25, "ready_content")),
        "BM25_READY_P": paired_p[BM25, "ready_content"].replace(",", "{,}"),
        "FACET_UNIQUE": sum(aggregate(FACET,"right_unique")),
        "NO_UNIQUE": sum(aggregate("NO_CONTEXT","right_unique")), "FULL_UNIQUE": sum(aggregate(FULL,"right_unique")),
        "FACET_MINOR": shift_minors, "BM25_COST": number(grouped_usage["OPENAI",BM25]["cost"],6),
        "FACET_COST": number(grouped_usage["OPENAI",FACET]["cost"],6),
        "BM25_PER_READY": number(grouped_usage["OPENAI",BM25]["cost"]/grouped_usage["OPENAI",BM25]["ready"],7),
        "FACET_PER_READY": number(grouped_usage["OPENAI",FACET]["cost"]/grouped_usage["OPENAI",FACET]["ready"],7),
        "MATCHED": citation["matched"], "SUPPORTS": citation["supports"], "REFUTES": citation["refutes"],
        "INSUFFICIENT": citation["insufficient"], "DETECTED": f'{found}/{verifier["defects"]}',
        "FALSE_POSITIVE": f'{false}/{verifier["good"]}',
        "RANDOM_RATE": percent(found + false, verifier["decided"]),
        "A_POSITION": percent(all_keys["OPENAI"]["A"], grand["OPENAI","returned"]),
        "A_COUNT": all_keys["OPENAI"]["A"], "GEMINI_TOKEN_LOGS": grand["GEMINI","token_logs"],
        "BANK_RESOLVED": bank["ALL"]["resolved"], "BANK_CORRECT": bank["ALL"]["correct"],
        "BANK_UNIQUE": bank["ALL"]["right_unique"],
        "BANK_DISTINCT": faculty["bank_unique_content"],
    }


def render(template_name, output_stem, fields, extra_references=None):
    template = (PAPER / template_name).read_text(encoding="utf-8")
    ref_lines = (PAPER / "bibliography_entries.tex").read_text(encoding="utf-8-sig").splitlines()
    references = {re.match(r"\\bibitem\{([^}]+)\}", line)[1]: line for line in ref_lines if line.startswith(r"\bibitem")}
    references["historydoc"] = references["historydoc"].split(r"\href")[0] + (
        r"\url{https://docs.google.com/document/d/1HCNvzdHVpwAbIV0CBTaBh2jXPLzxP97A/edit}."
    )
    references["uiteduq"] = references["uiteduq"].replace("https://khcn.uit.edu.vn/radman/publications",
                                                        "https://khcn.uit.edu.vn/cbkhcn/loaibai/baibao/3?page=4"
                                                        ).replace("Danh mục công bố UIT, mục 110",
                                                                  "Bản ghi công bố của UIT")
    if extra_references:
        references.update(extra_references)
    used = dict.fromkeys(key for match in re.finditer(r"\\cite\{([^}]+)\}", template) for key in match[1].split(","))
    fields["REFERENCES"] = "\n".join(references[key] for key in used)
    source = re.sub(r"@@([A-Z0-9_]+)@@", lambda match: str(fields[match[1]]), template)
    assert "@@" not in source
    (PAPER / f"{output_stem}.tex").write_text(source, encoding="utf-8")


def main():
    render("manuscript_controlled.tex", STEM, assemble())


if __name__ == "__main__":
    main()
