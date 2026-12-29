"""Run three repetitions of the two natural-context baselines on verified tasks."""
from phase5_corpus_36_pilot import Client, out, read, save
from datetime import datetime, timezone
import random,sys

dest=out/'main_gpt_baselines'
dest.mkdir(exist_ok=True)
a,c=Client('SYSADMIN'),Client('C130124')
tasks=read(out/(sys.argv[1] if len(sys.argv)>1 else 'pilot_design.json'))
for round_id in range(1,4):
    for row in tasks:
        if row.get('structureStatus') not in ('READY','CONFIRMED'):continue
        source=row['source']
        modes=['NO_CONTEXT','FULL_DOCUMENT']
        random.Random(f"natural-gpt-v1:{source['source']}:{round_id}").shuffle(modes)
        for mode in modes:
            path=dest/f"S{source['source']:02d}_{mode}_R{round_id}.json"
            if path.exists():continue
            cfg=a.api('admin/ai-settings')
            assert (cfg['provider'],cfg['model'])==('OPENAI','gpt-4.1-mini')
            prompt='Soạn ba câu hỏi trắc nghiệm về '+row['topic']+'. Mỗi câu có bốn phương án, một đáp án đúng và giải thích. Kiểm tra khả năng hiểu và vận dụng ở mức trung bình.'
            req=dict(**row['scope'],count=3,difficulty='MEDIUM',language='VI',includeImages=False,imageMode='NONE',contextMode=mode,description=prompt)
            if mode=='FULL_DOCUMENT':req['documentId']=source['documentId']
            ev=dict(source=source['source'],sourceSha256=source['sha256'],replicate=round_id,provider='OPENAI',model='gpt-4.1-mini',request=req,status='DISPATCHING',submittedAt=datetime.now(timezone.utc).isoformat())
            save(path,ev)
            response=c.api('ai/generate/questions',req)
            ev.update(jobId=response['jobId'],status='PENDING')
            save(path,ev)
            print('Accepted',source['source'],mode,round_id,flush=True)
