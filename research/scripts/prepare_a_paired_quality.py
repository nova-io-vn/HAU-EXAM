"""Draw one fixed output slot per task, provider and condition from historical A."""

from argparse import ArgumentParser
import json
from pathlib import Path
from random import Random
from string import ascii_uppercase
from audit_retained_data import LOGS, load


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    args=p.parse_args()
    grouped={}
    for filename in ("ket-qua-doi-chung-rag.json", "ket-qua-doi-chung-rag-pdf.json"):
        for number, row in enumerate(load(LOGS/filename)["attempts"],1):
            if row["contextMode"] not in {"NO_CONTEXT","FULL_DOCUMENT","RAG","BM25_RAG","COVERAGE_RAG","EVIDENCE_RAG"}:
                continue
            index=(row["task"],row["provider"],row["contextMode"])
            assert index not in grouped
            grouped[index]=(filename, number, row)
    assert len(grouped)==96
    rng=Random(202612026)
    blocks=sorted({k[:2] for k in grouped})
    slot={key:rng.randrange(3) for key in blocks}
    candidates=list(sorted(grouped.items()))
    rng.shuffle(candidates)
    blinded=[]
    key=[]
    for number, ((task,provider,mode),(filename,attempt,row)) in enumerate(candidates,1):
        index=slot[task,provider]
        uid=f"S{number:02d}"
        returned=row.get("candidates", [])
        item=returned[index] if index<len(returned) else None
        options=item["options"].copy() if item else []
        rng.shuffle(options)
        shuffled=dict(zip(ascii_uppercase[:len(options)],options,strict=True))
        blinded.append(dict(id=uid,task=task,stem=item["question"] if item else None,
                            options={k:o["content"] for k,o in shuffled.items()}))
        key.append(dict(id=uid, experiment_id=f"A:{filename[:-5]}:{attempt}:{index+1}", task=task, provider=provider,
                        mode=mode, slot=index+1, returned=item is not None, bank_key=item["correctAnswer"] if item else None,
                        structure_valid=bool(item and row["checks"][index]["valid"]), option_map={k:o["label"] for k,o in shuffled.items()}))
    for filename, rows in [("paired_quality_blind.json",blinded),("paired_quality_key_private.json",key)]:
        (args.directory/filename).write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
