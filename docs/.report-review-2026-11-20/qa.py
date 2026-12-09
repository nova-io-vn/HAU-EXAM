from pathlib import Path
import pymupdf,json
from PIL import Image,ImageDraw
root=Path(__file__).parent
pdf=root/'updated-fields.pdf'
doc=pymupdf.open(pdf);qa=root/'qa';qa.mkdir(exist_ok=True)
report=[]
for i,pg in enumerate(doc):
 text=pg.get_text();boxes=[]
 for block in pg.get_text('dict')['blocks']:
  if block['type']!=0:continue
  for line in block['lines']:
   for span in line['spans']:
    r=pymupdf.Rect(span['bbox'])
    if r.x0<20 or r.x1>pg.rect.width-20 or r.y0<15 or r.y1>pg.rect.height-15:boxes.append((span['text'],tuple(r)))
 report.append({'page':i+1,'characters':len(text),'out_of_page_text':boxes,'missing_glyphs':text.count('\ufffd'),'head':text[:100]})
 pg.get_pixmap(matrix=pymupdf.Matrix(1.1,1.1)).save(qa/f'page-{i+1:03d}.png')
for start in range(0,len(doc),8):
 sheet=Image.new('RGB',(1600,1140),'#e1e1e1')
 for j in range(min(8,len(doc)-start)):
  im=Image.open(qa/f'page-{start+j+1:03d}.png');im.thumbnail((380,530))
  x=10+(j%4)*400;y=25+(j//4)*570;sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x,y-18),str(start+j+1),fill='black')
 sheet.save(qa/f'sheet-{start//8+1:02d}.png')
(root/'qa-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('PAGES',len(doc),'MISSING_GLYPHS',sum(x['missing_glyphs'] for x in report))
print('PAGE_BOUNDARY_ISSUES',[x for x in report if x['out_of_page_text']])
print('SPARSE',[(x['page'],x['characters'],x['head'][:40]) for x in report if x['characters']<200])
