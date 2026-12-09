"""Freeze a 48-item blind reference review separate from archived keys."""

from argparse import ArgumentParser
import json
from pathlib import Path
from random import Random
from string import ascii_uppercase
from run_local_rag_followup import archived_evidence


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    items = list(archived_evidence())
    assert len(items) == 48
    rand = Random(202612025)
    rand.shuffle(items)
    prompt = []
    key = []
    for n, (uid, task, provider, item, checks) in enumerate(items, 1):
        review_id = f"V{n:02d}"
        options = item["options"].copy()
        rand.shuffle(options)
        shown = dict(zip(ascii_uppercase[:len(options)], options, strict=True))
        prompt.append(dict(review_id=review_id, task=task, stem=item["question"],
                           options={k: v["content"] for k, v in shown.items()}))
        key.append(dict(review_id=review_id, experiment_id=uid, provider=provider, checks=checks,
                        answer_map={k:v["label"] for k,v in shown.items()}, key=item["correctAnswer"]))
    for name, rows in [("evidence_48_blind.json", prompt), ("evidence_48_key_private.json", key)]:
        with (args.directory / name).open("w", encoding="utf-8") as stream:
            json.dump(rows, stream, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
