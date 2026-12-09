"""Offline ablation of lexical reranking on the eight historical tasks."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import log, sqrt
from pathlib import Path
from statistics import median
import re
import unicodedata
from audit_retained_data import load, write_csv, write_json

CONFIGS = {
    "R": (0, .25, 0), "G": (.75, 0, 0), "G+R": (.75, .25, 0),
    "R-D": (0, .25, .25), "G-D": (.75, 0, .25), "FULL": (.75, .25, .25),
    "MMR": (0, .8, .2),
    "D_0125": (.75, .25, .125), "D_050": (.75, .25, .5),
}


def terms(x):
    words = re.findall(r"[^\W_]+", unicodedata.normalize("NFC", x).lower())
    return ["u:"+w for w in words]+["b:"+a+" "+b for a,b in zip(words,words[1:])]


def vector(doc, df, n):
    x = {term:(1+log(f))*(1+log((n+1)/(df[term]+1))) for term,f in Counter(terms(doc)).items()}
    norm = sqrt(sum(v*v for v in x.values()))
    return {k:v/norm for k,v in x.items()} if norm else {}


def dot(x,y):
    return sum(v*y.get(k,0) for k,v in x.items())


def choose(scores, similarities, config, constraint, lengths):
    g, r, d = config
    covered = [0]*len(scores[0])
    selected = []
    while len(selected) < 2:
        candidates = []
        for i, s in enumerate(scores):
            if i in selected or max(s) <= 0:
                continue
            if constraint and sum(lengths[j] for j in selected)+lengths[i]>constraint:
                continue
            gain = sum(max(0, x-y) for x,y in zip(s,covered))/len(s)
            redundancy = max((similarities(i,j) for j in selected), default=0)
            utility = g*gain+r*max(s)-d*redundancy
            if utility > 1e-12 or (config == CONFIGS["MMR"] and utility > -1):
                candidates.append((utility,-i))
        if not candidates:
            break
        i = -max(candidates)[1]
        selected.append(i)
        covered = [max(a,b) for a,b in zip(covered,scores[i])]
    return selected


def main():
    args=ArgumentParser()
    args.add_argument("contexts", nargs=2, type=Path)
    opts=args.parse_args()
    cases=[x for p in opts.contexts for x in load(p)["cases"]]
    task_ids=sorted({x["task"] for x in cases})
    assert len(task_ids)==8
    rows=[]
    for task in task_ids:
        subset={x["mode"]:x for x in cases if x["task"]==task}
        source=re.split(r"^\[SOURCE_CHUNK_\d+ score=[^\]]+\]\n",subset["FULL_DOCUMENT"]["context"],maxsplit=1)[-1]
        words=re.split(r"[ \t\n\x0b\f\r]+", source.strip())
        chunks=[]
        for start in range(0,len(words),85):
            chunks.append(" ".join(words[start:start+100]))
            if start+100>=len(words):
                break
        df=Counter(t for c in chunks for t in set(terms(c)))
        vec=[vector(c,df,len(chunks)) for c in chunks]
        query=subset["COVERAGE_RAG"]["query"]
        facet=[vector(f,df,len(chunks)) for f in re.split(r"[;；\n]+",query)[:20] if f.strip()]
        q=vector(query,df,len(chunks))
        scores=[[dot(x,f) for f in facet] for x in vec]
        q_scores=[[dot(x,q)] for x in vec]
        lengths=[len(re.split(r"[ \t\n\x0b\f\r]+",c)) for c in chunks]
        def sim(i,j):
            return dot(vec[i],vec[j])
        archived=[x["index"] for x in subset["COVERAGE_RAG"]["trace"]["retrievedChunks"]]
        assert len(chunks)==subset["COVERAGE_RAG"]["trace"]["totalChunks"], task
        for budget in (0,150):
            for name,cfg in CONFIGS.items():
                selected=choose(q_scores if name=="MMR" else scores,sim,cfg,budget,lengths)
                cover=sum(max((scores[i][j] for i in selected),default=0)
                          for j in range(len(facet)))/len(facet)
                red=max((sim(i,j) for i,j in combinations(selected,2)),default=0)
                rows.append(dict(task=task,method=name,word_cap=budget,indices=" ".join(map(str,selected)),
                                 chunks=len(selected),words=sum(lengths[i] for i in selected),
                                 characters=sum(len(chunks[i]) for i in selected),
                                 lexical_facet_proxy=cover,cosine_redundancy=red,
                                 archived_facet_ids_equal=selected==archived if name=="FULL" and not budget else None,
                                 source_sha256=sha256(source.encode()).hexdigest()))
    write_csv("tables/offline_ablation.csv",rows)
    summary=[]
    for budget in (0,150):
        for name in CONFIGS:
            group=[x for x in rows if x["method"]==name and x["word_cap"]==budget]
            summary.append(dict(word_cap=budget,method=name,median_chunks=median(x["chunks"] for x in group),
                                median_words=median(x["words"] for x in group),
                                median_proxy=median(x["lexical_facet_proxy"] for x in group),
                                median_redundancy=median(x["cosine_redundancy"] for x in group)))
    write_csv("tables/offline_ablation_summary.csv",summary)
    print("Replayed facet ranking",sum(bool(x["archived_facet_ids_equal"]) for x in rows),"/",len(task_ids))
    for s in summary: print(s)


if __name__=="__main__":
    main()

