from pathlib import Path
import json
import re
import sys
from zipfile import ZipFile
import xml.etree.ElementTree as ET

ns = {'x':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
root = Path('research/TAIMMA_2027_Revision/phase5_corpus_36')
scratch = Path(sys.argv[1])
orders=[]
reviewers=tuple(map(int,sys.argv[2:])) or (1,2,3)
for reviewer in reviewers:
    path=root/'Phieu_cham_giang_vien'/f'Phieu_cham_GV{reviewer}.xlsx'
    expected=json.loads((scratch/f'gv{reviewer}.json').read_text(encoding='utf8'))
    with ZipFile(path) as z:
        assert z.testzip() is None
        xml=lambda name: ET.fromstring(z.read(name))
        ws=xml('xl/workbook.xml')
        assert [node.get('name') for node in ws.findall('x:sheets/x:sheet',ns)]==['Bắt đầu','Phiếu chấm','Học liệu']
        strings=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            strings=[''.join(t.text or '' for t in it.findall('.//x:t', ns)) for it in xml('xl/sharedStrings.xml')]
        def value(c):
            val=c.find('x:v',ns)
            if c.get('t')=='s': return strings[int(val.text)]
            if c.get('t')=='inlineStr': return ''.join(t.text or '' for t in c.findall('.//x:t',ns))
            return val.text if val is not None else None
        for i in range(1,4):
            sheet=xml(f'xl/worksheets/sheet{i}.xml')
            assert not any(c.get('t')=='e' for c in sheet.findall('.//x:c',ns))
        sheet=xml('xl/worksheets/sheet2.xml')
        rows=sheet.findall('x:sheetData/x:row',ns)
        ids=[]
        for position, row in enumerate(rows[1:],2):
            cells={re.match(r'[A-Z]+',c.get('r')).group(0):value(c) for c in row.findall('x:c',ns)}
            ref=expected[position-2]
            assert [cells.get('A'),cells.get('B')]==ref[:2], (reviewer,position)
            assert cells.get('C') in (ref[2], "'" + ref[2]), (reviewer,position,'question')
            assert not any(v for k,v in cells.items() if k not in ('A','B','C')), (reviewer,position,'unexpected input')
            assert not row.findall('.//x:f', ns)
            ids.append(cells['A'])
        assert len(ids)==len(set(ids))==5184
        pane=sheet.find('.//x:pane',ns)
        assert pane is not None and pane.get('state')=='frozen'
        assert len(sheet.findall('.//x:dataValidation',ns))==8
        assert not any('correctAnswer' in s or 'gemini-3.1-flash-lite' in s or 'gpt-4.1-mini' in s for s in strings)
        orders.append(ids)
        print(f'GV{reviewer}: {len(ids)} items, 8 validation rules, frozen panes, empty scoring fields, {path.stat().st_size:,} bytes')
assert all(set(ids)==set(orders[0]) for ids in orders)
assert len({tuple(ids) for ids in orders})==len(reviewers)
