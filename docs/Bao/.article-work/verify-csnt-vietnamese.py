import os,re
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from shutil import copyfile
import pymupdf as p
home=Path('docs/Bao')
folder=home/'HAU_RAG_Manuscript_Matched/CSNT_VI'
stem=home/'HAU_RAG_CSNT_VI_Dong_Nhat'
qa=Path(os.environ['TEMP'])/'hau-csnt-vi-qa'
qa.mkdir(exist_ok=True)
doc=p.open(folder/'main.pdf')
joined=' '.join(page.get_text() for page in doc)
for marker in ['Đánh giá hiệu quả','Tóm tắt','Từ khóa','14/14','gemini-3.1-flash-lite','gpt-4.1-mini','Tài liệu tham khảo','2483','7227']:
    assert re.sub(r'\s+', '', marker) in re.sub(r'\s+', '', joined), marker
assert '??' not in joined and '\ufffd' not in joined
for page in doc:
    assert not re.search(r'\b(?:re-\s*trieval|cover-\s*age)\b',page.get_text(),re.I),page.number
for page_no in (0,len(doc)-1):
    doc[page_no].get_pixmap(matrix=p.Matrix(1.25,1.25)).save(qa/f'page-{page_no+1:02}.png')
print('pages=',len(doc),'biblio=',len(re.findall(r'\\bibitem', (folder/'manuscript.tex').read_text(encoding='utf-8'))))
copyfile(folder/'main.pdf',stem.with_suffix('.pdf'))
names=['main.tex','manuscript.tex','README.md','figures/method-overview.pdf','figures/observed-audit.pdf']
with ZipFile(stem.with_suffix('.zip'),'w',ZIP_DEFLATED) as z:
    for name in names:
        z.write(folder/name,name)
with ZipFile(stem.with_suffix('.zip')) as z:
    assert z.namelist()==names and z.testzip() is None

