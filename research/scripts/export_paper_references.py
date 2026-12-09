from pathlib import Path
import re
p=Path("research/paper/HAU_RAG_LNCS_VI_REVISED.tex")
text=p.read_text(encoding="utf-8")
entries=[]
keys=set()
for key, value in re.findall(r"^\\bibitem\{([^}]+)\} ([^\n]+)",text,re.M):
    assert key not in keys, f"Duplicate bibliography key: {key}"
    keys.add(key)
    urls=re.findall(r"\\url\{([^}]+)\}|\\href\{([^}]+)\}",value)
    url=(urls[0][0] or urls[0][1]).replace(r"\&","&") if urls else ""
    clean=re.sub(r"\\url\{[^}]+\}|\\href\{[^}]+\}\{[^}]+\}","",value).strip()
    split=clean.split(": ",1)
    if len(split)==1:
        author,title=clean.split(". ",1)
    else:
        author,title=split
    title=title.split(". In:",1)[0].split(". International Journal",1)[0]
    if key not in ("qgeval","ares","uiteduq","examgen","bm25","mmr","lewis","phobert","vietir","distractors","kurdi","faithful","order"):
        title=title.split(". ",1)[0]
    title=title.rstrip(".").replace("\\ "," ")
    fields=[("author","{"+author+"}"),("title",title),("note",clean)]
    entry_type="misc"
    if key=="haladyna":
        entry_type="article"
        fields=[("author","Haladyna, Thomas M. and Downing, Steven M. and Rodriguez, Michael C."),
                ("title",title),("journal","Applied Measurement in Education"),
                ("volume","15"),("number","3"),("pages","309--334")]
    years=re.findall(r"(?:\(|\b)((?:19|20)\d{2})(?:\)|\b)",clean)
    if years: fields.insert(2,("year",years[-1] if key not in ("openaiprice","geminiprice") else years[0]))
    if url: fields.append(("url",url))
    if url.startswith("https://doi.org/"): fields.append(("doi",url.removeprefix("https://doi.org/")))
    fields=[(k,v.replace("%",r"\%") if k=="url" else v) for k,v in fields]
    entries.append("@"+entry_type+"{"+key+",\n"+",\n".join("  "+k+" = {"+v+"}" for k,v in fields)+"\n}")
assert keys >= {"lewis","bm25","haladyna","qgeval"}
p.with_name("references.bib").write_text("\n\n".join(entries)+"\n",encoding="utf-8")

