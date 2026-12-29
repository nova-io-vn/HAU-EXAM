from prod import Client,ROOT,json,url
def keys():
 data=dict(l.split('=',1) for l in (ROOT/'.env.integrations.local').read_text(encoding='utf-8-sig').splitlines() if l.startswith(('GEMINI_API_KEY=','OPENAI_API_KEY=')))
 return {k:v.strip().strip(chr(34)).strip(chr(39)) for k,v in data.items()}
def change(target, *, replace_key=False):
 a=Client('SYSADMIN')
 cfg=a.api('admin/ai-settings')
 if cfg['provider']==target and not replace_key:return
 assert cfg['provider'] in ('OPENAI','GEMINI') and cfg['model'] in ('gpt-4.1-mini','gemini-3.1-flash-lite')
 key=keys()[target+'_API_KEY']
 name='gpt-4.1-mini' if target=='OPENAI' else 'gemini-3.1-flash-lite'
 body=dict(provider=target,model=name,apiKey=key,persona=cfg['persona'],personaInstructions=cfg['personaInstructions'])
 req=url.Request('https://api.nova.io.vn/api/v1/admin/ai-settings',method='PUT',data=json.dumps(body).encode(),headers={'User-Agent':'HAU-Exam-Research/1.0','Content-Type':'application/json','Authorization':'Bearer '+a.token,'Origin':'https://exam.nova.io.vn'})
 with url.urlopen(req,timeout=30) as response:
  meta=json.load(response)['data']
  assert meta['provider']==target and meta['model']==name and meta['apiKeyConfigured']
 print('Setting:',target,name,flush=True)
def check():
 a=Client('SYSADMIN')
 d=a.api('admin/ai-settings/test',{})
 print(d['provider'],d['status'],d.get('lastErrorCode'))
 return d['status']
