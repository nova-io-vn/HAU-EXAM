"""Measure repeated production outputs and reconcile the precommitted blind reviews."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from audit_production_bank import digest, norm, signature
from audit_retained_data import OUT, load, write_csv, write_json


def main():
    ap=ArgumentParser()
    ap.add_argument("jobs",type=Path)
    ap.add_argument("blind_key",type=Path)
    args=ap.parse_args()
    folder=OUT/"evaluation/bank430"
    raw=folder/"pilot_blind_first_pass.json"
    assert sha256(raw.read_bytes()).hexdigest()==(folder/"pilot_blind_first_pass.sha256").read_text().strip()
    d=load(args.jobs)
    results={}
    for rating,item in zip(load(raw),load(args.blind_key),strict=True):
        assert rating["blind_number"]==item["n"]
        meta=item["hidden"]
        j=d["jobs"][meta["job"]]
        q=j["output"][meta["ordinal"]-1]
        assert q["stem"]==item["stem"] and q["answer"]==meta["original"]
        content_hash=digest(signature(q["stem"],{o["label"]:o["content"] for o in q["alternatives"]},[q["answer"]]))
        result=dict(job_id=meta["job"],ordinal=meta["ordinal"],arm=meta["arm"],topic=meta["topic"],kind=meta["kind"],
                    normalized_content_sha256=content_hash,
                    original_key=meta["original"],blind_key=meta["remapped"],blind_valid_choices=rating["answer"],
                    answer_correct=meta["remapped"] in rating["answer"],
                    unique_correct=len(rating["answer"])==1 and meta["remapped"]==rating["answer"],
                    decision=rating["decision"],source_anchor=rating["source_anchor"],rationale=rating["reason"])
        if not result["unique_correct"] and result["decision"] not in ("REJECT","MAJOR_REVISION"):
            result["decision"]="MAJOR_REVISION"
        results[meta["job"]]=result
    assert len(results)==30
    rows=[]
    for pair in d["pairs"]:
        a,b=(d["jobs"][pair[key]] for key in ("original","repeat"))
        assert a["config"]==b["config"] and a["doc"]==b["doc"] and a["model"]==b["model"]
        assert a["description_sha256"]==b["description_sha256"]
        assert a["provider"]==b["provider"] and len(a["output"])==len(b["output"])==4
        set_a={norm(q["stem"]).casefold() for q in a["output"]}
        set_b={norm(q["stem"]).casefold() for q in b["output"]}
        def sign(q):
            return signature(q["stem"],{o["label"]:o["content"] for o in q["alternatives"]},[q["answer"]])
        exact_a={sign(q) for q in a["output"]}
        exact_b={sign(q) for q in b["output"]}
        rows.append(dict(topic=pair["topic"],arm=pair["arm"],first_job=a["id"],repeat_job=b["id"],
                         first_count=len(a["output"]),repeat_count=len(b["output"]),
                         provider=a["provider"],model=a["model"],
                         config_sha256=sha256(json.dumps(a["config"],ensure_ascii=False,sort_keys=True).encode()).hexdigest(),
                         stem_overlap_count=len(set_a&set_b),stem_jaccard=len(set_a&set_b)/len(set_a|set_b),
                         exact_overlap_count=len(exact_a&exact_b),
                         first_blind_unique=results[a["id"]]["unique_correct"],
                         repeat_blind_unique=results[b["id"]]["unique_correct"],
                         first_blind_accept=results[a["id"]]["decision"]=="ACCEPT",
                         repeat_blind_accept=results[b["id"]]["decision"]=="ACCEPT"))
    summary=dict(pairs=len(rows),topics=len({r["topic"] for r in rows}),jobs=len(results),
                 full_outputs=sum(r["first_count"]+r["repeat_count"] for r in rows),
                 median_stem_jaccard=median(r["stem_jaccard"] for r in rows),
                 exact_overlaps=sum(r["exact_overlap_count"] for r in rows),
                 per_kind={kind:dict(reviewed=sum(r["kind"]==kind for r in results.values()),
                                     key_correct=sum(r["kind"]==kind and r["answer_correct"] for r in results.values()),
                                     combined_correct_unique=sum(r["kind"]==kind and r["unique_correct"] for r in results.values()),
                                     decisions=dict(Counter(r["decision"] for r in results.values() if r["kind"]==kind)))
                           for kind in ("original","repeat")},
                 single_review_per_job=True,usage_cost_observed=False)
    write_csv("tables/phase05_paired_production_repetitions.csv",rows)
    write_csv("evaluation/bank430/pilot_blind_key_comparison.csv",list(results.values()))
    write_json("statistics/phase05_production_repetitions.json",summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=="__main__":main()

