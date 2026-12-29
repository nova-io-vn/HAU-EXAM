from phase5_research_client import Client
from phase5_corpus_36_pilot import out,read,save
from phase5_main_gemini import submit
from switch import change,check,keys
import time,urllib.request

def run():
    a,c=Client('SYSADMIN'),Client('C130124')
    def active():
        return any(j['status'] in ('PENDING','PROCESSING','RUNNING') for j in a.api('admin/ai/jobs?page=0&size=100')['items'])
    initial=a.api('admin/ai-settings')
    current=(initial['provider'],initial['model'],initial['status'])
    assert current in (('OPENAI','gpt-4.1-mini','WORKING'),('GEMINI','gemini-3.1-flash-lite','WORKING'))
    if initial['provider']=='OPENAI': assert not active()
    replacement=keys()['OPENAI_API_KEY']
    with urllib.request.urlopen(urllib.request.Request('https://api.openai.com/v1/models/gpt-4.1-mini',headers={'Authorization':'Bearer '+replacement}),timeout=15) as r:
        assert r.status==200
    if initial['provider']=='OPENAI':change('GEMINI')
    try:
        assert check()=='WORKING'
        for rep in range(1,4):
            for source in (24,33,36):
                submit([source],rep,rep)
                paths=list((out/'main_gemini').glob(f'S{source:02d}_*_R{rep}.json'))
                assert len(paths)==7
                deadline=time.monotonic()+260
                while True:
                    pending=0
                    failed=0
                    for path in paths:
                        r=read(path)
                        if r['status'] in ('PENDING','PROCESSING'):
                            j=c.api('ai/jobs/'+r['jobId'])
                            state=j['summary']['status']
                            if state in ('PENDING','PROCESSING'):
                                pending+=1
                                continue
                            r.update(status=state,result=j.get('result'),generationTrace=j.get('generationTrace'),model=j.get('model'),errorCode=j.get('errorCode'))
                            save(path,r)
                            print(path.stem,state,len(r.get('result') or []),flush=True)
                        if not (r['status']=='COMPLETED' or (r['status']=='FAILED' and r.get('errorCode')=='INVALID_AI_OUTPUT')) or r.get('model')!='gemini-3.1-flash-lite':failed+=1
                    if not pending:
                        if failed:raise RuntimeError('Gemini provider or output failure in paired block')
                        break
                    if time.monotonic()>=deadline:raise RuntimeError('Gemini work remains pending')
                    time.sleep(12)
    finally:
        if a.api('admin/ai-settings').get('provider')=='GEMINI' and not active():
            change('OPENAI')
            check()
        else:
            print('Restoration deferred due to active jobs or changed settings',flush=True)
if __name__=='__main__':run()
