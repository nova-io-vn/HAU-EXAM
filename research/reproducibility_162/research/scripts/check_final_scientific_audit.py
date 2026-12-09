"""Read-only checks for the 709-item scientific audit. Run from any directory."""

from collections import Counter
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import re
import unicodedata

from build_controlled_paper import (
    BM25, FACET, FULL, exact_bootstrap, quote_summary, read_csv,
    signed_permutation,
)
from analyze_returned_review import data_rows, labels, load_workbook, measured, retrieval, verification

RESEARCH = Path(__file__).resolve().parents[1]
ROOT = RESEARCH.parent
FAMILIES = {
    "history": ("history-tan-trao", "history-dong-khoi"),
    "technical": ("cache", "queue"),
    "probability": ("math-bayes", "math-binomial"),
    "database": ("db-3nf", "db-bcnf"),
}
METRICS = ("returned", "resolved", "correct", "right_unique", "ready_content")
MODES = ("NO_CONTEXT", FULL, "RAG", BM25, FACET, "EVIDENCE_RAG")
PROVIDERS = ("OPENAI", "GEMINI")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def norm(text):
    return " ".join(unicodedata.normalize("NFC", text or "").casefold().split())


def is_valid(item):
    options = item.get("options", [])
    values = {norm(opt.get("content")) for opt in options}
    return (bool(norm(item.get("question"))) and bool(norm(item.get("explanation")))
            and item.get("difficulty") == "MEDIUM" and len(options) == 4
            and {opt.get("label") for opt in options} == set("ABCD")
            and len(values) == 4 and "" not in values and item.get("correctAnswer") in set("ABCD"))


def collect_calls():
    calls = {}
    by_item = {}
    for stem in ("ket-qua-doi-chung-rag", "ket-qua-doi-chung-rag-pdf"):
        archive = read_json(ROOT / f"docx/Bao/{stem}.json")
        for index, run in enumerate(archive["attempts"], 1):
            key = (run["task"], run["provider"], run["contextMode"])
            assert key not in calls and run["requested"] == 3
            calls[key] = run
            for position, (item, check) in enumerate(
                zip(run.get("candidates", []), run.get("checks", []), strict=True), 1
            ):
                assert is_valid(item) == check["valid"], (key, position)
                by_item[f"A:{stem}:{index}:{position}"] = (key, item, check)
    assert len(calls) == 96 and len(by_item) == 279
    return calls, by_item


def paired_agreement(left, right):
    pairs = [(a, b) for a, b in zip(left, right, strict=True) if a is not None and b is not None]
    n = len(pairs)
    if n == 0:
        return dict(n=0, matches=0, kappa=None)
    matches = sum(a == b for a, b in pairs)
    freq_left, freq_right = (Counter(pair[i] for pair in pairs) for i in (0, 1))
    chance = sum(count * freq_right[k] for k, count in freq_left.items())
    kappa = None if n*n == chance else (n*matches - chance) / (n*n - chance)
    return dict(n=n, matches=matches, kappa=kappa)


def answer_label(value):
    return None if value is None else labels(value)


def grade_workbook(path, issued, mapping):
    with path.open("rb") as stream:
        book = load_workbook(stream, data_only=True)
    assert book.sheetnames == issued.sheetnames
    discrepancies = {}
    for sheet in ("Câu thí nghiệm", "Câu ngân hàng", "Đoạn học liệu", "Ghi chú kỹ thuật"):
        original = data_rows(issued, sheet)
        current = data_rows(book, sheet)
        discrepancies[sheet] = dict(missing=sorted(original.keys() - current.keys()),
                                    extra=sorted(current.keys() - original.keys()),
                                    changed=[k for k in original.keys() & current.keys()
                                             if original[k] != current[k]])
    grades = {}
    for tier, suffix in (("experiment", "thí nghiệm"), ("bank", "ngân hàng")):
        src = data_rows(issued, "Câu " + suffix)
        rows = data_rows(book, "Chấm " + suffix)
        assert src.keys() == rows.keys() and all(rows[k][:2] == src[k][:2] for k in rows)
        grades[tier] = {k: dict(code=k, **mapping["rows"][k], **measured(row, mapping["rows"][k], src[k]))
                        for k, row in rows.items()}
    quotes = data_rows(book, "Phiếu căn cứ")
    facts = data_rows(book, "Dữ kiện truy hồi")
    assert quotes.keys() == data_rows(issued, "Phiếu căn cứ").keys()
    assert facts.keys() == data_rows(issued, "Dữ kiện truy hồi").keys()
    for sheet, rows, prefix in (("Phiếu căn cứ", quotes, 3), ("Dữ kiện truy hồi", facts, 4)):
        original = data_rows(issued, sheet)
        discrepancies[sheet] = dict(changed=[k for k, row in rows.items() if row[:prefix] != original[k][:prefix]])
    return book, grades, quotes, facts, discrepancies


def rubric_stats(grade):
    return {**{name: sum(row[name] for row in grade.values()) for name in METRICS},
            "decisions": dict(Counter(row["decision"] for row in grade.values()))}


def pair_sensitivity(grades, calls):
    tasks = sorted({key[0] for key in calls})
    assert set(tasks) == {task for family in FAMILIES.values() for task in family}
    per_task = Counter()
    for row in grades.values():
        for field in ("ready_content", "right_unique"):
            per_task[row["task"], row["provider"], row["condition"], field] += row[field]
    contrasts = {}
    for field in ("right_unique", "ready_content"):
        vectors = {m: [sum(per_task[t, p, m, field] for p in PROVIDERS) for t in tasks] for m in MODES}
        if field == "right_unique":
            contrasts["quality_unique"] = {m: (sum(v), exact_bootstrap(v, effect=lambda n: n)) for m, v in vectors.items()}
        else:
            contrasts["quality_ready"] = {m: (sum(v), exact_bootstrap(v, effect=lambda n: n)) for m, v in vectors.items()}
        for base in (FULL, "NO_CONTEXT", BM25):
            d = dict(zip(tasks, (a-b for a, b in zip(vectors[FACET], vectors[base], strict=True))))
            family = {name: sum(d[t] for t in subset) for name, subset in FAMILIES.items()}
            pairs = [(t, p) for t in tasks for p in PROVIDERS
                     if all(len(calls[t, p, m].get("candidates", [])) == 3 for m in (base, FACET))]
            pp = lambda counts: [round(x * 100 / 48, 4) for x in counts]
            contrasts[f"{base}/{field}"] = {
                "task_delta": d, "family_delta": family, "point_pp": sum(d.values()) * 100 / 48,
                "task_ci_pp": pp(exact_bootstrap(list(d.values()), effect=lambda n: n)),
                "task_p": float(signed_permutation(list(d.values()))),
                "family_ci_pp": pp(exact_bootstrap(list(family.values()), effect=lambda n: n)),
                "family_p": float(signed_permutation(list(family.values()))),
                "complete_n": len(pairs) * 3,
                "complete_excluded": [(t, p) for t in tasks for p in PROVIDERS if (t, p) not in pairs],
                "complete_baseline_and_facet": [
                    sum(per_task[t, p, m, field] for t, p in pairs) for m in (base, FACET)],
            }
    return contrasts


def token_summary(calls):
    distributions = {}
    missing = []
    for provider in PROVIDERS:
        for mode in MODES:
            group = [(key, v) for key, v in calls.items() if key[1:] == (provider, mode)]
            kept = [v["tokens"] for _, v in group if v.get("tokens") is not None]
            assert all(0 <= t["cached"] <= t["input"] for t in kept)
            missing.extend((key, v.get("http"), v.get("status")) for key, v in group if v.get("tokens") is None)
            inp, cache, out = (sum(t[f] for t in kept) for f in ("input", "cached", "output"))
            rate = (4, 1, 16) if provider == "OPENAI" else (Decimal("2.5"), Decimal("0.25"), 15)
            cost = sum(x*y for x, y in zip((inp-cache, cache, out), rate, strict=True)) / Decimal(10**7)
            distributions[f"{provider}/{mode}"] = dict(
                logged=len(kept), input=inp, cached=cache, output=out, estimated_usd=str(cost),
                key_positions=dict(Counter(q["correctAnswer"] for _, r in group for q in r.get("candidates", []))),
                structure=sum(v["valid"] for _, r in group for v in r.get("checks", [])),
            )
    return distributions, missing


def paired_input_cost(calls):
    tasks = sorted({key[0] for key in calls})
    common = [task for task in tasks if all(calls[task, p, m].get("candidates")
              and calls[task, p, m].get("tokens") is not None
              for p in PROVIDERS for m in (FULL, FACET))]
    tokens = {p: [sum(calls[t, p, m]["tokens"]["input"] for t in common)
                  for m in (FULL, FACET)] for p in PROVIDERS}
    def cost(task, mode):
        n = calls[task, "OPENAI", mode]["tokens"]
        return 4*n["input"] - 3*n["cached"] + 16*n["output"]
    vectors = [[cost(t, m) for t in tasks] for m in (FULL, FACET)]
    percent = lambda a, b: (a-b)*100/a
    return dict(common_tasks=common, matched_tokens=tokens,
                matched_reduction={p: percent(*v) for p,v in tokens.items()},
                cost_reduction=percent(*(sum(v) for v in vectors)),
                cost_reduction_task_ci=exact_bootstrap(*vectors, effect=percent))


def context_check(calls, items, mapping, exp, books):
    default_contexts = Path(os.environ.get("TEMP", ".")) / "hau-rag-15"
    context_dir = Path(os.environ.get("HAU_AUDIT_CONTEXT_DIR", default_contexts))
    paths = [context_dir / name for name in ("contexts.json", "pdf-contexts.json")]
    if not all(p.is_file() for p in paths):
        return {"status": "not_available", "names": [p.name for p in paths]}
    info = read_json(RESEARCH / "statistics/phase07_dense_hybrid.json")["metadata"]
    assert all(digest(p) == info["source_file_sha256"][p.name] for p in paths)
    cases = {(r["task"], r["mode"]): r for p in paths for r in read_json(p)["cases"]}
    assert len(cases) == 48
    assert all(cases[t, m]["trace"] == run["trace"] for (t, _, m), run in calls.items())
    assert all(cases[t, "RAG"]["context"] == cases[t, "EVIDENCE_RAG"]["context"]
               for t in {key[0] for key in calls})
    counts = Counter()
    discrepancies = []
    filter_delta = []
    old_filters = {r["uid"]: r for r in read_csv("tables/local_verifier_v0_v5.csv")}
    for code in books[0][2]:
        record = exp[code]
        uid = mapping["rows"][code]["experiment_id"]
        (task, _, mode), item, check = items[uid]
        context = cases[task, mode]["context"]
        passages = re.split(r"\[SOURCE_CHUNK_\d+ score=[^\]]+\]\n", context)[1:]
        quote = norm(item.get("evidenceQuote"))
        match = len(quote) >= 20 and any(quote in norm(p) for p in passages)
        reasons = item.get("optionRationales") or []
        all_reasons = (sorted(r["label"] for r in reasons) == list("ABCD")
                       and all(norm(r.get("reason")) for r in reasons))
        assert match == check["exactQuote"] and all_reasons == check["allRationales"]
        counts.update(exact_quote=int(match), all_rationales=int(all_reasons),
                      screened_in=int(check["valid"] and match and all_reasons))
        if (books[0][2][code][3] == "Khớp") != match:
            discrepancies.append(code)
        if (old_filters[uid]["V2"] == "True") != bool(check["valid"] and match and all_reasons):
            filter_delta.append(code)
    return dict(status="verified", hashes={p.name:digest(p) for p in paths},
                counts=dict(counts), archival_vs_form_1_disagreements=discrepancies,
                table9_vs_original_check_disagreements=filter_delta)


def main():
    calls, items = collect_calls()
    mapping = read_json(RESEARCH / "evaluation/faculty_review_crosswalk_private.json")
    issued_path = RESEARCH / "Phiếu/Toan_bo_709_cau_hoi.xlsx"
    issued = load_workbook(issued_path, read_only=True, data_only=True)
    books = sorted((RESEARCH / "Kết quả").glob("*/*.xlsx"), key=lambda p: p.parent.name[-1])
    assert len(books) == 3
    results = [grade_workbook(p, issued, mapping) for p in books]
    original, grades, quotes, facts, _ = results[0]
    exp = grades["experiment"]
    assert {r["experiment_id"] for r in exp.values()} == items.keys()
    for r in exp.values():
        group, _, check = items[r["experiment_id"]]
        assert group == (r["task"], r["provider"], r["condition"])
        assert r["structure_valid"] == check["valid"]
    initial = read_csv("evaluation/bank430/paired_quality_a_96.csv")
    exp_by_id = {r["experiment_id"]:r for r in exp.values()}
    joins = [(r, exp_by_id[r["experiment_id"]]) for r in initial if r["returned"] == "True"]
    determined = [(r, c) for r, c in joins if r["reference_indeterminate"] == "False" and c["resolved"]]
    grades_source = data_rows(original, "Chấm thí nghiệm")
    print(json.dumps(dict(
        sha256={str(p.relative_to(ROOT)):digest(p) for p in [issued_path, *books]},
        grade=[{tier:rubric_stats(grade) for tier, grade in result[1].items()} for result in results],
        raw_input_discrepancies=[r[4] for r in results],
        rubric_ready_excluded=[(k, r["condition"], r["provider"], r["original_key"],
                                r["choices"], r["structure_valid"], grades_source[k][3])
                               for k, r in exp.items() if r["decision"] == "Dùng ngay" and not r["ready_content"]],
        initial=dict(missing=[(r["id"],r["experiment_id"],r["task"],r["provider"],r["mode"],r["slot"])
                              for r in initial if r["returned"] == "False"],
                     returned=len(joins), jointly_resolved=len(determined),
                     answer_disagree=[(r["id"],c["code"]) for r,c in determined
                                      if set(i for i in r["reference_options"] if i in "ABCD") != c["choices"]],
                     ready_disagree=[(r["id"],c["code"]) for r,c in joins
                                     if (r["ready_content"] == "True") != bool(c["ready_content"])]),
        pair_agreement={tier:{f"{i+1}-{j+1}":{metric:paired_agreement(
            [func(results[i][1][tier][k]) for k in grades[tier]],
            [func(results[j][1][tier][k]) for k in grades[tier]])
            for metric, func in (
                ("answer", lambda r: None if r["choices"] is None else frozenset(r["choices"])),
                ("decision", lambda r: r["decision"]),
                ("rubric_ready", lambda r: None if r["decision"] is None else r["decision"]=="Dùng ngay"),
                ("final_ready", lambda r: r["ready_content"]),
            )} for i,j in combinations(range(len(results)),2)} for tier in grades},
        unresolved=[(k,r["condition"],r["decision"]) for k,r in exp.items() if not r["resolved"]],
        contrasts=pair_sensitivity(exp,calls),
        by_condition_ready=[{m: sum(r["ready_content"] for r in result[1]["experiment"].values()
                                    if r["condition"] == m) for m in MODES} for result in results],
        citations=quote_summary(mapping["rows"],original),
        citation_counts_per_form=[dict(Counter(row[3] for row in result[2].values())) for result in results],
        facts_per_form=[dict(Counter(row[4] for row in result[3].values())) for result in results],
        retrieval=retrieval(facts,mapping["reference_fact_ids"]),
        screening=verification(list(exp.values()),quotes),
        cost_and_token=token_summary(calls),
        paired_input_and_cost=paired_input_cost(calls),
        context_check=context_check(calls, items, mapping, exp, results),
        missing_outputs=[(key, {k: r.get(k) for k in ("http", "status", "retries", "actualModel", "tokens")})
                         for key,r in calls.items() if not r.get("candidates")],
    ), ensure_ascii=False, default=list, indent=2))


if __name__ == "__main__":
    main()
