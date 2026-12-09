from pathlib import Path
import collections, os, re, unicodedata
import pymupdf as pdf
work=Path("docs/Bao/HAU_RAG_18_Revision")
qa=Path(os.environ["TEMP"])/"hau-revision-layout"
qa.mkdir(exist_ok=True)
for lang in ("English","Vietnamese"):
    directory=work/lang
    text=(directory/"main.tex").read_text(encoding="utf-8")
    refs=set(re.findall(r"\\bibitem\{([^}]+)\}",text))
    cite={k for group in re.findall(r"\\cite\{([^}]+)\}",text) for k in group.split(",")}
    assert refs==cite, (lang,refs-cite,cite-refs)
    doc=pdf.open(directory/"main.pdf")
    assert len(doc)>=17
    # Split the original from the new bibliography before auditing duplicates.
    body=text.split(r"\begin{thebibliography}")[0]
    normalized=unicodedata.normalize("NFC",body)
    sentences=[re.sub(r"\s+"," ",s).strip().casefold() for s in re.split(r"(?<=[.!?])\s+",normalized) if not any(x in s for x in ("\\", "&", "$"))]
    duplicates=[(s,n) for s,n in collections.Counter(sentences).items() if n>1 and len(s)>100]
    print(lang,len(doc),"pages",len(refs),"bibliography entries","repeated long prose sentences:",len(duplicates))
    assert not duplicates,duplicates
    joined="\n".join(x.get_text() for x in doc)
    assert "\ufffd" not in joined and "??" not in joined
    for marker in ("gpt-4.1-mini","gemini-3.1-flash-lite","7227","2483"):
        assert marker in joined, (lang,marker)
    mosaic=pdf.open()
    per_row=4
    page=mosaic.new_page(width=960,height=((len(doc)+per_row-1)//per_row)*307)
    for i,x in enumerate(doc):
        left,top=i%per_row*240,i//per_row*307
        page.show_pdf_page(pdf.Rect(left+3,top+4,left+237,top+303),doc,i)
        assert len(x.get_text().strip())>500,(lang,i+1)
        t=x.get_text()
        if i==0 or "7227" in t or "367d21" in t or i==len(doc)-1 or "7227" in doc[i-1].get_text():
            x.get_pixmap(matrix=pdf.Matrix(1.33,1.33),alpha=False).save(qa/f"{lang}-{i+1:02}.png")
    page.get_pixmap(matrix=pdf.Matrix(1,1),alpha=False).save(qa/f"{lang}-contact.png")

