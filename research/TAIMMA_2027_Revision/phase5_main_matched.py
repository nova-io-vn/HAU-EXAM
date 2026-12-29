"""Dispatch matched GPT repetitions from a frozen, verified context manifest."""
import argparse
from datetime import datetime, timezone
import random
from phase5_corpus_36_pilot import Client, out, read, save

def run(max_new):
    a,c=Client('SYSADMIN'),Client('C130124')
    src=out/'matched_context_pilot'
    dst=out/'main_gpt_matched'
    dst.mkdir(exist_ok=True)
    tasks=read(out/'pilot_design.json')
    added=0
    for r in range(1,4):
        for task in tasks:
            paths=sorted(src.glob(f"S{task['source']['source']:02d}_*.json"))
            assert len(paths)==5
            random.Random(f"matched-gpt-v1:{task['source']['source']}:{r}").shuffle(paths)
            for path in paths:
                dest=dst/f'{path.stem}_R{r}.json'
                if dest.exists():continue
                if added>=max_new:return
                pilot=read(path)
                assert pilot['status']=='COMPLETED' and pilot['contextTokens']<=256
                cfg=a.api('admin/ai-settings')
                assert (cfg['provider'],cfg['model'])==('OPENAI','gpt-4.1-mini')
                req=pilot['request']
                rec=dict(source=pilot['source'],sourceSha256=pilot['sourceSha256'],method=pilot['method'],
                         replicate=r,provider='OPENAI',model='gpt-4.1-mini',request=req,
                         contextSha256=pilot['contextSha256'],contextTokens=pilot['contextTokens'],
                         passages=pilot['passages'],modelRevision=pilot['modelRevision'],
                         status='DISPATCHING',submittedAt=datetime.now(timezone.utc).isoformat())
                save(dest,rec)
                try:
                    response=c.api('ai/generate/questions',req)
                except RuntimeError as e:
                    rec.update(status='REJECTED',error=e.args)
                    save(dest,rec)
                    raise
                rec.update(jobId=response['jobId'],status='PENDING')
                save(dest,rec)
                added+=1
                print('Accepted',dest.stem,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--max-new',type=int,default=45)
    run(parser.parse_args().max_new)
