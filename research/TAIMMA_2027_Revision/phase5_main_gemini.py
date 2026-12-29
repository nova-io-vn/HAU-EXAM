from phase5_research_client import Client
"""Replay the frozen conditions on Gemini after the production provider is verified."""
from phase5_corpus_36_pilot import out,read,save
from argparse import ArgumentParser
import random

def submit(ids, rounds, first_round=1):
    a,c=Client('SYSADMIN'),Client('C130124')
    dest=out/'main_gemini'
    dest.mkdir(exist_ok=True)
    pilot=out/'matched_context_pilot'
    natural=out/'main_gpt_baselines'
    for rep in range(first_round,rounds+1):
        for source in ids:
            scope=f'S{source:02d}'
            jobs=sorted(pilot.glob(scope+'_*.json'))+sorted(natural.glob(scope+'_*_R1.json'))
            assert len(jobs)==7
            random.Random(f'gemini-v1:{source}:{rep}').shuffle(jobs)
            for p in jobs:
                rec=read(p)
                method=rec.get('method',rec['request']['contextMode'])
                path=dest/f'{scope}_{method}_R{rep}.json'
                if path.exists():continue
                cfg=a.api('admin/ai-settings')
                assert (cfg['provider'],cfg['model'],cfg['status'])==('GEMINI','gemini-3.1-flash-lite','WORKING')
                row=dict(source=source,sourceSha256=rec['sourceSha256'],method=method,replicate=rep,
                         provider='GEMINI',model='gemini-3.1-flash-lite',request=rec['request'],status='DISPATCHING')
                for k in ('contextSha256','contextTokens','passages','modelRevision'):
                    if k in rec:row[k]=rec[k]
                save(path,row)
                job=c.api('ai/generate/questions',row['request'])
                row.update(jobId=job['jobId'],status='PENDING')
                save(path,row)
                print('Accepted',path.stem,flush=True)
if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('sources',type=int,nargs='+')
    parser.add_argument('--rounds',type=int,choices=[1,2,3],default=1)
    args=parser.parse_args()
    submit(args.sources,args.rounds)
