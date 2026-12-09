"""Measure paired quality by historical generation condition and normalized cost denominators."""

from argparse import ArgumentParser
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from random import Random
from audit_retained_data import OUT, load, write_csv, write_json


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("key",type=Path)
    args=parser.parse_args()
    frozen=OUT/"evaluation/bank430/paired_quality_a_blind.psv"
    assert sha256(frozen.read_bytes()).hexdigest()==frozen.with_suffix(".sha256").read_text().strip()
    mapped=load(args.key)
    annotations=[x.split("|",3) for x in frozen.read_text(encoding="utf-8").splitlines() if x.startswith("S")]
    rows=[]
    for k,(uid,answer,review,note) in zip(mapped,annotations,strict=True):
        assert uid==k["id"]
        assert (answer!="X") == k["returned"]
        options=None if answer in {"X","?"} else [] if answer=="-" else sorted(k["option_map"][a] for a in answer)
        has_right=options is not None and k["bank_key"] in options
        unique=has_right and len(options)==1
        usable=unique and k["structure_valid"] and review=="ACCEPT"
        record={j:k[j] for j in ("id","experiment_id","task","provider","mode","slot","returned","bank_key","structure_valid")}
        rows.append(dict(**record, reference_options=None if options is None else "".join(options),
                         verdict=review, right_key=has_right, right_unique=unique, ready_content=usable,
                         reference_indeterminate=answer=="?", note=note))
    assert len(rows)==96
    table=[]
    for mode in sorted({x["mode"] for x in rows}):
        group=[r for r in rows if r["mode"]==mode]
        assert len(group)==16
        fields=("returned","structure_valid","right_key","right_unique","ready_content","reference_indeterminate")
        table.append(dict(mode=mode,requested=len(group),**{f:sum(r[f] for r in group) for f in fields}))
    by_task=sorted({r["task"] for r in rows})
    data={(r["task"],r["provider"],r["mode"]):r for r in rows}
    providers=sorted({r["provider"] for r in rows})
    rng=Random(202612027)
    sampled=[[rng.choice(by_task) for _ in by_task] for _ in range(10000)]
    effects=[]
    for better, ref in [("COVERAGE_RAG","FULL_DOCUMENT"),("COVERAGE_RAG","NO_CONTEXT"),
                       ("COVERAGE_RAG","BM25_RAG"),("EVIDENCE_RAG","COVERAGE_RAG")]:
        for field in ("right_unique","ready_content"):
            diffs={t:sum(int(data[t,p,better][field])-int(data[t,p,ref][field]) for p in providers) for t in by_task}
            def effect(tasks):
                return 100*sum(diffs[t] for t in tasks)/(len(tasks)*len(providers))
            ci=sorted(effect(sample) for sample in sampled)
            effects.append(dict(condition=better,reference_condition=ref,outcome=field,points=effect(by_task),
                                bootstrap95_low=ci[249],bootstrap95_high=ci[9749],clusters=len(by_task)))
    write_csv("tables/paired_question_quality_a.csv",table)
    write_csv("evaluation/bank430/paired_quality_a_96.csv",rows)
    write_csv("tables/paired_question_quality_a_effects.csv",effects)
    report=dict(total=len(rows),returned=sum(r["returned"] for r in rows),correct_unique=sum(r["right_unique"] for r in rows),
                unknown=sum(r["reference_indeterminate"] for r in rows),content_ready=sum(r["ready_content"] for r in rows),
                per_condition=table, effects=effects)
    write_json("statistics/paired_question_quality_a.json", report)
    print(report)

    with (OUT/"tables/local_verifier_v0_v5.csv").open(encoding="utf-8-sig") as f:
        archive=[r for r in csv.DictReader(f) if r["provider"]=="OPENAI"]
    with (OUT/"tables/comparison_cost_and_latency.csv").open(encoding="utf-8-sig") as f:
        rate=next(r for r in csv.DictReader(f) if r["provider"]=="OPENAI" and r["condition"]=="EVIDENCE_RAG")
    cost=Decimal(rate["estimated_usd"])
    correct=sum(r["reference_defective"]=="False" for r in archive)
    supported=sum(r["reference_defective"]=="False" and r["V5"]=="True" for r in archive)
    def per(n):
        return str(cost/n) if n else None
    write_json("statistics/evidence_gpt_cost_denominators.json",dict(estimated_historical_gpt_usd=str(cost),
               requested=int(rate["requested"]),returned=len(archive),correct_unique=correct,
               correct_unique_retained_v5=supported,usd_per_correct_unique=per(correct),
               usd_per_correct_unique_retained_v5=per(supported),local_verifier_provider_cost_usd=0,
               cost_per_accepted_by_faculty=None))


if __name__=="__main__":
    main()
