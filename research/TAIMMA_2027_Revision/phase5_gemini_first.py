"""Run all remaining Gemini cells, then the GPT cells, without mixing providers."""
import time
from datetime import datetime, timezone
from phase5_research_client import Client
from phase5_corpus_36_pilot import out,read,save
from phase5_run_remaining import execute,prepare_run,MODELS
from phase5_reconcile_main import inspect
from phase5_finish_production import active, runtime_ready, initial_complete
from switch import change,check,keys
import urllib.request

def progress(stage,**details):
    record=dict(stage=stage,providerOrder=['GEMINI','OPENAI'],updatedAt=datetime.now(timezone.utc).isoformat(),**details)
    save(out/'automation_status.json',record)
    print(stage,details,flush=True)

def ledger(provider):
    phases={
        'GEMINI':('main_gemini','remaining_gemini'),
        'OPENAI':('main_gpt_baselines','main_gpt_matched','remaining_openai'),
    }
    rows=[read(path) for phase in phases[provider] for path in sorted((out/phase).glob('S*.json'))]
    expected=read(out/'gpt_budget_projection.json')['openAiJobs']
    allowed={'COMPLETED','EMPTY_RETRIEVAL'}
    failed=[r for r in rows if r['status'] not in allowed and not
            (r['status']=='FAILED' and r.get('errorCode')=='INVALID_AI_OUTPUT')]
    mismatched=[r for r in rows if r['status']=='COMPLETED' and
                (r.get('generationTrace') or {}).get('model')!=MODELS[provider]]
    if failed or mismatched:
        raise RuntimeError(f'{provider}: {len(failed)} unresolved cells, {len(mismatched)} model mismatches')
    return rows,expected

def credentials():
    specs={
        'OPENAI':('https://api.openai.com/v1/models/gpt-4.1-mini','Authorization','Bearer '),
        'GEMINI':('https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite','x-goog-api-key',''),
    }
    configured=keys()
    for provider,(endpoint,header,prefix) in specs.items():
        request=urllib.request.Request(endpoint,headers={header:prefix+configured[provider+'_API_KEY']})
        with urllib.request.urlopen(request,timeout=20) as response:
            if response.status!=200:raise RuntimeError(f'{provider} credential unavailable')

def run():
    admin=Client('SYSADMIN')
    progress('PREFLIGHT')
    if not runtime_ready() or not initial_complete():
        raise RuntimeError('The fixed corpus or initial comparison block is incomplete')
    for provider in MODELS:
        ledger(provider)
        prepare_run(provider)
    credentials()
    for provider in ('GEMINI','OPENAI'):
        if (out/'STOP_MAIN').exists():
            progress('PAUSED')
            return
        rows,expected=ledger(provider)
        if len(rows)==expected:
            progress(provider+'_COMPLETE',cells=len(rows),returned=sum(len(r.get('result') or []) for r in rows))
            continue
        deadline=time.monotonic()+600
        while active(admin):
            if time.monotonic()>=deadline:
                raise RuntimeError('Production queue did not drain before provider change')
            if (out/'STOP_MAIN').exists():
                progress('PAUSED')
                return
            time.sleep(15)

        change(provider)
        if check()!='WORKING':raise RuntimeError(f'{provider} connection not ready')
        current=admin.api('admin/ai-settings')
        if (current.get('provider'),current.get('model'))!=(provider,MODELS[provider]):
            raise RuntimeError('Unexpected production model for this phase')
        progress(provider+'_RUNNING',cellsAlreadyRecorded=len(rows),targetCells=expected)
        execute(provider,expected-len(rows))
        inspect()
        rows,expected=ledger(provider)
        if (out/'STOP_MAIN').exists():
            progress('PAUSED',provider=provider,cells=len(rows))
            return
        if len(rows)!=expected or active(admin):
            raise RuntimeError(f'{provider} was not fully reconciled before model switch')
        progress(provider+'_COMPLETE',cells=len(rows),returned=sum(len(r.get('result') or []) for r in rows))
    results=inspect()
    returned=sum(len(r.get('result') or []) for provider in MODELS for r in ledger(provider)[0])
    progress('COMPLETE',returned=returned,minimumMet=returned>4000)

if __name__=='__main__':
    try:run()
    except Exception as e:
        progress('STOPPED',reason=str(e))
        raise
