from prod import R,Client
import json,time
def run(x):
 f=R/'pilot.json'
 if not f.exists():
  s=next(s for s in x.api('subjects') if s['code']=='CN1')
  c=next(c for c in x.api('chapters?subjectId='+s['id']) if c['code']=='MLDL')
  body=dict(count=3,difficulty='MEDIUM',subjectId=s['id'],chapterId=c['id'],language='VI',includeImages=False,imageMode='NONE',contextMode='NO_CONTEXT',description='Soạn ba câu hỏi trắc nghiệm về mô hình nơ ron nhân tạo, mỗi câu bốn phương án, một đáp án đúng và giải thích. Đánh giá khả năng hiểu và vận dụng ở mức trung bình.')
  with f.open('x',encoding='utf8') as out:json.dump(dict(request=body),out,ensure_ascii=False)
  result=x.api('ai/generate/questions',body)
  f.write_text(json.dumps(dict(request=body,jobId=result['jobId']),ensure_ascii=False),encoding='utf8')
 d=json.loads(f.read_text(encoding='utf8'));jid=d['jobId']
 for _ in range(12):
  j=next(j for j in x.api('ai/jobs?page=0&size=20')['items'] if j['jobId']==jid)
  print(j['status'],j.get('errorCode'),flush=True)
  if j['status'] in ('COMPLETED','FAILED','CANCELLED'):
   d['status']=j['status']
   if j['status']=='COMPLETED':
    v=x.api('ai/jobs/'+jid+'/result')
    print(len(v))
    d['result']=v if isinstance(v,list) else {k:v[k] for k in v if k in ['result','output','resultJson','questions','usage','provider','model','trace']}
   f.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
   return
  time.sleep(4)
