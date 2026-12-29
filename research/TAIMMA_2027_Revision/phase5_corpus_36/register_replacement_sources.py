"""Register three readable PTIT textbooks that replace the three unusable corpus slots."""
from datetime import datetime, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from phase5_corpus_36_pilot import ROOT, out, read, save, textbooks
from phase5_research_client import Client


PICKS = (
    (9219292, 37, 'RAG379-VLSI', 'Thiết kế hệ thống VLSI', 'VLSI'),
    (3797010, 38, 'RAG379-QTNL', 'Quản trị nhân lực', 'HR'),
    (1494622, 39, 'RAG379-KDQT', 'Quản trị kinh doanh quốc tế', 'INTERNATIONAL_BUSINESS'),
)


def save_manifest(manifest):
    manifest['updatedAt'] = datetime.now(timezone.utc).isoformat()
    save(out / 'replacement_sources.json', manifest)


def main():
    a = Client('A130124')
    subjects = {x['code']: x for x in a.api('subjects')}
    base = subjects.get('PTIT379-T01')
    if not base:
        raise RuntimeError('Cannot find the established PTIT subject assignment')
    lecturer = next((x['userId'] for x in a.api(f"subjects/{base['id']}/lecturers")
                     if x.get('lecturerCode') == 'C130124'), None)
    if not lecturer:
        raise RuntimeError('C130124 is not assigned to the established PTIT subject')

    manifest = {
        'purpose': 'Replace three unusable source slots without mutating completed or running cells',
        'replacementForExcludedSources': [2, 7, 19],
        'selectedSourceIds': [37, 38, 39],
        'excludedCandidate': 'Quản trị marketing - 2017.pdf; two marketing textbooks already occur in the corpus',
        'sources': [],
    }
    save_manifest(manifest)
    files = {p.stat().st_size: p for p in (ROOT / 'demo' / 'Giao-Trinh-PTIT').glob('*.pdf')}

    for size, source_id, code, name, field in PICKS:
        pdf = files.get(size)
        if pdf is None:
            raise RuntimeError(f'Missing selected PDF with expected byte size {size}')
        subject = subjects.get(code)
        if not subject:
            subject = a.api('subjects', dict(
                code=code, name=name, managingFacultyId='CNTT',
                participatingFacultyIds=['CNTT']))
            subjects[code] = subject
        assigned = a.api(f"subjects/{subject['id']}/lecturers")
        if not any(x.get('userId') == lecturer for x in assigned):
            a.api(f"subjects/{subject['id']}/lecturers", dict(userId=lecturer))

        record = {
            'source': source_id,
            'filename': pdf.name,
            'sha256': __import__('hashlib').sha256(pdf.read_bytes()).hexdigest(),
            'bytes': pdf.stat().st_size,
            'subjectCode': code,
            'subjectId': subject['id'],
            'field': field,
            'status': 'SUBJECT_READY',
        }
        manifest['sources'] = [x for x in manifest['sources'] if x['source'] != source_id]
        manifest['sources'].append(record)
        save_manifest(manifest)
        print('SUBJECT_READY', source_id, code, flush=True)

        try:
            draft = textbooks(a, subject['id'], pdf)
            record.update(structureId=draft.get('id'), structureStatus=draft.get('status'),
                          chapterCount=draft.get('chapterCount'), topicCount=draft.get('topicCount'))
            record['structureKeys'] = sorted(draft.keys())
            record['status'] = 'UPLOADED'
        except Exception as error:
            record.update(status='UPLOAD_FAILED', errorType=type(error).__name__,
                          error=str(error)[:300])
        save_manifest(manifest)
        print('TEXTBOOK', source_id, record['status'], record.get('structureStatus'), flush=True)


if __name__ == '__main__':
    main()
