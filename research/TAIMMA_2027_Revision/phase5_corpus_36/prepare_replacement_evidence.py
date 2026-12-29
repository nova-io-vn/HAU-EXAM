"""Register the three complete PTIT replacements without touching the active run."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from phase5_corpus_36_pilot import ROOT, out, save, textbooks
from prod import Client


PDF_ROOT = ROOT / 'demo' / 'Giao-Trinh-PTIT'
PICKS = [
    {
        'sourceId': 37,
        'size': 9219292,
        'subjectCode': 'RAG379-VLSI',
        'subjectName': 'Thiết kế hệ thống VLSI',
        'field': 'VLSI design',
        'sourceFamily': 'semiconductor_design',
        'chapterCode': 'R37-C01',
        'chapterName': 'Giới thiệu về hệ thống VLSI',
        'chapterOrdinal': 1,
        'topicCode': 'R37-T01',
        'topic': 'Chu trình thiết kế VLSI',
        'page': 14,
        'replacementFor': 2,
    },
    {
        'sourceId': 38,
        'size': 3797010,
        'subjectCode': 'RAG379-QTNL',
        'subjectName': 'Quản trị nhân lực',
        'field': 'Human resource management',
        'sourceFamily': 'human_resources',
        'chapterCode': 'R38-C03',
        'chapterName': 'Hoạch định nguồn nhân lực',
        'chapterOrdinal': 3,
        'topicCode': 'R38-T03-02',
        'topic': 'Quá trình kế hoạch hóa nguồn nhân lực',
        'page': 50,
        'replacementFor': 7,
    },
    {
        'sourceId': 40,
        'size': 4916882,
        'subjectCode': 'RAG379-MKT',
        'subjectName': 'Quản trị marketing',
        'field': 'Marketing management',
        'sourceFamily': 'marketing_management',
        'chapterCode': 'R40-C03',
        'chapterName': 'Hoạch định chiến lược marketing và marketing hỗn hợp',
        'chapterOrdinal': 3,
        'topicCode': 'R40-T03-02',
        'topic': 'Phương thức marketing phân biệt',
        'page': 101,
        'replacementFor': 19,
    },
]
EXCLUDED = {
    'size': 1494622,
    'reason': (
        'The 41-page PDF contains body text through Chapter 2 (printed page 35), '
        'while its contents list later chapters at printed pages beyond 100. '
        'It is not a complete replacement source for this experiment.'
    ),
}


def ensure_subject(admin, subjects, item):
    subject = subjects.get(item['subjectCode'])
    if subject is None:
        subject = admin.api('subjects', dict(
            code=item['subjectCode'], name=item['subjectName'],
            managingFacultyId='CNTT', participatingFacultyIds=['CNTT']))
        subjects[item['subjectCode']] = subject
    return subject


def ensure_chapter(admin, subject_id, item):
    path = f"chapters?subjectId={subject_id}"
    current = admin.api(path)
    chapter = next((row for row in current if
                    row.get('code') == item['chapterCode'] or
                    row.get('name', '').casefold() == item['chapterName'].casefold()), None)
    if chapter is None:
        chapter = admin.api('chapters', dict(
            subjectId=subject_id, code=item['chapterCode'],
            name=item['chapterName'], ordinal=item['chapterOrdinal']))
    return chapter


def ensure_topic(admin, chapter_id, item):
    path = f"topics?chapterId={chapter_id}"
    current = admin.api(path)
    topic = next((row for row in current if
                  row.get('code') == item['topicCode'] or
                  row.get('name', '').casefold() == item['topic'].casefold()), None)
    if topic is None:
        topic = admin.api('topics', dict(
            chapterId=chapter_id, code=item['topicCode'], name=item['topic']))
    return topic


def main():
    admin = Client('A130124')
    lecturer_client = Client('C130124')
    existing_docs = lecturer_client.api('documents?page=0&size=100')['items']
    docs_by_hash = {row.get('checksum'): row for row in existing_docs}
    subjects = {row['code']: row for row in admin.api('subjects')}
    ptit_subject = subjects['PTIT379-T01']
    lecturer = next(row for row in admin.api(f"subjects/{ptit_subject['id']}/lecturers")
                    if row.get('lecturerCode') == 'C130124')

    manifest = {
        'purpose': 'Three complete replacement sources for excluded corpus slots 2, 7, and 19',
        'selectedSourceIds': [37, 38, 40],
        'replacedExcludedSourceIds': [2, 7, 19],
        'activeMainRunWasNotModified': True,
        'fourthCandidateExcluded': EXCLUDED,
        'sources': [],
    }
    tasks = []

    for item in PICKS:
        pdf = next(path for path in PDF_ROOT.glob('*.pdf')
                   if path.stat().st_size == item['size'])
        digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
        doc = docs_by_hash.get(digest)
        if doc is None:
            raise RuntimeError(f'Exact production PDF is not present for source {item["sourceId"]}')
        if doc.get('size') != pdf.stat().st_size:
            raise RuntimeError(f'Production byte size mismatch for source {item["sourceId"]}')

        subject = ensure_subject(admin, subjects, item)
        lecturer_path = f"subjects/{subject['id']}/lecturers"
        assignments = admin.api(lecturer_path)
        if not any(row.get('userId') == lecturer['userId'] for row in assignments):
            admin.api(lecturer_path, dict(userId=lecturer['userId']))

        draft = textbooks(admin, subject['id'], pdf)
        chapter = ensure_chapter(admin, subject['id'], item)
        topic = ensure_topic(admin, chapter['id'], item)

        source = dict(
            source=item['sourceId'], filename=pdf.name, localFilename=pdf.name,
            relativePath=str(pdf.relative_to(ROOT)).replace('\\', '/'),
            sha256=digest, documentId=doc['id'], size=pdf.stat().st_size,
            originalName=doc.get('originalName'), contentType=doc.get('contentType'),
        )
        task = dict(
            source=source,
            scope=dict(subjectId=subject['id'], chapterId=chapter['id'], topicId=topic['id']),
            subjectCode=item['subjectCode'], topic=item['topic'],
            physicalPageReference=item['page'], sourceFamily=item['sourceFamily'],
            structureStatus=draft['status'], structureId=draft['id'],
            chapterName=chapter['name'], chapterCode=chapter['code'],
            topicCode=topic['code'], replacementForExcludedSource=item['replacementFor'],
        )
        tasks.append(task)
        record = dict(task)
        manifest['sources'].append(record)
        print('READY', item['sourceId'], item['subjectCode'],
              'doc=', doc['id'], 'structure=', draft['status'],
              'chapter=', chapter['id'], 'topic=', topic['id'], flush=True)

    save(out / 'replacement_sources.json', manifest)
    save(out / 'replacement_tasks_pending.json', tasks)
    print('SAVED', len(tasks), 'tasks; no generation requests submitted', flush=True)


if __name__ == '__main__':
    main()
