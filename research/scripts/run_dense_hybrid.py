"""Evaluate BGE-M3 dense retrieval and reciprocal-rank fusion without provider calls."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
import math
from pathlib import Path
import re
import sys
from time import perf_counter
import unicodedata
from audit_retained_data import OUT, LOGS, load, write_csv, write_json

def lexical_terms(string):
    return re.findall(r"[^\W_]+",unicodedata.normalize("NFC",string).lower())

def bm25(query,chunks):
    freqs=[Counter(lexical_terms(x)) for x in chunks]
    df=Counter(term for x in freqs for term in x)
    total=len(chunks)
    lengths=[sum(r.values()) for r in freqs]
    avg=max(1,sum(lengths)/total)
    query_terms=set(lexical_terms(query))
    score=[]
    for f,length in zip(freqs,lengths):
        score.append(sum(
            math.log(1+(total-df[token]+.5)/(df[token]+.5))*f[token]*2.2
            /(f[token]+1.2*(.25+.75*length/avg)) for token in query_terms if f[token]))
    return sorted(range(total),key=lambda i:(-score[i],i))

def windows(text):
    words=re.split(r"[ \t\n\x0b\f\r]+",text.strip())
    result=[]
    for i in range(0,len(words),85):
        result.append(" ".join(words[i:i+100]))
        if i+100>=len(words): break
    return result

def main():
    ap=ArgumentParser()
    ap.add_argument("--model",type=Path,required=True)
    ap.add_argument("--python-module-path",type=Path)
    ap.add_argument("--threads",type=int,default=4)
    ap.add_argument("contexts",nargs=2,type=Path)
    o=ap.parse_args()
    if o.python_module_path:
        sys.path.insert(0,str(o.python_module_path))
    import torch
    import transformers
    from transformers import AutoModel, AutoTokenizer
    torch.set_num_threads(o.threads)
    tokenizer=AutoTokenizer.from_pretrained(str(o.model),local_files_only=True,trust_remote_code=False)
    mdl=AutoModel.from_pretrained(str(o.model),local_files_only=True,trust_remote_code=False).eval()
    contexts=defaultdict(dict)
    for p in o.contexts:
        for q in load(p)["cases"]:
            contexts[q["task"]][q["mode"]]=q
    expected=defaultdict(list)
    for item in load(OUT/"experiments/phase07/evidence_units.json"):
        if item["status"]=="CONFIRMED":
            expected[item["task"]].append(item)
    jobs=[]
    alltexts={}
    for task, modes in contexts.items():
        full=modes["FULL_DOCUMENT"]
        source=re.sub(r"^\[SOURCE_CHUNK_\d+ score=[^\]]+\]\n","",full["context"])
        chunks=windows(source)
        assert len(chunks)==modes["COVERAGE_RAG"]["trace"]["totalChunks"]
        query=full["query"]
        for line in [query,*chunks]: alltexts.setdefault(line,len(alltexts))
        jobs.append((task,query,chunks,modes))
    vectors=[]
    max_input=0
    start=perf_counter()
    unique=list(alltexts)
    with torch.inference_mode():
        for offset in range(0,len(unique),8):
            encoded=tokenizer(unique[offset:offset+8],padding=True,truncation=False,return_tensors="pt")
            max_input=max(max_input,encoded["input_ids"].shape[1])
            assert max_input<=512
            hidden=mdl(**encoded).last_hidden_state[:,0]
            vectors.append(torch.nn.functional.normalize(hidden,p=2,dim=1))
            print("embedded",min(len(unique),offset+8),"/",len(unique),flush=True)
    z=torch.cat(vectors)
    elapsed=perf_counter()-start
    rows=[]
    for task,query,chunks,modes in jobs:
        distances=(z[[alltexts[p] for p in chunks]]@z[alltexts[query]]).tolist()
        dense=sorted(range(len(chunks)),key=lambda i:(-distances[i],i))
        sparse=bm25(query,chunks)
        sr={i:r+1 for r,i in enumerate(sparse)}
        dr={i:r+1 for r,i in enumerate(dense)}
        hybrid=sorted(range(len(chunks)),key=lambda i:(-(1/(60+sr[i])+1/(60+dr[i])),i))
        old=[x["index"] for x in modes["BM25_RAG"]["trace"]["retrievedChunks"]]
        match=sparse[:2]==old
        for name,indices in (("BGE-M3",dense[:2]),("BM25+BGE-M3-RRF",hybrid[:2])):
            hits=[u["id"] for u in expected[task] if set(u["chunk_indices"]).intersection(indices)]
            rows.append(dict(task=task,method=name,matched_unit_ids=" ".join(hits),
                available_units=len(expected[task]),found=len(hits),segments=" ".join(map(str,indices)),
                source_words=sum(len(chunks[i].split()) for i in indices),bm25_replay_matches_archive=match))
    meta=dict(model="BAAI/bge-m3",snapshot=o.model.name,pooling="normalized CLS",torch=torch.__version__,
              transformers=transformers.__version__,cpu_threads=o.threads,rrf_k=60,
              unique_texts=len(unique),max_text_tokens=max_input,offline_embedding_seconds=elapsed,
              top_k=2,source_file_sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in o.contexts})
    totals={name:dict(found=sum(r["found"] for r in rows if r["method"]==name),
                available=sum(r["available_units"] for r in rows if r["method"]==name))
            for name in ("BGE-M3","BM25+BGE-M3-RRF")}
    write_csv("tables/phase07_dense_hybrid.csv",rows)
    write_json("statistics/phase07_dense_hybrid.json",{"metadata":meta,"totals":totals})
    print(meta,totals,'verified BM25 rows',sum(r["bm25_replay_matches_archive"] for r in rows),flush=True)

if __name__=="__main__":
    main()

