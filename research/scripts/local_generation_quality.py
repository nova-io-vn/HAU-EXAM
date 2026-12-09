"""Freeze a key-blind packet of valid local outputs and join its editorial review."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from audit_retained_data import OUT, load, write_csv, write_json
from run_local_rag_followup import load_rows


def freeze(files, private):
    calls=[x for f in files for x in load_rows(f)]
    assert len(calls)==36 and all(x["context_token_cap"]==256 for x in calls)
    rng=Random(202612028)
    valid=[x for x in calls if x["structure_valid"]]
    assert valid
    rng.shuffle(valid)
    packet, keys = [], []
    for no,row in enumerate(valid,1):
        src=row["parsed"]
        labels=list("ABCD")
        rng.shuffle(labels)
        options=dict(zip("ABCD",labels,strict=True))
        uid=f"L{no:02d}"
        packet.append(dict(id=uid,stem=src["stem"],options={k:src["options"][v] for k,v in options.items()}))
        keys.append(dict(id=uid,model=row["model"],task=row["task"],mode=row["mode"],seed=row["seed"], original_key=src["answer"],options_map=options))
    for name,items in (("local_gen_quality_blind.json",packet),("local_gen_quality_key_private.json",keys)):
        (private/name).write_text(json.dumps(items,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def evaluate(files, private):
    keys=load(private/"local_gen_quality_key_private.json")
    form=OUT/"evaluation/bank430/local_generation_quality_blind.psv"
    assert sha256(form.read_bytes()).hexdigest()==form.with_suffix(".sha256").read_text().strip()
    annotated=[x.split("|",3) for x in form.read_text(encoding="utf-8").splitlines() if x.startswith("L")]
    rows=[]
    for key,(uid,choices,editorial,note) in zip(keys,annotated,strict=True):
        assert key["id"]==uid
        labels=None if choices=="?" else [] if choices=="-" else sorted(key["options_map"][c] for c in choices)
        right=labels==[key["original_key"]]
        row={k:key[k] for k in ("id","model","task","mode","seed","original_key")}
        rows.append(dict(**row,solved=labels,correct_unique=right,ready_content=right and editorial=="ACCEPT",
                         verdict=editorial,note=note))
    write_csv("evaluation/bank430/local_generation_review.csv", [dict(r,solved="".join(r["solved"]) if r["solved"] else None) for r in rows])
    analyses=defaultdict(lambda:dict(requested=0,valid=0,correct_unique=0,ready_content=0))
    for f in files:
        for row in load_rows(f):
            group=analyses[row["model"],row["mode"]]
            group["requested"]+=1
            group["valid"]+=row["structure_valid"]
    for row in rows:
        group=analyses[row["model"],row["mode"]]
        group["correct_unique"]+=row["correct_unique"]
        group["ready_content"]+=row["ready_content"]
    result=[dict(model=a,mode=b,**data) for (a,b),data in sorted(analyses.items())]
    write_json("statistics/local_generation_editorial_quality.json",result)
    write_csv("tables/local_generation_editorial_quality.csv",result)
    print(result)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=("freeze","score"))
    parser.add_argument("private",type=Path)
    parser.add_argument("files",nargs=2,type=Path)
    args=parser.parse_args()
    function=freeze if args.phase=="freeze" else evaluate
    function(args.files,args.private)
