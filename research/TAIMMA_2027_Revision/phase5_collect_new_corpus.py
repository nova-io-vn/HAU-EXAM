from phase5_corpus_36_pilot import Client,out,read,save
from collections import Counter
import time
c=Client('C130124')
folders=[out/'main_gpt_baselines',out/'matched_context_pilot',out/'main_gpt_matched',out/'main_gemini']
deadline=time.monotonic()+390
while True:
    changed=0
    for folder in folders:
        for path in sorted(folder.glob('S*.json')):
            row=read(path)
            if not row.get('jobId') or row['status'] not in ('PENDING','PROCESSING'):continue
            j=c.api('ai/jobs/'+row['jobId'])
            state=j['summary']['status']
            if state in ('PENDING','PROCESSING'): continue
            result=j.get('result')
            row.update(status=state,result=result,generationTrace=j.get('generationTrace'),model=j.get('model'),errorCode=j.get('errorCode'))
            save(path,row)
            print(folder.name,path.stem,state,len(result or []),flush=True)
            changed+=1
    report={}
    for folder in folders:
        rows=[read(p) for p in sorted(folder.glob('S*.json'))]
        report[folder.name]=dict(statuses=Counter(r['status'] for r in rows),jobs=sum(bool(r.get('jobId')) for r in rows),
                                 requested=sum(r['request']['count'] for r in rows if r.get('jobId')),
                                 returned=sum(len(r.get('result') or []) for r in rows),
                                 methods=Counter(r['method'] for r in rows if r.get('method') and r['status']=='COMPLETED'))
    save(out/'execution_status.json',report)
    if sum(d['statuses'].get('COMPLETED',0)+d['statuses'].get('FAILED',0)+d['statuses'].get('EMPTY_RETRIEVAL',0) for d in report.values())==sum(len(list(folder.glob('S*.json'))) for folder in folders) or time.monotonic()>deadline:
        print(report,flush=True);break
    time.sleep(18 if changed else 25)
