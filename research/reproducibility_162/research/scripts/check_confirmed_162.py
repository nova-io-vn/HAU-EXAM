"""Recompute the confirmed 162/288 edition from retained data without API calls."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path

from analyze_returned_review import data_rows, labels, load_workbook, measured, retrieval, verification
from check_final_scientific_audit import (
    FACET, FAMILIES, FULL, MODES, PROVIDERS, RESEARCH, collect_calls, context_check,
    exact_bootstrap, grade_workbook, pair_sensitivity, paired_agreement, paired_input_cost,
    read_csv, read_json, rubric_stats, token_summary,
)

WORKBOOK_SHA256 = "6e310f9ea03486d4ea1e11b6800a17c1eec6e0f552f2c26284e99eee338fa5af"


def worksheet_rows(book, name, key_index):
    rows = [r for r in list(book[name].values)[5:] if r[key_index] is not None]
    by_id = {r[key_index]: r for r in rows}
    assert len(by_id) == len(rows), name
    return by_id


def label(value):
    parsed = None if value in {"Chưa chốt", None} else labels(value)
    return None if parsed is None else frozenset(parsed)


def grade_summary(workbook, issued, mapping, forms):
    questions = worksheet_rows(workbook, "Chấm 709 câu", 2)
    sections = {}
    for group, sheet in (("experiment", "Câu thí nghiệm"), ("bank", "Câu ngân hàng")):
        source_rows = data_rows(issued, sheet)
        summary = {}
        for code, source in source_rows.items():
            row = questions[code]
            assert row[3] == source[1]
            originals = [form[1][group][code] for form in forms]
            assert [label(x) for x in row[12:15]] == [r["choices"] for r in originals]
            assert list(row[15:18]) == [r["decision"] for r in originals]
            answer = "NA" if row[4] == "Chưa chốt" else row[4]
            shaped = (code, row[3], answer, row[6], *row[7:11], row[11])
            summary[code] = dict(code=code, **mapping["rows"][code],
                                 **measured(shaped, mapping["rows"][code], source))
        sections[group] = summary
    assert set(questions) == sections["experiment"].keys() | sections["bank"].keys()
    return sections


def read_evidence(workbook, forms, mapping):
    quotes = {}
    for code, row in worksheet_rows(workbook, "Căn cứ", 1).items():
        source = [form[2][code] for form in forms]
        assert row[2] == source[0][1]
        for offset, field in ((6, 3), (9, 4), (12, 5)):
            assert tuple(row[offset:offset+3]) == tuple(form[field] for form in source)
        support, refute = ("NA" if value == "Chưa chốt" else value for value in (row[4], row[5]))
        quotes[code] = (code, row[2], source[0][2], row[3], support, refute)
    facts = {}
    for code, row in worksheet_rows(workbook, "Dữ kiện", 1).items():
        source = [form[3][code] for form in forms]
        assert tuple(row[4:7]) == tuple(form[4] for form in source)
        facts[code] = (*source[0][:4], row[3], *source[0][5:])
    assert len(quotes) == 48 and len(facts) == 23
    evidence = Counter()
    pending = []
    for code, r in quotes.items():
        if "NA" in (r[4], r[5]):
            pending.append(code)
        if r[3] != "Khớp":
            continue
        key = mapping["rows"][code]["original_key"]
        supports, refutes = label(r[4]), label(r[5])
        assert supports is None or refutes is None or not (supports & refutes)
        if supports and key in supports:
            evidence["supports_key"] += 1
        elif refutes and key in refutes:
            evidence["refutes_key"] += 1
        elif supports is None or refutes is None:
            evidence["unresolved"] += 1
        else:
            evidence["insufficient"] += 1
    evidence["matched"] = sum(r[3] == "Khớp" for r in quotes.values())
    return quotes, facts, dict(evidence), pending


def source_retrieval(facts, mapping, units):
    fact_ids = mapping["reference_fact_ids"]
    totals = retrieval(facts, fact_ids)
    mmr = {r["task"]: set(map(int, r["indices"].split()))
           for r in read_csv("tables/offline_ablation.csv")
           if r["word_cap"] == "0" and r["method"] == "MMR"}
    supported = {fact_ids[c] for c, r in facts.items() if r[4] == "Có"}
    totals["natural"]["MMR"] = sum(
        bool(mmr[r["task"]] & set(r["chunk_indices"])) for r in units if r["id"] in supported
    )
    return totals


def agreement(forms):
    result = {}
    for group, ids in forms[0][1].items():
        samples = [form[1][group] for form in forms]
        answers = [[label_set(s[i]) for i in ids] for s in samples]
        decisions = [[s[i]["ready_content"] for i in ids] for s in samples]
        result[group] = {
            "answer_unanimous_with_determination": sum(
                len(set(t)) == 1 and t[0] is not None for t in zip(*answers)
            ),
            "final_readiness_unanimous": sum(len(set(t)) == 1 for t in zip(*decisions)),
            "pairwise": {f"{i+1}-{j+1}": {
                "answer": paired_agreement(answers[i], answers[j]),
                "ready": paired_agreement(decisions[i], decisions[j]),
            } for i, j in combinations(range(3), 2)},
        }
    return result


def label_set(row):
    return None if row["choices"] is None else frozenset(row["choices"])


def table_by_condition(experiment, calls):
    groups = {}
    for mode in MODES:
        counts = {}
        for provider in PROVIDERS:
            rows = {code: r for code, r in experiment.items()
                    if r["condition"] == mode and r["provider"] == provider}
            totals = rubric_stats(rows)
            totals["requested"] = 24
            totals["valid"] = sum(run["valid"] for (_, p, m), record in calls.items()
                                  if (p, m) == (provider, mode) for run in record.get("checks", []))
            counts[provider] = totals
        combined = {}
        for metric in ("right_unique", "ready_content"):
            counts_by_source = [
                sum(r[metric] for r in experiment.values()
                    if r["condition"] == mode and r["task"] in tasks)
                for tasks in FAMILIES.values()
            ]
            low, high = exact_bootstrap(counts_by_source, effect=lambda n: n)
            combined[metric] = {
                "value": sum(counts_by_source),
                "source_family_ci_pct": [100 * v / 48 for v in (low, high)],
            }
        groups[mode] = {"by_provider": counts, "combined": combined}
    return groups


def main():
    workdir = RESEARCH / "Kết quả"
    path = workdir / "Giang_vien_4_Cham_tong_hop.xlsx"
    data_hash = sha256(path.read_bytes()).hexdigest()
    if data_hash != WORKBOOK_SHA256:
        raise ValueError("Workbook hash differs from the confirmed 162/288 version.")
    workbook = load_workbook(path, data_only=True)
    issued = load_workbook(RESEARCH / "Phiếu/Toan_bo_709_cau_hoi.xlsx", data_only=True)
    mapping = read_json(RESEARCH / "evaluation/faculty_review_crosswalk_private.json")
    forms = [grade_workbook(workdir / f"Phieu_Giang_vien_{i}.xlsx", issued, mapping) for i in (1, 2, 3)]
    assert all(not any(any(v.values()) for v in form[4].values()) for form in forms)
    sections = grade_summary(workbook, issued, mapping, forms)
    totals = {name: rubric_stats(rows) for name, rows in sections.items()}
    exp = sections["experiment"]
    assert (len(exp), len(sections["bank"]), totals["experiment"]["ready_content"]) == (279, 430, 162)
    calls, items = collect_calls()
    assert {r["experiment_id"] for r in exp.values()} == set(items)
    for row in exp.values():
        cell, _, check = items[row["experiment_id"]]
        assert cell == (row["task"], row["provider"], row["condition"])
        assert row["structure_valid"] == check["valid"]
    quotes, facts, evidence, pending_quotes = read_evidence(workbook, forms, mapping)
    units = read_json(RESEARCH / "experiments/phase07/evidence_units.json")
    retrieval_totals = source_retrieval(facts, mapping, units)
    fact_sensitivity = dict(facts)
    d22 = list(fact_sensitivity["D22"])
    d22[4] = "Một phần"
    fact_sensitivity["D22"] = tuple(d22)
    token_costs, missing_usage = token_summary(calls)
    counts = table_by_condition(exp, calls)
    for (name, c) in counts.items():
        for p, row in c["by_provider"].items():
            row_cost = token_costs[f"{p}/{name}"]
            row_cost["ready"] = row["ready_content"]
            row_cost["estimated_usd_per_ready"] = float(row_cost["estimated_usd"]) / row["ready_content"]
    preproc = {
        "family_sizes": {name: len(tasks) for name, tasks in FAMILIES.items()},
        "source_family_tasks": FAMILIES,
        "requested": 288, "logged_attempts": len(calls),
        "valid": sum(check["valid"] for _, _, check in items.values()),
        "summary_workbook_sha256": data_hash,
        "pending_decisions": {name: sorted(k for k, r in rows.items() if r["decision"]=="Cần xác minh")
                              for name, rows in sections.items()},
        "pending_answer": {name: sorted(k for k, r in rows.items() if not r["resolved"])
                           for name, rows in sections.items()},
        "ready_label_blocked_by_final_rule": {
            name: sorted(k for k,r in rows.items() if r["decision"]=="Dùng ngay" and not r["ready_content"])
            for name, rows in sections.items()
        },
    }
    # Validate the archived mechanical quote flags separately from the adjudicated semantics.
    context_dir = RESEARCH.parent / "archived_contexts"
    if context_dir.is_dir():
        os.environ.setdefault("HAU_AUDIT_CONTEXT_DIR", str(context_dir))
    archived_context_check = context_check(calls, items, mapping, exp, forms)
    assert archived_context_check["status"] == "verified", "Supply the archived context files."
    screen = verification(list(exp.values()), quotes)
    random_rejection_n = sum(screen["metrics"]["V2"][k] for k in ("true_defect_detected","good_rejected"))
    screen["random_same_n_reject_rate"] = random_rejection_n / screen["decided"]
    print(json.dumps(dict(
        snapshot=preproc, totals=totals, by_condition=counts, agreement=agreement(forms),
        paired=pair_sensitivity(exp, calls),
        evidence=evidence, unresolved_evidence_codes=pending_quotes,
        screening=screen, retrieval=retrieval_totals,
        retrieval_if_D22_partial=source_retrieval(fact_sensitivity, mapping, units),
        tokens_and_cost=token_costs, missing_usage=missing_usage,
        matched_token_and_cost=paired_input_cost(calls),
        archived_contexts=archived_context_check,
    ),ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
