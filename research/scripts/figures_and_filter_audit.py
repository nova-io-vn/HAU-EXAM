from pathlib import Path
from collections import defaultdict
import csv
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from audit_retained_data import OUT, load, write_csv

p=OUT/"figures"
p.mkdir(exist_ok=True)
rows=list(csv.DictReader((OUT/"tables/offline_ablation.csv").open(encoding="utf-8-sig")))
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"pdf.fonttype":42})
fig,ax=plt.subplots(figsize=(6.3,3.6),layout="constrained")
subset=[x for x in rows if x["word_cap"]=="0" and x["method"] in ("G+R","FULL","MMR")]
for method,label,color,mark in (("G+R","Bỏ phạt dư thừa","#9b4b17","s"),("FULL","Phương pháp đầy đủ","#164c76","o"),("MMR","MMR","#227159","^")):
 selected=[x for x in subset if x["method"]==method]
 ax.scatter([int(x["words"]) for x in selected],[float(x["lexical_facet_proxy"]) for x in selected],
            label=label,color=color,marker=mark,s=35,alpha=.8)
ax.set_xlabel("Đơn vị văn bản được chọn");ax.set_ylabel("Điểm bao phủ từ vựng")
ax.grid(alpha=.23);ax.legend(loc="best",frameon=False)
fig.savefig(p/"offline_retrieval_context_tradeoff.pdf")
plt.close(fig)

rows=[json.loads(x) for x in (OUT/"evaluation/question_reviews.jsonl").read_text(encoding="utf-8").splitlines()]
result=[]
for s in ("A","C"):
  rated=[r for r in rows if r["dataset"]==s and r["key_correct"] is not None]
  bad=[r for r in rated if not r["key_correct"] or r["unique_correct"] is False]
  good=[r for r in rated if r["key_correct"] and r["unique_correct"]]
  result.append(dict(dataset=s,labels_available=len(rated),false_or_nonunique=len(bad),
                      v1_flagged_wrong_or_nonunique=sum(not r["structure_passed"] for r in bad),
                      v1_missed_wrong_or_nonunique=sum(r["structure_passed"] for r in bad),
                      v1_flagged_correct_unique=sum(not r["structure_passed"] for r in good)))
write_csv("tables/retrospective_structure_filter.csv",result)
print(result)

