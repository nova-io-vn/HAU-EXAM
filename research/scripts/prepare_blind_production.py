"""Create two separate files for blind first-pass review and later reconciliation."""
from pathlib import Path
import json
import secrets
import uuid
from audit_retained_data import OUT, PAPER, load

folder = OUT / "evaluation"
folder.mkdir(exist_ok=True)
blind = folder / "blind_production_C.jsonl"
key = folder / "sealed_production_C_mapping.jsonl"
if blind.exists() or key.exists():
    raise SystemExit("Review snapshot already exists. Use a distinct version for a new packet.")
corpus = load(PAPER / "HAU_RAG_Ket_qua_10_Hoc_Lieu.json")
attachments = {x["id"]: x for x in corpus["sources"]}
items = corpus["questions"].copy()
rng = secrets.SystemRandom()
rng.shuffle(items)
with blind.open("x", encoding="utf-8") as packet, key.open("x", encoding="utf-8") as mapping:
    for x in items:
        uid = str(uuid.uuid4())
        entries = list(x["options"].items())
        rng.shuffle(entries)
        variant_labels = [chr(ord("A") + i) for i in range(len(entries))]
        source = attachments[x["sourceId"]]
        review = dict(blind_id=uid, stem=x["stem"],
                      options={label: original[1] for label, original in zip(variant_labels, entries)},
                      source=dict(document=source["filename"], task_page_window=x["pages"]))
        crosswalk = dict(blind_id=uid, question_id=x["id"], job_id=x["jobId"], original_key=x["key"],
                        option_map={label: original[0] for label, original in zip(variant_labels, entries)})
        packet.write(json.dumps(review, ensure_ascii=False) + "\n")
        mapping.write(json.dumps(crosswalk, ensure_ascii=False) + "\n")
print(f"Blind packets and mappings: {len(items)}")

