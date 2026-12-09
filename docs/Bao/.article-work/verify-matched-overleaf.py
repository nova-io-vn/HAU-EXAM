import hashlib
import os
import re
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED
import pymupdf as pdf
home=Path('docs/Bao')
root=home/'HAU_RAG_Manuscript_Matched'
qa=Path(os.environ['TEMP'])/'hau-matched-qa'
qa.mkdir(exist_ok=True)
names=['LNCS_EN','CSNT_EN']
checksums={}
for name in names:
    folder=root/name
    asset_paths=[Path('manuscript.tex'),*sorted(Path('figures').glob('*.pdf'))]
    asset_paths=[Path('manuscript.tex'),*sorted(p.relative_to(folder) for p in (folder/'figures').glob('*.pdf'))]
    checksums[name]={p.as_posix():hashlib.sha256((folder/p).read_bytes()).hexdigest() for p in asset_paths}
    d=pdf.open(folder/'main.pdf')
    words=[]
    all_text=[]
    for page in d:
        page_text=page.get_text()
        all_text.append(page_text)
        for block in page.get_text('dict')['blocks']:
            if not block.get('lines'): continue
            block_lines=[''.join(span['text'] for span in line['spans']).strip() for line in block['lines']]
            for first, second in zip(block_lines,block_lines[1:]):
                if re.search(r'\b[a-zA-Z]{2,}[-\u00ad]$',first) and re.match(r'[a-z]{2,}\b',second):
                    words.append((page.number+1,first[-28:],second[:22]))
    joined='\n'.join(all_text)
    assert not words,(name,words)
    assert all(v in joined for v in ['0.0012','0.0010','gpt-4.1-mini','gemini-3.1-flash-lite','14 of 14','7227','2483'])
    assert '??' not in joined
    contact=pdf.open()
    page=contact.new_page(width=852,height=((len(d)+3)//4)*270)
    for i in range(len(d)):
        x,y=i%4*213,i//4*270
        page.show_pdf_page(pdf.Rect(x+2,y+2,x+211,y+268),d,i)
        if i in (0,len(d)-1) or ('7227' in all_text[i] and name=='CSNT_EN'):
            d[i].get_pixmap(matrix=pdf.Matrix(1.33,1.33),alpha=False).save(qa/f'{name}-{i+1:02}.png')
    page.get_pixmap(alpha=False).save(qa/f'{name}-contact.png')
    print(name,len(d),'pages',len(words),'split words',len(joined),'characters')
assert checksums[names[0]]==checksums[names[1]]
print('Identical manuscript and figures:',checksums[names[0]])
for name in names:
    folder=root/name
    stem=home/f'HAU_RAG_{name}_Dong_Nhat'
    copyfile(folder/'main.pdf',stem.with_suffix('.pdf'))
    with ZipFile(stem.with_suffix('.zip'),'w',ZIP_DEFLATED) as zip:
        for p in sorted(folder.rglob('*')):
            if p.is_file() and (p.suffix in ['.tex','.cls','.md'] or p.parent.name=='figures'):
                zip.write(p,p.relative_to(folder).as_posix())
    with ZipFile(stem.with_suffix('.zip')) as zip:
        assert zip.testzip() is None
        assert 'main.tex' in zip.namelist()

