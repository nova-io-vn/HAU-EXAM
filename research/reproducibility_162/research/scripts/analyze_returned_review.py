"""Recompute the paper's measured outcomes from the returned review workbook."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import product
from random import Random
import csv
import json
from pathlib import Path
import re

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2] / "research"
MODES = ("NO_CONTEXT", "FULL_DOCUMENT", "RAG", "BM25_RAG", "COVERAGE_RAG", "EVIDENCE_RAG")
PROVIDERS = ("OPENAI", "GEMINI")
FIELDS = ("returned", "resolved", "correct", "right_unique", "ready_content")


def csv_rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def data_rows(book, name):
    rows = [tuple(row[1:]) for row in book[name].iter_rows(min_row=8, values_only=True) if row[1]]
    result = {row[0]: row for row in rows}
    assert len(result) == len(rows)
    return result


def labels(value):
    if value in {"NA", "?"}:
        return None
    if value in {"KHÔNG", "-", ""}:
        return set()
    assert isinstance(value, str) and re.fullmatch(r"(?:[A-D]|X\d+)(?:,\s*(?:[A-D]|X\d+))*", value), value
    return set(re.split(r",\s*", value))


def measured(review, key, source):
    choices = labels(review[2])
    stored = key["original_key"]
    original = {stored} if isinstance(stored, str) else set(stored)
    multiple = key.get("question_type") == "MULTIPLE_CHOICE"
    resolved = choices is not None
    correct = bool(resolved and original and (choices == original if multiple else original <= choices))
    unique = correct and not multiple and len(choices) == 1 and len(original) == 1
    structure = key.get("structure_valid", bool(all(source[4:8])))
    ready = bool((correct if multiple else unique) and structure and review[3] == "Đủ" and review[8] == "Dùng ngay")
    return dict(returned=1, resolved=int(resolved), correct=int(correct), right_unique=int(unique),
                ready_content=int(ready), choices=choices, decision=review[8])


def total(rows):
    return {field: sum(row[field] for row in rows) for field in FIELDS}


def task_interval(clusters):
    assert len(clusters) == 8
    rng = Random(202612027)
    per_cent = 100 / 48
    draws = sorted(sum(rng.choices(clusters, k=8)) * per_cent for _ in range(10000))
    return {"points": sum(clusters) * per_cent, "low": draws[249], "high": draws[9749]}


def task_effect(graded, reference, field):
    counts = Counter()
    for row in graded:
        condition = row["condition"]
        if condition == "COVERAGE_RAG":
            counts[row["task"]] += row[field]
        elif condition == reference:
            counts[row["task"]] -= row[field]
    clusters = [counts[task] for task in sorted(counts)]
    observed = abs(sum(clusters))
    trials = [abs(sum(sign * delta for sign, delta in zip(signs, clusters)))
              for signs in product((-1, 1), repeat=len(clusters))]
    return {**task_interval(clusters),
            "exact_p": sum(trial >= observed for trial in trials) / len(trials)}


def earlier_label_agreement(experiment):
    by_id = {row["experiment_id"]: row for row in experiment}
    pairs = []
    shared = 0
    for earlier in csv_rows("evaluation/bank430/paired_quality_a_96.csv"):
        if earlier["returned"] != "True":
            continue
        current = by_id[earlier["experiment_id"]]
        shared += 1
        if current["resolved"] and earlier["reference_indeterminate"] == "False":
            earlier_set = frozenset(i for i in earlier["reference_options"] if i in "ABCD")
            pairs.append((earlier_set, frozenset(current["choices"])))
    count = len(pairs)
    agreement = sum(left == right for left, right in pairs)
    left_counts = Counter(left for left, _ in pairs)
    right_counts = Counter(right for _, right in pairs)
    chance = sum(value * right_counts[key] for key, value in left_counts.items()) / count**2
    return {"shared": shared, "comparable": count, "matches": agreement,
            "mismatches": count - agreement, "kappa": (agreement / count - chance) / (1 - chance)}


def retrieval(review, fact_ids):
    facts = load("experiments/phase07/evidence_units.json")
    assert set(review) == set(fact_ids)
    decisions = {fact_ids[code]: row[4] for code, row in review.items()}
    statuses = Counter(decisions.values())
    assert set(statuses) == {"Có", "Một phần", "Không tìm thấy"}
    confirmed = {item["id"] for item in facts if decisions[item["id"]] == "Có"}
    by_task = defaultdict(list)
    for fact in facts:
        if fact["id"] in confirmed:
            assert fact["status"] == "CONFIRMED" and fact["chunk_indices"]
            by_task[fact["task"]].append(set(fact["chunk_indices"]))
    natural = Counter()
    for row in csv_rows("tables/phase07_evidence_coverage.csv"):
        natural[row["mode"]] += len(confirmed.intersection(row["covered_ids"].split()))
    for row in csv_rows("tables/phase07_dense_hybrid.csv"):
        natural[row["method"]] += len(confirmed.intersection(row["matched_unit_ids"].split()))
    caps = defaultdict(Counter)
    for row in csv_rows("tables/phase07_fixed_budget_replay.csv"):
        indices = set(map(int, row["selected"].split()))
        caps[row["token_cap"]][row["method"]] += sum(bool(indices & anchor) for anchor in by_task[row["task"]])
    return dict(statuses=dict(statuses), natural=dict(natural), fixed={k: dict(v) for k, v in caps.items()})


def verification(experiment, quotes):
    analysis = csv_rows("tables/local_verifier_v0_v5.csv")
    by_uid = {entry["experiment_id"]: entry for entry in experiment}
    records = []
    for result in analysis:
        item = by_uid[result["uid"]]
        assert item["verifier_review_id"] == result["review_id"]
        records.append((item, result))
    assert {x["code"] for x, _ in records} == set(quotes)
    evidence_counts = {}
    for provider in PROVIDERS:
        items = [entry for entry, _ in records if entry["provider"] == provider]
        assert len(items) == 24
        matched = [x for x in items if quotes[x["code"]][3] == "Khớp"]
        evidence_counts[provider] = {
            "matched": len(matched),
            "matched_and_supports_key": sum(x["original_key"] in (labels(quotes[x["code"]][4]) or set())
                                            for x in matched),
        }
    decidable = [(item, result) for item, result in records if item["resolved"]]
    metrics = {}
    for index in range(3):
        mode = f"V{index}"
        kept = [item for item, result in records if result[mode] == "True"]
        rejected = [item for item, result in decidable if result[mode] == "False"]
        metrics[mode] = {
            "kept": len(kept), "good_kept": sum(x["right_unique"] for x in kept),
            "true_defect_detected": sum(not x["right_unique"] for x in rejected),
            "good_rejected": sum(x["right_unique"] for x in rejected),
        }
    gpt_correct = sum(item["right_unique"] for item, _ in records if item["provider"] == "OPENAI")
    usage = next(row for row in csv_rows("tables/comparison_cost_and_latency.csv")
                 if row["provider"] == "OPENAI" and row["condition"] == "EVIDENCE_RAG")
    cost = Decimal(usage["estimated_usd"])
    total_good = sum(x["right_unique"] for x, _ in decidable)
    return {
        "total": len(records), "decided": len(decidable), "good": total_good, "defects": len(decidable) - total_good,
        "metrics": metrics, "evidence_by_provider": evidence_counts,
        "gpt_cost": {
            "correct_unique": gpt_correct,
            "usd_per_correct_unique": str(cost / gpt_correct),
        },
    }


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("workbook", type=Path)
    p.add_argument("issued_workbook", type=Path, nargs="?")
    args = p.parse_args()
    booked = load_workbook(args.workbook, data_only=True)
    if args.issued_workbook:
        issued = load_workbook(args.issued_workbook, data_only=True)
        issued_sha = sha256(args.issued_workbook.read_bytes()).hexdigest()
    else:
        previous = load("statistics/returned_review_709.json")
        assert sha256(args.workbook.read_bytes()).hexdigest() == previous["workbook_sha256"], (
            "Supply the issued workbook to validate a new returned workbook."
        )
        issued = None
        issued_sha = previous["issued_workbook_sha256"]
    map_data = load("evaluation/faculty_review_crosswalk_private.json")
    mapping = map_data["rows"]
    experiment, bank = [], []
    for suffix, seen in (("thí nghiệm", experiment), ("ngân hàng", bank)):
        question_name, review_name = f"Câu {suffix}", f"Chấm {suffix}"
        source = data_rows(booked, question_name)
        if issued:
            assert source == data_rows(issued, question_name)
        grade = data_rows(booked, review_name)
        assert set(source) == set(grade)
        for code, row in grade.items():
            assert all(value is not None for value in row[2:10])
            seen.append(dict(code=code, **mapping[code], **measured(row, mapping[code], source[code])))
    assert len(experiment) == 279 and len(bank) == 430 and len(mapping) == 709
    field_teaching = {}
    for mode in MODES:
        field_teaching[mode] = {
            provider: total([row for row in experiment if row["condition"] == mode and row["provider"] == provider])
            for provider in PROVIDERS
        }
    condition_intervals = {}
    for mode in MODES:
        rows = [row for row in experiment if row["condition"] == mode]
        tasks = sorted({row["task"] for row in rows})
        condition_intervals[mode] = {field: task_interval([
            sum(row[field] for row in rows if row["task"] == task) for task in tasks
        ]) for field in ("right_unique", "ready_content")}
    if issued:
        for sheet, source_count in (("Phiếu căn cứ", 3), ("Dữ kiện truy hồi", 4)):
            given, returned = data_rows(issued, sheet), data_rows(booked, sheet)
            assert {k: v[:source_count] for k, v in given.items()} == {
                k: v[:source_count] for k, v in returned.items()
            }
        assert data_rows(issued, "Đoạn học liệu") == data_rows(booked, "Đoạn học liệu")

    research_data = {
        "source_workbook": args.workbook.name,
        "workbook_sha256": sha256(args.workbook.read_bytes()).hexdigest(),
        "issued_workbook_sha256": issued_sha,
        "experiment": total(experiment), "quality_by_condition": field_teaching,
        "condition_intervals": condition_intervals,
        "decision_counts": {mode: dict(Counter(row["decision"] for row in experiment if row["condition"] == mode))
                            for mode in MODES},
        "unique_minor_facet": sum(row["condition"] == "COVERAGE_RAG" and row["right_unique"]
                                  and row["decision"] == "Sửa nhẹ" for row in experiment),
        "agreement_earlier_labels": earlier_label_agreement(experiment),
        "quality_by_model": {p: total([q for q in experiment if q["provider"] == p]) for p in PROVIDERS},
        "quality_effects": {m: task_effect(experiment, m, "right_unique")
                            for m in ("FULL_DOCUMENT", "BM25_RAG")},
        "bank": {"ALL": total(bank), **{s: total([q for q in bank if q["source"] == s]) for s in ("AI", "MANUAL")}},
        "bank_unresolved_multiple": sum(x["question_type"] == "MULTIPLE_CHOICE" and not x["resolved"] for x in bank),
        "bank_unique_content": load("statistics/production_bank_review_430.json")["distinct_assessed_contents"],
        "retrieval": retrieval(data_rows(booked, "Dữ kiện truy hồi"), map_data["reference_fact_ids"]),
        "verification": verification(experiment, data_rows(booked, "Phiếu căn cứ")),
    }
    out = ROOT / "statistics/returned_review_709.json"
    out.write_text(json.dumps(research_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Validated 709 questions, 48 evidence entries and 23 retrieval facts: {out}")


if __name__ == "__main__":
    main()
