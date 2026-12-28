import json,re,urllib.request as url,urllib.error,os
from pathlib import Path
R=Path(__file__).resolve().parent
ROOT=R.parents[1]
class Client:
 def __init__(self,code):
  self.token=''
  line=next(l for l in (ROOT/'.env.integrations.local').read_text(encoding='utf-8-sig').splitlines() if code in l and '|' in l)
  self.token=self.api('auth/web/login',dict(lecturerCode=code,password=os.getenv('HAU_'+code) or line.split('|')[1].strip(),remember=False))['accessToken']
 def api(self,path,body=None):
  headers={'User-Agent':'HAU-Exam-Research/1.0','Accept':'application/json','Content-Type':'application/json','Origin':'https://exam.nova.io.vn'}
  if not self.token:headers['X-HAU-Web-Auth']='1'
  if self.token:headers['Authorization']='Bearer '+self.token
  req=url.Request('https://api.nova.io.vn/api/v1/'+path,headers=headers,data=json.dumps(body).encode() if body!=None else None)
  try:
   with url.urlopen(req,timeout=35) as resp:d=json.load(resp)
  except urllib.error.HTTPError as e:
   try:c=json.loads(e.read()).get('code')
   except:c=None
   raise RuntimeError((e.code,c)) from None
  return d.get('data',d) if isinstance(d,dict) else d
if __name__=='__main__':
 for code in ('C130124','A130124'):
  x=Client(code)
  s=x.api('subjects');print(code,len(s),[a['code'] for a in s][:20])
  if code[0]=='C':
   jobs=x.api('ai/jobs?page=0&size=5')['items']
   print(list(jobs[0]),[(j.get('provider'),j.get('model'),j.get('status')) for j in jobs])
