"""Compute topic-level sensitivity intervals and a token-budget comparison figure."""
from collections import defaultdict
import csv
from pathlib import Path
import random
from statistics import mean
from audit_retained_data import OUT,load,write_json


def interval(values, resamples):
    lower=sorted(mean(values[i] for i in sample) for sample in resamples)
    return {"point":mean(values),"percentile_95":[lower[int(.025*len(lower))],lower[int(.975*len(lower))]]}


def main():
    path=OUT/"tables/phase05_paired_production_repetitions.csv"
    paired=defaultdict(list)
    for row in csv.DictReader(path.open(encoding="utf-8-sig")):
        paired[row["topic"]].append(row)
    assert len(paired)==5 and all(len(rs)==3 for rs in paired.values())
    randomizer=random.Random(202612025)
    sampled=[randomizer.choices(range(5),k=5) for _ in range(10000)]
    effects={}
    for metric in ("blind_unique","blind_accept"):
        deltas=[mean(int(r["repeat_"+metric]=="True")-int(r["first_"+metric]=="True") for r in rows)
                for _,rows in sorted(paired.items())]
        effects[metric]=interval(deltas,sampled)
    write_json("statistics/phase05_repeat_topic_sensitivity.json",
               dict(effects=effects,unit="five topics",seed=202612025,bootstrap_n=10000,
                    interpretation="Descriptive sensitivity, no causal interpretation"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"pdf.fonttype":42})
    data=load(OUT/"statistics/phase07_fixed_budget_replay.json")["summary"]
    fig,ax=plt.subplots(figsize=(6.25,3.5),layout="constrained")
    for key,label,style in (("BM25_RAG","BM25","o-"),("COVERAGE_RAG","Theo khía cạnh","s-"),
                            ("BM25+BGE-M3-RRF","BM25 + BGE-M3","^--"),("MMR","MMR","d-."),("BGE-M3","BGE-M3","v:")):
        caps=sorted(map(int,data))
        ax.plot(caps,[data[str(cap)][key]["found"] for cap in caps],style,label=label,linewidth=1.8,markersize=5)
    ax.set(xlabel="Trần token ngữ cảnh (tokenizer BGE-M3)",ylabel="Đơn vị căn cứ giữ được (trên 19)",xticks=caps)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(alpha=.23);ax.legend(ncols=2,frameon=False)
    path=OUT/"figures/phase07_fixed_token_budget.pdf"
    fig.savefig(path)
    print(effects)


if __name__=="__main__":
    main()

