"""Apply the same local tokenizer budget to archived top-two retrieval rankings."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean
import re
import sys
from audit_retained_data import OUT, load, write_csv, write_json


def chunks(text):
    words=re.split(r"[ \t\n\x0b\f\r]+",text.strip())
    return [" ".join(words[i:i+100]) for i in range(0,max(1,len(words)-15),85)]


def main():
    parser=ArgumentParser()
    parser.add_argument("--model",type=Path,required=True)
    parser.add_argument("--python-module-path",type=Path)
    parser.add_argument("contexts",nargs=2,type=Path)
    args=parser.parse_args()
    if args.python_module_path:
        sys.path.insert(0,str(args.python_module_path))
    import transformers
    from transformers import AutoTokenizer
    tokenizer=AutoTokenizer.from_pretrained(str(args.model),local_files_only=True,trust_remote_code=False)
    terms={r["task"] for r in load(OUT/"experiments/phase07/evidence_units.json")}
    refs=defaultdict(list)
    for r in load(OUT/"experiments/phase07/evidence_units.json"):
        if r["status"]=="CONFIRMED":
            refs[r["task"]].append(r)
    auxiliary=defaultdict(dict)
    for row in csv.DictReader((OUT/"tables/phase07_dense_hybrid.csv").open(encoding="utf-8-sig")):
        auxiliary[row["task"]][row["method"]]=list(map(int,row["segments"].split()))
    for row in csv.DictReader((OUT/"tables/offline_ablation.csv").open(encoding="utf-8-sig")):
        if row["word_cap"]=="0" and row["method"]=="MMR":
            auxiliary[row["task"]]["MMR"]=list(map(int,row["indices"].split()))
    selected=defaultdict(dict)
    pool={}
    for p in args.contexts:
        for c in load(p)["cases"]:
            task=c["task"]
            if c["mode"]=="FULL_DOCUMENT":
                plain=re.sub(r"^\[SOURCE_CHUNK_\d+ score=[^\]]+\]\n","",c["context"])
                pool[task]=chunks(plain)
            elif c["mode"] in ("RAG","BM25_RAG","COVERAGE_RAG"):
                selected[task][c["mode"]]=[x["index"] for x in c["trace"]["retrievedChunks"]]
                assert len(selected[task][c["mode"]])<=2
    assert set(pool)==set(selected)==set(terms)
    rows=[]
    for task,ref in sorted(refs.items()):
        for method,ranking in {**selected[task],**auxiliary[task]}.items():
            for limit in (128,192,256):
                kept=[]
                for i in ranking:
                    candidate=kept+[i]
                    context="\n\n".join(pool[task][j] for j in candidate)
                    if len(tokenizer.encode(context,add_special_tokens=False))<=limit:
                        kept=candidate
                tokens=len(tokenizer.encode("\n\n".join(pool[task][i] for i in kept),add_special_tokens=False))
                count=sum(bool(set(e["chunk_indices"]).intersection(kept)) for e in ref)
                rows.append(dict(method=method,task=task,token_cap=limit,tokens=tokens,
                                 selected=" ".join(map(str,kept)),found=count,available=len(ref)))
    summary={}
    for cap in (128,192,256):
        summary[str(cap)]={}
        for method in sorted({r["method"] for r in rows}):
            data=[x for x in rows if x["method"]==method and x["token_cap"]==cap]
            assert len(data)==8
            summary[str(cap)][method]=dict(found=sum(r["found"] for r in data),
                                           available=sum(r["available"] for r in data),
                                           mean_tokens=mean(r["tokens"] for r in data))
    write_csv("tables/phase07_fixed_budget_replay.csv",rows)
    write_json("statistics/phase07_fixed_budget_replay.json",
               dict(tokenizer_snapshot=args.model.name,transformers=transformers.__version__,summary=summary))
    print(summary)


if __name__=="__main__":
    main()

