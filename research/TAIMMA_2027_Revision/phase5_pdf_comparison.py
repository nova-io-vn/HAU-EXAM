from collections import Counter
from datetime import datetime, timezone
import json
import random
import time
from prod import Client, R

source_dir = R / 'original_pdf_receipts'
output_dir = R / 'phase5_pdf_comparison'
output_dir.mkdir(exist_ok=True)
modes = ('NO_CONTEXT', 'BM25_RAG', 'COVERAGE_RAG')
model = ('OPENAI', 'gpt-4.1-mini')

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def save(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf8')
    tmp.replace(path)

def run(task_ids):
    lecturer, admin = Client('C130124'), Client('SYSADMIN')
    tasks = {t['id']: t for t in read(R / 'tasks.json')}
    stop_submitting = False
    for task_id in task_ids:
        pdf = read(source_dir / (task_id + '.json'))
        scope = read(R / ('PTIT379-' + task_id + '.json'))
        topic = tasks[task_id]['topic']
        order = list(modes)
        random.Random('phase5-pdf-v1:' + task_id).shuffle(order)
        for mode in order:
            path = output_dir / (task_id + '_' + mode + '.json')
            past = read(path) if path.exists() else {}
            if past and past['status'] != 'BLOCKED_QUOTA':
                continue
            cfg = admin.api('admin/ai-settings')
            if (cfg['provider'], cfg['model']) != model:
                raise RuntimeError('Unexpected production model')
            body = dict(**scope, count=3, difficulty='MEDIUM', language='VI',
                        includeImages=False, imageMode='NONE', contextMode=mode,
                        description=f'Soạn ba câu hỏi trắc nghiệm về {topic}. Mỗi câu có bốn phương án, một đáp án đúng và giải thích. Kiểm tra khả năng hiểu và vận dụng ở mức trung bình.',
                        retrievalQuery=topic, chunkSize=500, chunkOverlap=80, retrievalTopK=2)
            if mode != 'NO_CONTEXT':
                body['documentId'] = pdf['documentId']
            record = dict(task=task_id, pdfSha256=pdf['sha256'], request=body, status='DISPATCHING',
                          provider=model[0], model=model[1], submittedAt=datetime.now(timezone.utc).isoformat())
            save(path, record)
            try:
                created = lecturer.api('ai/generate/questions', body)
            except RuntimeError as error:
                if error.args == ((429, 'AI_USAGE_LIMIT_EXCEEDED'),):
                    record.update(status='BLOCKED_QUOTA')
                    save(path, record)
                    stop_submitting = True
                    print('Quota reached', task_id, mode, flush=True)
                    break
                raise
            record.update(jobId=created['jobId'], status='PENDING')
            save(path, record)
            print('Accepted', task_id, mode, flush=True)
        if stop_submitting:
            break

    pending = [(p, read(p)) for p in output_dir.glob('T*.json')]
    pending = [(p, r) for p, r in pending if r.get('jobId') and r['status'] in ('PENDING','PROCESSING')]
    deadline = time.monotonic() + 300
    while pending and time.monotonic() < deadline:
        remainder = []
        for path, row in pending:
            job = lecturer.api('ai/jobs/' + row['jobId'])
            status = job['summary']['status']
            row['status'] = status
            if status in ('PENDING','PROCESSING'):
                remainder.append((path, row))
            else:
                row.update(result=job.get('result'), generationTrace=job.get('generationTrace'),
                           errorCode=job.get('errorCode'), completedAt=job['summary'].get('completedAt'))
                print(row['task'], row['request']['contextMode'], status, len(row['result'] or []), flush=True)
            save(path, row)
        pending = remainder
        if pending:
            time.sleep(12)

if __name__ == '__main__':
    import sys
    run(sys.argv[1:])
