from prod import Client,R,json,url,os
from prepare import extract,paths,hashlib
import time,random,sys,itertools
from datetime import datetime,timezone
import tiktoken
provider=os.getenv('HAU_ENGINE','OPENAI')
assert provider in ['OPENAI','GEMINI']
model='gpt-4.1-mini' if provider=='OPENAI' else 'gemini-3.1-flash-lite'
base=R/('gpt' if provider=='OPENAI' else 'gemini')
base.mkdir(exist_ok=True)
enc=tiktoken.get_encoding('o200k_base')
INPUT_RATE=0.70
OUTPUT_RATE=2.80
USAGE_PATH=R/'usage_estimates.json'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def save(p,d):
 tmp=p.with_suffix('.tmp')
 tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
 tmp.replace(p)
def now():return datetime.now(timezone.utc).isoformat()
def usage_estimate(d):
 instructions=('Generate the requested count of multiple-choice questions as a single JSON object with a "questions" array. Each item must contain question, options, correctAnswer, difficulty, and explanation. Output four options A, B, C and D. Use one correctAnswer label, EASY, MEDIUM or HARD, requested language, and only JSON.')
 req=json.dumps(d['request'],ensure_ascii=False,separators=(',',':'))
 context_text=''
 if d['request'].get('documentId'):
  parts=d['name'].split('_')
  task=next(t for t in tasks if d['name'].startswith(t['id']+'_'))
  context_text=context(task,'_'.join(parts[1:-1]))
 input_n=len(enc.encode(instructions+'CONTEXT:\n'+context_text+'\nREQUEST:\n'+req))
 # The server's additional evidence contract and provider message framing are not returned in usage metadata.
 input_n=int(input_n*1.25)+256+(768 if 'evidence' in d['name'] else 0)
 output_n=len(enc.encode(json.dumps({'questions':d.get('questions',[])},ensure_ascii=False,separators=(',',':'))))
 output_n=int(output_n*1.20)+128
 cost=(input_n*INPUT_RATE+output_n*OUTPUT_RATE)/1_000_000 if provider=='OPENAI' else None
 return dict(input_tokens_estimate=input_n,output_tokens_estimate=output_n,cost_usd_estimate=cost,price_input_per_million=INPUT_RATE if provider=='OPENAI' else None,price_output_per_million=OUTPUT_RATE if provider=='OPENAI' else None,estimation='o200k_base; 25% input and 20% output margin; excludes unknown provider-specific usage; not billing usage')
def refresh_usage():
 jobs=[]
 for p in base.glob('*.json'):
  d=read(p)
  if d.get('status')=='COMPLETED' and d.get('questions'):
   if not d.get('usage_estimate'):d['usage_estimate']=usage_estimate(d);save(p,d)
   jobs.append(d)
 report=dict(provider=provider,model=model,completed_jobs=len(jobs),questions_returned=sum(len(d['questions']) for d in jobs),input_tokens_estimate=sum(d['usage_estimate']['input_tokens_estimate'] for d in jobs),output_tokens_estimate=sum(d['usage_estimate']['output_tokens_estimate'] for d in jobs),cost_usd_estimate=sum(d['usage_estimate'].get('cost_usd_estimate') or 0 for d in jobs),scope='This experiment folder only; provider usage/billing is not exposed by AI job API.',updated_at=now())
 save(USAGE_PATH,report)
 return report
def upload(x,name,data):
 b='----hau379'+os.urandom(8).hex()
 payload=('--'+b+'\r\nContent-Disposition: form-data; name="file"; filename="'+name+'.txt"\r\nContent-Type: text/plain\r\n\r\n'+data+'\r\n--'+b+'--\r\n').encode()
 req=url.Request('https://api.nova.io.vn/api/v1/documents',headers={'User-Agent':'HAU-Exam-Research/1.0','Origin':'https://exam.nova.io.vn','Authorization':'Bearer '+x.token,'Content-Type':'multipart/form-data; boundary='+b},data=payload)
 with url.urlopen(req,timeout=45) as r:return json.load(r)['data']['id']
tasks=read(R/'tasks.json')
modes=['no','full','cosine','bm25','aspect','evidence','dense','hybrid']
equal_modes=['cosine_eq','bm25_eq','aspect_eq','dense_eq','hybrid_eq']
CONTEXT_CACHE={}
def context(t,m):
 cache_key=(t['id'],m)
 if cache_key in CONTEXT_CACHE:return CONTEXT_CACHE[cache_key]
 s=extract(next(p for p in paths if p.name==t['file']),t['pages'][0]+2)
 equal=m.endswith('_eq'); method=m[:-3] if equal else m
 if method=='no':CONTEXT_CACHE[cache_key]='';return ''
 assert hashlib.sha256(s.encode()).hexdigest()==t['text_hash']
 if method=='full':CONTEXT_CACHE[cache_key]=s;return s
 words=s.split()
 indices=read(R/'retrieval'/(t['id']+'.json'))['selected'][method]
 parts=[' '.join(words[85*j:85*j+100]) for j in indices]
 result='\n'.join(parts)
 if not equal or len(enc.encode(result))<=256:CONTEXT_CACHE[cache_key]=result;return result
 tokens=result.split();lo=0;hi=len(tokens)
 while lo<hi:
  mid=(lo+hi+1)//2
  if len(enc.encode(' '.join(tokens[:mid])))<=256:lo=mid
  else:hi=mid-1
 result=' '.join(tokens[:lo]);CONTEXT_CACHE[cache_key]=result;return result
def prompt(t,m):
 method=m[:-3] if m.endswith('_eq') else m
 p='Soạn ba câu hỏi trắc nghiệm về '+t['topic']+', mỗi câu bốn phương án, một đáp án đúng và giải thích. Đánh giá khả năng hiểu và vận dụng ở mức trung bình.'
 if method=='evidence':p+=' Trong lời giải mỗi câu, trích nguyên văn một câu ngắn từ học liệu chứng minh đáp án và giải thích mối liên hệ.'
 return p
def verify(admin):
 cfg=admin.api('admin/ai-settings')
 if (cfg['provider'],cfg['model'])!=(provider,model):raise RuntimeError('MODEL_CHANGED')
def submit(x,t,m,rep):
 name=t['id']+'_'+m+'_'+str(rep)
 f=base/(name+'.json')
 if f.exists():return read(f)
 src=context(t,m)
 meta=read(R/('PTIT379-'+t['id']+'.json'))
 body=dict(**meta,count=3,difficulty='MEDIUM',language='VI',includeImages=False,imageMode='NONE',description=prompt(t,m),contextMode='FULL_DOCUMENT' if src else 'NO_CONTEXT',chunkSize=100,chunkOverlap=15,retrievalTopK=2)
 digest=hashlib.sha256(src.encode()).hexdigest()
 if src:
  path=R/('source_'+t['id']+'_'+digest[:12]+'.json')
  if not path.exists():save(path,dict(doc=upload(x,'PTIT379_'+t['id']+'_'+digest[:8],src)))
  body['documentId']=read(path)['doc']
 d=dict(name=name,condition=('equal_budget' if m.endswith('_eq') else 'natural_context'),request=body,source_sha256=digest,context_tokenizer='o200k_base',context_token_budget=(256 if m.endswith('_eq') else None),context_tokens=len(enc.encode(src)),provider_setting=provider,model_setting=model,time=now(),status='DISPATCHING')
 save(f,d)
 j=x.api('ai/generate/questions',body)
 d.update(jobId=j['jobId'],status='PENDING')
 save(f,d)
 return d
def poll(x,pending,admin):
 end=time.monotonic()+240
 while pending:
  jobs=x.api('ai/jobs?page=0&size=20')['items']
  for j in jobs:
   if j['jobId'] not in pending or j['status'] not in ('COMPLETED','FAILED','CANCELLED'):continue
   d=pending.pop(j['jobId'])
   d.update({k:j.get(k) for k in ['status','startedAt','completedAt','errorCode']})
   if j['status']=='FAILED' and d.get('retryCount',0)<1:
    retry=admin.api('admin/ai/jobs/'+j['jobId']+'/retry',{})
    d['retryCount']=d.get('retryCount',0)+1;d['retryJobId']=retry['jobId'];d['status']='PENDING'
    save(base/(d['name']+'.json'),d);pending[retry['jobId']]=d;continue
   if j['status']=='COMPLETED':
    v=x.api('ai/jobs/'+j['jobId'])
    d['trace']=v.get('generationTrace')
    d['questions']=v.get('result')
    if not isinstance(d['questions'],list):d['questions']=x.api('ai/jobs/'+j['jobId']+'/result')
    if not d['trace'] or d['trace']['model']!=model or d['trace'].get('provider')!=provider: d['status']='CHECK_MODEL'
    else:d['provider']=provider;d['model']=model;d['usage_estimate']=usage_estimate(d)
   save(base/(d['name']+'.json'),d)
   print(d['name'],d['status'],len(d.get('questions',[])),flush=True)
  if time.monotonic()>end:raise RuntimeError('poll timeout')
  if pending:time.sleep(5)
def main(limit):
 x=Client('C130124');admin=Client('SYSADMIN');verify(admin)
 assigned={v['code'] for v in x.api('subjects')}
 assert all('PTIT379-'+t['id'] in assigned for t in tasks)
 print('Verified 24 courses',flush=True)
 todo=[]
 for r in range(1,4):
  for t in tasks:
   order=modes.copy();random.Random(str(r)+t['id']).shuffle(order)
   todo.extend((t,m,r) for m in order)
 for r in range(1,3):
  for t in tasks:
   order=equal_modes.copy();random.Random('equal'+str(r)+t['id']).shuffle(order)
   todo.extend((t,m,r) for m in order)
 todo=todo[:limit]
 refresh=time.monotonic()
 for i in range(0,len(todo),3):
  if (R/'STOP').exists():break
  group=todo[i:i+3]
  if not all((R/'retrieval'/(t['id']+'.json')).exists() for t,m,r in group):raise RuntimeError('MISSING_RANKING')
  if all((base/(t['id']+'_'+m+'_'+str(r)+'.json')).exists() and read(base/(t['id']+'_'+m+'_'+str(r)+'.json'))['status']=='COMPLETED' for t,m,r in group):continue
  if time.monotonic()-refresh>540:
   x=Client('C130124');admin=Client('SYSADMIN');refresh=time.monotonic()
  verify(admin)
  pending={}
  for t,m,r in group:
   d=submit(x,t,m,r)
   if d['status']=='PENDING':pending[d['jobId']]=d
   elif d['status']!='COMPLETED':raise RuntimeError(d['name'])
  if pending:poll(x,pending,admin)
  verify(admin)
  usage=refresh_usage()
  print('CUMULATIVE_ESTIMATE_USD',round(usage['cost_usd_estimate'],4),flush=True)
  if provider=='OPENAI' and usage['cost_usd_estimate']>=45:raise RuntimeError('OPENAI_ESTIMATE_RESERVE_REACHED')
  if any(read(base/(t['id']+'_'+m+'_'+str(r)+'.json'))['status'] not in ('COMPLETED','FAILED') for t,m,r in group):raise RuntimeError('FAILED_JOB_STATE')
if __name__=='__main__':main(int(sys.argv[1]))
