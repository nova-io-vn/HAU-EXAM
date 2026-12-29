from phase5_research_client import Client
"""Continue the verified corpus in bounded, checkpointed blocks on production."""
import time
import urllib.request
from phase5_corpus_36_pilot import out,read
from phase5_run_remaining import execute,METHODS
from phase5_reconcile_main import inspect
from switch import change,check,keys

def active(admin):
    return any(r['status'] in ('PENDING','PROCESSING','RUNNING')
               for r in admin.api('admin/ai/jobs?page=0&size=100')['items'])

def runtime_ready():
    initial={24,33,36}
    tasks=[r for r in read(out/'next_tasks.json') if r['structureStatus'] in ('READY','MANUAL_DOCX','CONFIRMED')]
    assert len(tasks)==30
    return all((out/'next_matched_contexts'/f"S{r['source']['source']:02d}_{m}.json").exists()
               for r in tasks for m in METHODS[2:])

def initial_complete():
    folders={'main_gpt_matched':45,'main_gpt_baselines':18,'main_gemini':63}
    for name,expected in folders.items():
        rows=[read(p) for p in (out/name).glob('S*.json')]
        if any((r['status'] in ('REJECTED','CANCELLED') or (r['status']=='FAILED' and r.get('errorCode')!='INVALID_AI_OUTPUT')) for r in rows):
            raise RuntimeError(f'{name} failed before full execution')
        if len(rows)!=expected or any(r['status'] not in ('COMPLETED','FAILED') for r in rows):return False
    return True

def run():
    admin=Client('SYSADMIN')
    deadline=time.monotonic()+1800
    while time.monotonic()<deadline:
        if (out/'STOP_MAIN').exists():return
        if runtime_ready() and initial_complete() and not active(admin):
            cfg=admin.api('admin/ai-settings')
            if (cfg['provider'],cfg['model'],cfg['status'])==('OPENAI','gpt-4.1-mini','WORKING'):
                break
        time.sleep(25)
    else:
        raise RuntimeError('Preparation or initial paired block did not finish')
    # 30 sources × 7 methods × 3 repetitions is the upper bound per model.
    execute('OPENAI',630)
    inspect()
    if (out/'STOP_MAIN').exists():return
    if active(admin):raise RuntimeError('Production queue is not empty')
    with urllib.request.urlopen(urllib.request.Request('https://api.openai.com/v1/models/gpt-4.1-mini',
            headers={'Authorization':'Bearer '+keys()['OPENAI_API_KEY']}),timeout=15) as reply:
        if reply.status!=200:raise RuntimeError('OpenAI credential for restoration is unavailable')
    change('GEMINI')
    try:
        if check()!='WORKING':raise RuntimeError('Gemini not ready')
        execute('GEMINI',630)
    finally:
        if admin.api('admin/ai-settings').get('provider')=='GEMINI' and not active(admin):
            change('OPENAI')
            check()
        inspect()
if __name__=='__main__':run()
