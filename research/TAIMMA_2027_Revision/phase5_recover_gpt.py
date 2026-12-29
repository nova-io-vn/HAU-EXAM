from phase5_corpus_36_pilot import Client,out,read,save
import time
from datetime import datetime, timezone

def main():
    c,a=Client('C130124'),Client('SYSADMIN')
    folder=out/'main_gpt_matched'
    rows=[(p,read(p)) for p in sorted(folder.glob('S*.json'))]
    failed=[(p,r) for p,r in rows if r['status']=='FAILED' and r.get('errorCode')=='PROVIDER_FAILURE' and not r.get('failedAttempts')]
    for offset in range(0,len(failed),3):
        conf=a.api('admin/ai-settings')
        assert (conf['provider'],conf['model'],conf['status'])==('OPENAI','gpt-4.1-mini','WORKING')
        pending=[]
        for p,r in failed[offset:offset+3]:
            previous={k:r.get(k) for k in ('jobId','status','errorCode','submittedAt')}
            r.update(failedAttempts=[previous],status='DISPATCHING',submittedAt=datetime.now(timezone.utc).isoformat())
            save(p,r)
            job=c.api('ai/generate/questions',r['request'])
            r.update(jobId=job['jobId'],status='PENDING',errorCode=None)
            save(p,r)
            pending.append((p,r))
        end=time.monotonic()+160
        while pending and time.monotonic()<end:
            waiting=[]
            for p,r in pending:
                j=c.api('ai/jobs/'+r['jobId'])
                status=j['summary']['status']
                if status in ('PENDING','PROCESSING'):
                    waiting.append((p,r))
                    continue
                r.update(status=status,result=j.get('result'),generationTrace=j.get('generationTrace'),model=j.get('model'),errorCode=j.get('errorCode'))
                save(p,r)
                print(p.stem,status,len(r.get('result') or []),flush=True)
                if status!='COMPLETED' or j.get('model')!='gpt-4.1-mini':
                    raise RuntimeError('Stop and inspect failed recovery')
            pending=waiting
            if pending:time.sleep(10)
        if pending:raise RuntimeError('Stop and inspect pending recovery')
if __name__=='__main__':main()
