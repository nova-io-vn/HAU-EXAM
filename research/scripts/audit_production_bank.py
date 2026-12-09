"""Reconcile the production bank with retained generation and teaching snapshots."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unicodedata
from audit_retained_data import PAPER, ROOT, load, write_csv, write_json


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts=[]

    def handle_data(self,data):
        self.parts.append(data)

    def handle_endtag(self,tag):
        if tag in ("p","div","li","br"):
            self.parts.append(" ")


def norm(value):
    text=unicodedata.normalize("NFC",unescape(value or ""))
    if re.search(r"<(?:p|div|span|em|strong|br|ol|li|ul)(?:\s|>)",text,re.I):
        parser=PlainText()
        parser.feed(text)
        text="".join(parser.parts)
    return " ".join(re.sub(r"^\[K\d+\]\s*","",text.strip()).split())


def signature(stem,options,correct):
    return norm(stem), tuple(sorted(norm(x) for x in options.values())),tuple(sorted(norm(options[k]) for k in correct if k in options))


def content_key(q):
    return signature(q["content"],{o["label"]:o["content"] for o in q["options"]},[o["label"] for o in q["options"] if o["correct"]])


def digest(value):
    return sha256(json.dumps(value,ensure_ascii=False).encode()).hexdigest()


def main():
    ap=ArgumentParser()
    ap.add_argument("bank", type=Path)
    ap.add_argument("external_jobs",type=Path)
    a=ap.parse_args()
    b=load(a.bank)
    ext=load(a.external_jobs)
    c=load(PAPER/"HAU_RAG_Ket_qua_10_Hoc_Lieu.json")
    repeats=load(PAPER/"HAU_RAG_Nhat_ky_Production_Hoc_lieu_demo.json")["operationalRepeats"]
    repeat_ids={r["jobId"] for r in repeats}
    compared={j["id"]:j for j in b["jobs"]}
    assert {r["jobId"] for r in c["jobs"]}<=compared.keys()
    assert not b["unavailable"]
    bank=b["bank"]
    assert len({q["id"] for q in bank})==len(bank)
    assert {q["id"] for q in b["archived"]} <= {q["id"] for q in bank}
    origins=defaultdict(list)
    for q in c["questions"]:
        origins[signature(q["stem"],q["options"],[q["key"]])].append(("C",q["jobId"],q["id"]))
    metadata=[]
    for j in ext:
        assert j["status"]=="COMPLETED" and not j.get("detailError")
        subset="REPEAT" if j["id"] in repeat_ids else "OTHER_SOURCE"
        for ordinal,q in enumerate(j["result"],1):
            ckey=signature(q["stem"],{o["label"]:o["content"] for o in q["options"]},[q["correctAnswer"]])
            origins[ckey].append((subset,j["id"],str(ordinal)))
        # Study audit contains IDs and parameters only, with private filenames withheld.
        metadata.append(dict(job_id=j["id"],subset=subset,outputs=len(j["result"]),model=j["model"],
                             provider=j["provider"],created_at=j["createdAt"],document_id=(j["document"] or {}).get("id"),
                             source_eligible_for_ten_books=subset=="REPEAT",parameters=j["parameters"]))
    capacities=Counter(content_key(q) for q in bank if q["source"]=="AI")
    assert capacities==Counter({k:len(v) for k,v in origins.items()})
    demo=load(ROOT/"demo/bo-du-lieu-lich-su.json")["questions"]
    demos={content_key(x):x["code"] for x in demo}
    rows=[]
    for q in bank:
        key=content_key(q)
        matches=origins.get(key,[]) if q["source"]=="AI" else []
        partitions=sorted(set(m[0] for m in matches))
        scope="|".join(partitions) if matches else "MANUAL"
        opts=q["options"]
        key_count=sum(bool(o["correct"]) for o in opts)
        type_ok=(key_count==1 if q["type"]=="SINGLE_CHOICE" else key_count>=1)
        structural=(bool(norm(q["content"]) or q["hasImage"]) and len(opts)>=2 and
                    len({o["label"] for o in opts})==len(opts) and type_ok and
                    all(norm(o["content"]) or o["hasImage"] for o in opts))
        rows.append(dict(bank_id=q["id"],source=q["source"],status=q["status"],type=q["type"],
                         created_at=q["createdAt"],updated_at=q["updatedAt"],
                         normalized_stem_sha256=digest(key[0]),normalized_content_sha256=digest(key),
                         origin_candidates=scope,unique_origin=len(matches)==1,
                         candidate_job_ids="|".join(sorted({m[1] for m in matches})),
                         candidate_c_ids="|".join(m[2] for m in matches if m[0]=="C"),
                         demo_seed_code=demos.get(key) if q["source"]=="MANUAL" else None,
                         option_count=len(opts),marked_answer_count=key_count,
                         basic_bank_structure_valid=structural))
    by_stem=Counter(r["normalized_stem_sha256"] for r in rows)
    by_sig=Counter(r["normalized_content_sha256"] for r in rows)
    summary=dict(observed_at=b["observedAt"],scope=b["scope"],visible_bank=len(bank),
                 bank_sources=dict(Counter(q["source"] for q in bank)),bank_statuses=dict(Counter(q["status"] for q in bank)),
                 jobs_visible=len(b["jobs"]),documents_visible=len(b["documents"]),
                 research_jobs_matched=len(c["jobs"]),production_ai_outputs_matched=sum(capacities.values()),
                 generator_origin_totals=dict(Counter(p[0] for group in origins.values() for p in group)),
                 bank_rows_by_provenance=dict(Counter(r["origin_candidates"] for r in rows)),
                 candidate_origin_ambiguous=sum(q["source"]=="AI" and not q["unique_origin"] for q in rows),
                 duplicate_content_groups=sum(n>1 for n in by_sig.values()),
                 rows_in_duplicate_content_groups=sum(n for n in by_sig.values() if n>1),
                 duplicate_stem_groups=sum(n>1 for n in by_stem.values()),
                 rows_in_duplicate_stem_groups=sum(n for n in by_stem.values() if n>1),
                 basic_structure_pass=sum(r["basic_bank_structure_valid"] for r in rows),
                 manual_demo_content_matches=sum(bool(r["demo_seed_code"]) for r in rows),
                 dataset_D_confirmed_new_ai_within_ten_books=0)
    write_csv("data/production_bank_inventory_430.csv",rows)
    write_csv("data/production_non_c_job_metadata.csv",[dict(r,parameters=json.dumps(r["parameters"],ensure_ascii=False)) for r in metadata])
    write_json("data/production_bank_census_430.json",dict(summary,inventory_hash=digest(rows)))
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=="__main__":main()

