"""Prepare a private blind packet and a separately held answer mapping."""

import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from audit_production_bank import norm
from audit_retained_data import OUT, load


def read_index(path, key):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return {record[key]: record for record in csv.DictReader(stream)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("private_output", type=Path)
    args = parser.parse_args()

    ledger = read_index(OUT / "evaluation/bank430/question_reviews.csv", "bank_id")
    inventory = read_index(OUT / "data/production_bank_inventory_430.csv", "bank_id")
    snapshot = load(args.snapshot)["bank"]
    assert {row["id"] for row in snapshot} == ledger.keys() == inventory.keys()
    reference = {}
    for line in (OUT / "evaluation/blind_production_C.jsonl").read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        reference[item["blind_id"]] = item["source"]
    by_c_id = {}
    for line in (OUT / "evaluation/sealed_production_C_mapping.jsonl").read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        by_c_id[item["question_id"]] = reference[item["blind_id"]]

    rng = Random(202612024)
    pending = sorted((row for row in snapshot if not ledger[row["id"]]["answer_correct"]), key=lambda row: row["id"])
    rng.shuffle(pending)
    packet = []
    mapping = []
    for ordinal, row in enumerate(pending, 1):
        original = row["options"].copy()
        rng.shuffle(original)
        labels = "ABCD"[:len(original)]
        options = dict(zip(labels, original, strict=True))
        blind_id = f"P{ordinal:03d}"
        c_ids = inventory[row["id"]]["candidate_c_ids"].split("|")
        available = [by_c_id[c] for c in c_ids if c in by_c_id]
        source = available[0] if available and all(s == available[0] for s in available) else {}
        packet.append(dict(blind_id=blind_id, stem=norm(row["content"]),
                           options={label: norm(option["content"]) for label, option in options.items()}, source=source))
        mapping.append(dict(blind_id=blind_id, bank_id=row["id"],
                            option_map={label: option["label"] for label, option in options.items()},
                            original_key=[label for label, option in options.items() if option["correct"]]))

    args.private_output.mkdir(parents=True, exist_ok=True)
    for name, content in [("human_review_blind.json", packet), ("human_review_key_private.json", mapping)]:
        path = args.private_output / name
        path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{name}: {len(content)} rows, SHA-256 {sha256(path.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
