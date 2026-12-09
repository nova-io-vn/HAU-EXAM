"""Run a paired, local retrieval pilot on one archived topic per source."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
import re
import sys
from xml.etree import ElementTree
from zipfile import ZipFile
from audit_retained_data import ROOT, PAPER, load, write_csv, write_json
from offline_ablation import terms, vector, dot, choose, CONFIGS
from inventory_documents import NS


def main():
    ap=ArgumentParser()
    ap.add_argument("--pdf-module-path",type=Path)
    ap.add_argument("--ocr-text",type=Path,required=True)
    options=ap.parse_args()
    if options.pdf_module_path:
        sys.path.insert(0,str(options.pdf_module_path))
    import pymupdf
    data=load(PAPER/"HAU_RAG_Ket_qua_10_Hoc_Lieu.json")
    rows=[]
    for src in data["sources"]:
        sid=src["id"]
        job=next(j for j in data["jobs"] if j["sourceId"]==sid and j["returned"]>0)
        file=ROOT/"demo"/src["filename"]
        if sid=="S09":
            text=options.ocr_text.read_text(encoding="utf-8-sig")
            protocol="retained OCR text, first earthworks topic"
            query="công tác đất; đào đất và đắp đất; phân loại công trình đất"
        elif file.suffix==".docx":
            with ZipFile(file) as doc:
                node=ElementTree.fromstring(doc.read("word/document.xml"))
                text="\n".join(x.text or "" for x in node.iter(f"{{{NS}}}t"))
            protocol="OOXML text"
            query=job["section"]
        else:
            limits=[int(x) for x in re.findall(r"\d+",str(job["sourcePages"]))]
            with pymupdf.open(file) as doc:
                start,end=(limits[0]-1,limits[-1]) if limits else (0,len(doc))
                assert 0<=start<end<=len(doc)
                text="\n".join(doc[i].get_text() for i in range(start,end))
            protocol=f"PyMuPDF physical pages {start+1}-{end}"
            query=job["section"]
        words=text.split()
        assert words and query
        for length,overlap in ((100,15),(350,60)):
            chunks=[]
            for i in range(0,len(words),length-overlap):
                chunks.append(" ".join(words[i:i+length]))
                if i+length>=len(words): break
            df=Counter(t for c in chunks for t in set(terms(c)))
            vectors=[vector(c,df,len(chunks)) for c in chunks]
            facets=[vector(x,df,len(chunks)) for x in re.split(r"[;；\n]+",query) if x.strip()]
            q=vector(query,df,len(chunks))
            rel=[[dot(d,f) for f in facets] for d in vectors]
            whole=[[dot(d,q)] for d in vectors]
            lengths=[len(d.split()) for d in chunks]
            def sim(i,j): return dot(vectors[i],vectors[j])
            for method in ("R","FULL","MMR"):
                ids=choose(whole if method=="MMR" else rel,sim,CONFIGS[method],0,lengths)
                cov=sum(max((rel[i][k] for i in ids),default=0) for k in range(len(facets)))/len(facets)
                rows.append(dict(source_id=sid,topic=job["section"],query=query,extractor_scope=protocol,
                                 chunk_size=length,overlap=overlap,method=method,pool=len(chunks),
                                 selected=" ".join(map(str,ids)),selected_count=len(ids),selected_units=sum(lengths[i] for i in ids),
                                 lexical_proxy=cov,extract_sha256=sha256(text.encode()).hexdigest()))
    write_csv("tables/ten_sources_local_retrieval.csv",rows)
    summary={}
    for n in (100,350):
        for m in ("R","FULL","MMR"):
            group=[r for r in rows if r["chunk_size"]==n and r["method"]==m]
            assert len(group)==10
            summary[f"{n}/{m}"]={k:median(x[k] for x in group) for k in ("pool","selected_count","selected_units","lexical_proxy")}
    write_json("statistics/ten_sources_local_retrieval.json",summary)
    print(summary)


if __name__=="__main__":
    main()

