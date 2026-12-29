from phase5_research_client import Client
"""Queue and collect the remaining pre-specified cells, keeping one model active at a time."""
from argparse import ArgumentParser
from datetime import datetime,timezone
import hashlib,random,time
from phase5_corpus_36_pilot import out,read,save

METHODS=('NO_CONTEXT','FULL_DOCUMENT','hashed_cosine','bm25_vi','aspect','bge_m3','hybrid_rrf60')
MODELS={'OPENAI':'gpt-4.1-mini','GEMINI':'gemini-3.1-flash-lite'}
TERMINAL={'COMPLETED','FAILED','CANCELLED'}

def prepare_run(provider, *, final_design=False):
    model=MODELS[provider]
    tasks=read(out/'pilot_design.json')+[r for r in read(out/'next_tasks.json') if r['structureStatus'] in ('READY','MANUAL_DOCX','CONFIRMED')]
    forecast=read(out/'gpt_budget_projection.json')
    assert forecast['tasks']==len(tasks) and forecast['usdAllowance']<40
    replacement_ids = set()
    if final_design:
        replacements = read(out/'replacement_tasks_pending.json')
        replacement_ids = {task['source']['source'] for task in replacements}
        tasks += replacements
        assert len(tasks) == len({task['source']['source'] for task in tasks}) == 36
    already=dict()
    dirs=['main_gpt_baselines','main_gpt_matched'] if provider=='OPENAI' else ['main_gemini']
    for d in dirs+['remaining_'+provider.lower()]:
        folder=out/d
        folder.mkdir(exist_ok=True)
        for p in folder.glob('S*.json'):
            row=read(p)
            method=row.get('method',row['request']['contextMode'])
            key=(row['source'],row['replicate'],method)
            assert key not in already,key
            already[key]=p
    blocks=[]
    for rep in range(1,4):
        for task in sorted(tasks,key=lambda d:d['source']['source']):
            source=task['source']
            sid=source['source']
            methods=list(METHODS)
            if final_design and sid in replacement_ids:
                methods.append('EVIDENCE_PROMPT')
            random.Random(f'new-corpus-main-v1:{rep}:{sid}').shuffle(methods)
            if final_design and sid not in replacement_ids:
                methods.append('EVIDENCE_PROMPT')
            prepared=out/('matched_context_pilot' if sid in (24,33,36) else 'next_matched_contexts')
            block=[]
            for method in methods:
                seen=already.get((sid,rep,method))
                if seen:continue
                path=out/('remaining_'+provider.lower())/f'S{sid:02d}_{method}_R{rep}.json'
                req=dict(**task['scope'],count=3,difficulty='MEDIUM',language='VI',includeImages=False,imageMode='NONE',
                         contextMode='NO_CONTEXT',description='Soạn ba câu hỏi trắc nghiệm về '+task['topic']+'. Mỗi câu có bốn phương án, một đáp án đúng và giải thích. Kiểm tra khả năng hiểu và vận dụng ở mức trung bình.')
                row=dict(source=sid,sourceSha256=source['sha256'],method=method,replicate=rep,model=model,provider=provider,request=req)
                if method=='FULL_DOCUMENT':
                    req.update(contextMode='FULL_DOCUMENT',documentId=source['documentId'])
                elif method!='NO_CONTEXT':
                    context_method = 'aspect' if method == 'EVIDENCE_PROMPT' else method
                    match=read(prepared/f'S{sid:02d}_{context_method}.json')
                    assert match['sourceSha256']==source['sha256'] and match.get('contextTokens',257)<=256
                    for key in ('contextTokens','contextSha256','passages','modelRevision'):row[key]=match[key]
                    if not match['context']:
                        row.update(status='EMPTY_RETRIEVAL')
                        save(path,row)
                        continue
                    req.update(documentId=source['documentId'],additionalRequirements='Dữ liệu tham chiếu từ học liệu:\n'+match['context'])
                    if final_design:
                        assert hashlib.sha256(match['context'].encode()).hexdigest() == match['contextSha256']
                    if method == 'EVIDENCE_PROMPT':
                        req['description'] += ' Trong lời giải mỗi câu, trích nguyên văn một câu ngắn từ học liệu chứng minh đáp án và giải thích mối liên hệ.'
                block.append((path,row))
            if block:blocks.append(block)
    return blocks

def execute(provider,limit):
    blocks=prepare_run(provider)
    lecturer,admin=Client('C130124'),Client('SYSADMIN')
    created=0
    for block in blocks:
        if created>=limit:break
        if (out/'STOP_MAIN').exists():break
        settings=admin.api('admin/ai-settings')
        if (settings.get('provider'),settings.get('model'),settings.get('status'))!=(provider,MODELS[provider],'WORKING'):
            raise RuntimeError('Production provider changed or unavailable')
        candidates=block[:limit-created]
        pending=[]
        for path,row in candidates:
            row.update(status='DISPATCHING',submittedAt=datetime.now(timezone.utc).isoformat())
            save(path,row)
            try:
                accepted=lecturer.api('ai/generate/questions',row['request'])
            except RuntimeError as e:
                row.update(status='REJECTED',error=e.args)
                save(path,row)
                raise
            row.update(jobId=accepted['jobId'],status='PENDING')
            save(path,row)
            pending.append((path,row))
            created+=1
        failures=0
        expiry=time.monotonic()+480
        while pending:
            rem=[]
            for path,row in pending:
                response=lecturer.api('ai/jobs/'+row['jobId'])
                status=response['summary']['status']
                if status not in TERMINAL:
                    rem.append((path,row))
                    continue
                row.update(status=status,result=response.get('result'),generationTrace=response.get('generationTrace'),errorCode=response.get('errorCode'),actualModel=response.get('model'))
                save(path,row)
                valid_terminal=status=='COMPLETED' or (status=='FAILED' and row.get('errorCode')=='INVALID_AI_OUTPUT')
                failures+=int(not valid_terminal or response.get('model')!=row['model'])
                print(path.stem,status,len(row.get('result') or []),flush=True)
            pending=rem
            if pending:
                if time.monotonic()>expiry:raise RuntimeError('Pending jobs retained for reconciliation')
                time.sleep(12)
        if failures:raise RuntimeError('Unexpected job failure; inspect logs before submitting more')

if __name__=='__main__':
    arg=ArgumentParser()
    arg.add_argument('provider',choices=MODELS)
    arg.add_argument('--limit',type=int,required=True)
    args=arg.parse_args()
    execute(args.provider,args.limit)
