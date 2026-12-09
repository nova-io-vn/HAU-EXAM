"""Prepare all 709 archived questions for one independent review handoff."""

from argparse import ArgumentParser
import csv
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
TOPICS = {
    "history-tan-trao": ("Tân Trào", "Lịch sử Đảng (DOCX), mục Hội nghị toàn quốc ở Tân Trào"),
    "history-dong-khoi": ("Đồng Khởi", "Lịch sử Đảng (DOCX), mục Hội nghị Trung ương 15 và Đồng Khởi"),
    "cache": ("Cache-aside", "Ghi chú kỹ thuật, mục cache-aside (tab Ghi chú kỹ thuật)"),
    "queue": ("RabbitMQ", "Ghi chú kỹ thuật, mục truyền thông điệp (tab Ghi chú kỹ thuật)"),
    "math-bayes": ("Bayes", "Lê Anh Vũ, Tài liệu ôn thi sau đại học môn Toán, trang PDF 8–11"),
    "math-binomial": ("Bernoulli", "Lê Anh Vũ, Tài liệu ôn thi sau đại học môn Toán, trang PDF 8–11"),
    "db-3nf": ("3NF", "Giáo trình Cơ sở dữ liệu (2CD3), trang PDF 103–111"),
    "db-bcnf": ("BCNF", "Giáo trình Cơ sở dữ liệu (2CD3), trang PDF 103–111"),
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def answer_options(item):
    options, extras = {}, []
    for answer in item["options"]:
        label = answer["label"]
        if label in {"A", "B", "C", "D"} and label not in options:
            options[label] = answer["content"]
        else:
            extras.append(f"X{len(extras) + 1}, nhãn gốc {label}: {answer['content']}")
    return options, "\n".join(extras)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("sealed", type=Path, help="Directory containing the archived 430-question bank")
    parser.add_argument("contexts", type=Path, help="Archived contexts.json and pdf-contexts.json")
    parser.add_argument("staging", type=Path, help="Private staging directory")
    args = parser.parse_args()
    args.staging.mkdir(parents=True, exist_ok=True)
    paired = read_csv(ROOT / "research/evaluation/bank430/paired_quality_a_96.csv")
    paired_by_id = {row["experiment_id"]: row["id"] for row in paired if row["returned"] == "True"}
    verifier = read_csv(ROOT / "research/tables/local_verifier_v0_v5.csv")
    verifier_by_id = {row["uid"]: row["review_id"] for row in verifier}
    assert len(paired_by_id) == 93 and len(verifier_by_id) == 48

    recorded_contexts = {}
    technical_reference = ""
    for filename in ("contexts.json", "pdf-contexts.json"):
        snapshot = load(args.contexts / filename)
        technical_reference = snapshot.get("sourceByDomain", {}).get("technical") or technical_reference
        recorded_contexts.update({
            item["task"]: item for item in snapshot["cases"] if item["mode"] == "EVIDENCE_RAG"
        })
    assert technical_reference and set(recorded_contexts) == set(TOPICS)
    source_codes = {task: f"N{i:02d}" for i, task in enumerate(TOPICS, 1)}

    experiment, evidence, crosswalk = [], [], {}
    for filename in ("ket-qua-doi-chung-rag.json", "ket-qua-doi-chung-rag-pdf.json"):
        attempts = load(ROOT / "docx/Bao" / filename)["attempts"]
        for attempt, run in enumerate(attempts, 1):
            topic, reference = TOPICS[run["task"]]
            for index, (item, check) in enumerate(zip(run.get("candidates", []), run.get("checks", []), strict=True), 1):
                uid = f"A:{Path(filename).stem}:{attempt}:{index}"
                code = f"T{len(experiment) + 1:03d}"
                options, extras = answer_options(item)
                experiment.append({
                    "code": code, "topic": topic, "kind": "Chọn một",
                    "stem": item["question"], "options": options, "extra_options": extras, "reference": reference,
                })
                crosswalk[code] = {
                    "experiment_id": uid, "paired_review_id": paired_by_id.get(uid),
                    "verifier_review_id": verifier_by_id.get(uid), "provider": run["provider"],
                    "condition": run["contextMode"], "task": run["task"],
                    "original_key": item["correctAnswer"], "structure_valid": check["valid"],
                }
                if run["contextMode"] == "EVIDENCE_RAG":
                    context = recorded_contexts[run["task"]]
                    assert context["trace"]["contextCharacters"] == run["trace"]["contextCharacters"]
                    assert context["trace"]["retrievedChunks"] == run["trace"]["retrievedChunks"]
                    evidence.append({
                        "code": code, "context_code": source_codes[run["task"]],
                        "quote": item.get("evidenceQuote"), "topic": topic,
                    })
    assert len(experiment) == 279 and len(evidence) == 48
    assert sum(bool(row["paired_review_id"]) for row in crosswalk.values()) == 93
    assert sum(bool(row["verifier_review_id"]) for row in crosswalk.values()) == 48

    ledger = {row["bank_id"]: row for row in read_csv(ROOT / "research/evaluation/bank430/question_reviews.csv")}
    snapshot = load(args.sealed / "bank-audit-430-private.json")["bank"]
    assert {str(row["id"]) for row in snapshot} == set(ledger)
    bank = []
    for index, item in enumerate(snapshot, 1):
        prior = ledger[str(item["id"])]
        location = json.loads(prior["source_window"] or "{}")
        document = location.get("document")
        reference = document or "Chưa xác định được tài liệu nguồn"
        if location.get("task_page_window"):
            reference += f", trang PDF {location['task_page_window']}"
        code = f"B{index:03d}"
        assert not item["hasImage"] and not any(answer["hasImage"] for answer in item["options"])
        options, extras = answer_options(item)
        bank.append({
            "code": code, "topic": "", "kind": "Chọn nhiều" if item["type"] == "MULTIPLE_CHOICE" else "Chọn một",
            "stem": item["content"], "options": options, "extra_options": extras, "reference": reference,
        })
        crosswalk[code] = {
            "bank_id": item["id"], "bank_review_id": prior["blind_id"] or None,
            "question_type": item["type"], "source": item["source"],
            "original_key": [answer["label"] for answer in item["options"] if answer["correct"]],
            "prior_indeterminate": not prior["answer_correct"],
        }
    assert len(bank) == 430 and len(crosswalk) == 709
    assert sum(row.get("prior_indeterminate", False) for row in crosswalk.values()) == 7

    contexts = []
    for task, (topic, reference) in TOPICS.items():
        chunks = re.split(r"\[SOURCE_CHUNK_\d+ score=[^\]]+\]\s*", recorded_contexts[task]["context"])
        passage = "\n\n".join(
            f"Đoạn {number}\n{chunk.strip()}" for number, chunk in enumerate(filter(str.strip, chunks), 1)
        )
        contexts.append({"code": source_codes[task], "topic": topic, "reference": reference, "passage": passage})
    original_facts = load(ROOT / "research/experiments/phase07/evidence_units.json")
    facts = [
        {"code": f"D{index:02d}", "topic": TOPICS[row["task"]][0],
         "reference": TOPICS[row["task"]][1], "fact": row["fact"]}
        for index, row in enumerate(original_facts, 1)
    ]
    assert len(facts) == 23
    save(args.staging / "review_packet.json", {
        "experiment": experiment, "bank": bank, "evidence": evidence,
        "contexts": contexts, "facts": facts, "technical_reference": technical_reference,
    })
    save(args.staging / "faculty_review_crosswalk_private.json", {
        "rows": crosswalk,
        "paired_slots_without_output": [r["experiment_id"] for r in paired if r["returned"] != "True"],
        "reference_fact_ids": {fact["code"]: row["id"] for fact, row in zip(facts, original_facts, strict=True)},
    })


if __name__ == "__main__":
    main()
