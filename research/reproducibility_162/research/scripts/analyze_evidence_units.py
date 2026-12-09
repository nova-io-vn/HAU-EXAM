"""Score selected chunks against a small set of manually examined evidence units."""
from collections import defaultdict
from audit_retained_data import OUT, LOGS, load, write_csv, write_json

modes=("NO_CONTEXT","FULL_DOCUMENT","RAG","BM25_RAG","COVERAGE_RAG","EVIDENCE_RAG")
annotations=load(OUT/"experiments/phase07/evidence_units.json")
groups=defaultdict(list)
for a in annotations:
    groups[a["task"]].append(a)
calls=defaultdict(list)
for filename in ("ket-qua-doi-chung-rag.json","ket-qua-doi-chung-rag-pdf.json"):
    for j in load(LOGS/filename)["attempts"]:
        calls[j["task"],j["contextMode"]].append(j)
assert len(groups)==8 and len(calls)==48

rows=[]
for task,labels in sorted(groups.items()):
    confirmed=[x for x in labels if x["status"]=="CONFIRMED"]
    for mode in modes:
        runs=calls[task,mode]
        assert len(runs)==2
        retrieved={tuple(x["index"] for x in j["trace"]["retrievedChunks"]) for j in runs}
        assert len(retrieved)==1
        ids=set(next(iter(retrieved)))
        visited=[x["id"] for x in confirmed
                 if mode=="FULL_DOCUMENT" or bool(ids.intersection(x["chunk_indices"]))]
        partial=[x["id"] for x in labels if x["status"]=="PARTIAL_EXTRACT"
                 and (mode=="FULL_DOCUMENT" or ids.intersection(x["chunk_indices"]))]
        rows.append(dict(task=task,mode=mode,reference_units=len(labels),
                         confirmed_source_units=len(confirmed),confirmed_retrieved=len(visited),
                         out_of_reach=len(labels)-len(confirmed),covered_ids=" ".join(visited),
                         selected_partial_ids=" ".join(partial),indices_zero_based=" ".join(map(str,sorted(ids)))))
totals={}
for mode in modes:
    items=[r for r in rows if r["mode"]==mode]
    bases=sum(x["confirmed_source_units"] for x in items)
    counted=sum(x["confirmed_retrieved"] for x in items)
    totals[mode]={"found":counted,"confirmed_source_units":bases,
                  "all_expected_units":sum(r["reference_units"] for r in items)}
write_csv("tables/phase07_evidence_coverage.csv",rows)
write_json("statistics/phase07_evidence_coverage.json",totals)
print(totals)

