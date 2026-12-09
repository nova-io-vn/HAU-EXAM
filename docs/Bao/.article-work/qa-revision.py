import pymupdf as p
from pathlib import Path
for lang in ("English","Vietnamese"):
    d=p.open(Path("docs/Bao/HAU_RAG_18_Revision")/lang/"main.pdf")
    print(lang,len(d))
    for i,x in enumerate(d,1):
        t=x.get_text()
        blocks=x.get_text("blocks")
        print(i,len(t),round(max(b[3] for b in blocks)),t.splitlines()[0],t.splitlines()[-1])

