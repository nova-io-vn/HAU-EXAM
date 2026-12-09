"""Compare V0/V1/V2 on the identical labeled archived evidence-prompt outputs."""
import json
from collections import defaultdict
from audit_retained_data import LOGS, OUT, PAPER, load, write_csv, write_json

labels = {(x["task"],x["provider"],x["condition"],x["item_in_call"]):x
          for x in load(PAPER/"HAU_RAG_Nhat_ky_va_cham_69_cau.json")["items"]
          if x["study"]=="original" and x["condition"]=="EVIDENCE_RAG"}
items=[]
assisted={a["question_id"]:a for a in load(OUT/"experiments/phase08/assisted_filter_annotations.json")}
for log in ("ket-qua-doi-chung-rag.json","ket-qua-doi-chung-rag-pdf.json"):
    for i,run in enumerate(load(LOGS/log)["attempts"],1):
        if run["contextMode"]!="EVIDENCE_RAG": continue
        for n,(candidate,check) in enumerate(zip(run["candidates"],run["checks"]),1):
            h=labels.get((run["task"],run["provider"],run["contextMode"],n))
            if h is None: continue
            assert h["stem"]==candidate["question"] and h["answer_marked"]==candidate["correctAnswer"]
            uid=f"A:{log[:-5]}:{i}:{n}"
            judge=assisted[uid]
            v1=bool(check["valid"])
            v2=v1 and bool(check["exactQuote"] and check["allRationales"])
            v3=v2 and judge["citation_judgment"]=="SUPPORTS"
            v4=v1 and judge["solver_choice"]==candidate["correctAnswer"]
            items.append(dict(question_id=uid,task=run["task"],provider=run["provider"],
                              correct_key=bool(h["correct_key"]),unique=bool(h["exactly_one_correct"]),
                              reference_key_defect=not(h["correct_key"] and h["exactly_one_correct"]),
                              grounding_note=h["quoted_evidence_supports_answer"],
                              literal_match=bool(check["exactQuote"]),
                              four_rationales=bool(check["allRationales"]),
                              V0_kept=True,V1_kept=v1,V2_kept=v2,
                              V3_kept=v3,V4_kept=v4,V5_kept=v3 and v4,
                              assisted_entailment=judge["citation_judgment"],
                              assisted_solver=judge["solver_choice"]))
assert len(items)==len(labels)
assert {x["question_id"] for x in items}==set(assisted)
summary={}
for mode in ("V0","V1","V2","V3","V4","V5"):
    keep=f"{mode}_kept"
    summary[mode]={"total":len(items),
        "kept":sum(x[keep] for x in items),
        "key_defect_total":sum(x["reference_key_defect"] for x in items),
        "key_defect_kept":sum(x[keep] and x["reference_key_defect"] for x in items),
        "key_valid_rejected":sum(not x[keep] and not x["reference_key_defect"] for x in items)}
write_csv("tables/phase08_paired_filter_replay.csv",items)
write_json("statistics/phase08_paired_filter_replay.json",summary)
print(summary)

