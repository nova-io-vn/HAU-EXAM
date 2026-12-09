from pathlib import Path
from collections import Counter
from docx import Document
from docx.oxml.ns import qn
import json,zipfile
root=Path(__file__).parent
p=root/'2255010017_Đinh Quốc Bảo_2027_BAN_GOC.docx'
d=Document(p)
data={'paragraphs':[],'tables':[],'sections':[]}
for i,x in enumerate(d.paragraphs):
 data['paragraphs'].append({'i':i,'style':x.style.name,'text':x.text,'pagebreak':bool(x._p.xpath('.//w:br[@w:type="page"]')),'sect':bool(x._p.xpath('./w:pPr/w:sectPr')),'drawing':bool(x._p.xpath('.//w:drawing|.//w:pict'))})
for i,t in enumerate(d.tables):data['tables'].append({'i':i,'rows':[[c.text for c in r.cells] for r in t.rows]})
for i,s in enumerate(d.sections):data['sections'].append({'i':i,'start':str(s.start_type),'margins_cm':[v.cm if v else None for v in [s.top_margin,s.bottom_margin,s.left_margin,s.right_margin]],'page_cm':[s.page_width.cm,s.page_height.cm]})
(root/'audit.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
with (root/'audit.txt').open('w',encoding='utf8') as f:
 for x in data['paragraphs']:f.write(f"P{x['i']:04d} [{x['style']}] {x['text']}\n")
 for t in data['tables']:
  f.write(f"\nTABLE {t['i']}\n")
  for r in t['rows']:f.write(' | '.join(r)+'\n')
print('paragraphs',len(d.paragraphs),'tables',len(d.tables),'inline_images',len(d.inline_shapes),'sections',data['sections'])
print('fonts',Counter(r.font.name for p in d.paragraphs for r in p.runs).most_common(10))
print('headings')
for x in data['paragraphs']:
 if x['style'].lower().startswith('heading') or x['text'].startswith('CHƯƠNG '):print(x['i'],x['style'],x['text'][:180])
print('table_summaries')
for t in data['tables']:print(t['i'],len(t['rows']),' | '.join(t['rows'][0])[:160])
