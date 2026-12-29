from collections import Counter
from hashlib import sha256
from html import unescape
from pathlib import Path
import json
import random
import re
import sys

root = Path.cwd()
base = root / 'research/TAIMMA_2027_Revision/phase5_corpus_36'
sys.path.insert(0, str(base))
from resume_with_new_gemini_key import ledger, achieved, MODELS
from phase5_run_remaining import METHODS

read = lambda name: json.loads((base/name).read_text(encoding='utf-8'))
sources = {t['source']['source']: t for t in read('pilot_design.json')
           + [t for t in read('next_tasks.json') if t['structureStatus'] in ('READY','MANUAL_DOCX','CONFIRMED')]
           + read('replacement_tasks_pending.json')}
assert len(sources) == 36
method_set = (*METHODS, 'EVIDENCE_PROMPT')
expected = {(source, method, rep) for source in sources for method in method_set for rep in range(1,4)}

def clean(s):
    s = re.sub(r'(?i)<(?:br\s*/?|/p|/li|/div)>', '\n', str(s))
    s = re.sub(r'(?i)</?(?:p|div|span|li|ol|ul|b|i|strong|em|sub|sup)(?:\s+[^<>]*)?>', '', s)
    return unescape(s).replace('\u00a0', ' ').strip()

position_dependent = re.compile(
    r'(?i)(?:tất cả|cả hai|cả ba|không (?:có )?(?:đáp án|phương án) nào|all|both|none)'
    r'.{0,35}(?:trên|dưới|above|below|phương án|đáp án|lựa chọn)'
    r'|(?:phương án|đáp án|lựa chọn)\s+[abcd]\b'
    r'|\b[ABCD]\s*(?:và|hoặc|\+|,|and|or)\s*[ABCD]\b'
)
labels = 'ABCD'
jobs = []
for provider, model in MODELS.items():
    rows = ledger(provider)
    assert set(rows) == expected
    for key, (path, attempts) in sorted(rows.items()):
        selected = next((j for j in attempts if achieved(j) == 3), None)
        assert selected is not None, key
        assert selected['request'] == attempts[0]['request'], key
        assert (selected.get('actualModel') or (selected.get('generationTrace') or {}).get('model')) == model, key
        assert len(selected['result']) == 3
        for index, question in enumerate(selected['result'],1):
            opts = {str(o['label']).upper():clean(o['content']) for o in question['options']}
            assert len(opts) == len(question['options']) and all(opts.values()), key
            stem = clean(question.get('question') or question.get('content') or '')
            assert stem
            source, method, replicate = key
            jobs.append(dict(
                provider=provider, model=model, method=method, replicate=replicate, source=source,
                index=index, originalJobId=attempts[0]['jobId'], selectedJobId=selected['jobId'],
                attempt=attempts.index(selected)+1, stem=stem, options=opts,
                correctAnswer=question.get('correctAnswer'),
                nonstandardOptions=sorted(opts) != list(labels),
                positionDependent=any(position_dependent.search(v) for v in [stem,*opts.values()]),
                originalRecord=path.relative_to(base).as_posix(),
            ))
assert len(jobs) == 5184
rng = random.Random('hau379-blind-id-v1')
rng.shuffle(jobs)
for index, row in enumerate(jobs,1):
    row['code'] = f'CH-{index:05d}'

source_rows=[]
for index, (sid,t) in enumerate(sorted(sources.items()),1):
    ref=f'HL{index:02d}'
    reference=t['source'].get('filename') or t['source']['localFilename']
    page=t.get('physicalPageReference')
    # The page anchors the task topic. It does not identify a passage used by a model.
    loc=f'Trang PDF tham chiếu {page}' if page and reference.lower().endswith('.pdf') else 'Tra theo chủ đề'
    source_rows.append([ref,reference,t['topic'],loc])
    sources[sid]['blindRef']=ref

public_dir=base/'Phieu_cham_giang_vien'
private_dir=base/'Doi_chieu_phieu_cham_noi_bo'
private_dir.mkdir(exist_ok=True)
scratch=Path(sys.argv[1])
for reviewer in range(1,4):
    sheet_rng=random.Random(f'hau379-review-order-and-options-v1:{reviewer}')
    order=jobs.copy()
    sheet_rng.shuffle(order)
    visible=[]
    for row in order:
        perms=list(row['options'])
        display_labels=list(row['options']) if row['nonstandardOptions'] else list(labels)
        if not row['positionDependent'] and not row['nonstandardOptions']:
            sheet_rng.shuffle(perms)
        row[f'GV{reviewer}'] = dict(zip(display_labels,perms))
        display=row['stem']+'\n'+'\n'.join(f'{a}. {row["options"][old]}' for a,old in zip(display_labels,perms))
        visible.append([row['code'],sources[row['source']]['blindRef'],display])
    (scratch/f'gv{reviewer}.json').write_text(json.dumps(visible,ensure_ascii=False),encoding='utf8')

(scratch/'sources.json').write_text(json.dumps(source_rows,ensure_ascii=False),encoding='utf8')
private_rows=[{k:v for k,v in row.items() if k not in ('options','stem')} for row in jobs]
snapshot=json.dumps(private_rows,ensure_ascii=False,indent=2)
(private_dir/'anh_xa_phieu_cham_v1.json').write_text(snapshot,encoding='utf8')
manifest={
 'version':'HAU379-5184-v1',
 'sampleSelection':'First completed attempt with three returned items per cell, by attempt chronology.',
 'positionDependentKeptOriginal':sum(row['positionDependent'] for row in jobs),
 'nonstandardOptionsKeptOriginal':sum(row['nonstandardOptions'] for row in jobs),
 'rows':len(jobs),
 'byModel':dict(Counter(row['model'] for row in jobs)),
 'mappingSha256Utf8':sha256(snapshot.encode('utf8')).hexdigest(),
}
(private_dir/'snapshot_phieu_cham_v1.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
print(manifest)
