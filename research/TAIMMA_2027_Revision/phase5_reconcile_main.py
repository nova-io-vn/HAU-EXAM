"""Verify and summarize paired experimental runs without counting retries twice."""
from collections import Counter
import hashlib
from phase5_corpus_36_pilot import out, read, save

def inspect():
    dirs=('main_gpt_baselines','main_gpt_matched','main_gemini','remaining_openai','remaining_gemini')
    aggregate={}
    ids=set()
    for name in dirs:
        rows=[read(p) for p in sorted((out/name).glob('S*.json'))]
        done=[r for r in rows if r['status']=='COMPLETED']
        for r in rows:
            if r.get('jobId'):
                assert r['jobId'] not in ids
                ids.add(r['jobId'])
        wrong=[r.get('jobId') for r in done if (r.get('generationTrace') or {}).get('model')!=r['model']]
        questions=[q for r in done if r.get('jobId') not in wrong for q in (r.get('result') or [])]
        aggregate[name]=dict(cells=len(rows),status=Counter(r['status'] for r in rows),
          requested=sum(r['request']['count'] for r in rows),
          returned=len(questions),providerMismatch=wrong,
          recoveredCells=sum(bool(r.get('failedAttempts')) for r in done),
          byMethod=dict(Counter(r.get('method',r['request']['contextMode']) for r in done)),
          repetitions=sorted(set(r['replicate'] for r in done)))
    save(out/'main_reconciled_status.json',aggregate)
    print(aggregate)

if __name__=='__main__':inspect()
