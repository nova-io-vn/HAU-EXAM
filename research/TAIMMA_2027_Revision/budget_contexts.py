from prepare import *
import tiktoken,csv
enc=tiktoken.get_encoding('o200k_base'); budget=256; methods=['cosine','bm25','aspect','dense','hybrid']
def fit(parts):
 out=[]
 for p in parts:
  p=p.strip()
  if not p: continue
  current='\n'.join(out)
  remain=budget-len(enc.encode(current))
  if remain<=0: break
  if len(enc.encode(p))<=remain: out.append(p);continue
  words=p.split();lo=0;hi=len(words)
  while lo<hi:
   mid=(lo+hi+1)//2
   if len(enc.encode(('\n'.join(out)+'\n' if out else '')+' '.join(words[:mid])))<=budget:lo=mid
   else:hi=mid-1
  if lo:out.append(' '.join(words[:lo]))
  break
 result='\n'.join(out)
 if len(enc.encode(result))<=budget:return result
 words=result.split();lo=0;hi=len(words)
 while lo<hi:
  mid=(lo+hi+1)//2
  if len(enc.encode(' '.join(words[:mid])))<=budget:lo=mid
  else:hi=mid-1
 return ' '.join(words[:lo])
tasks=json.loads((R/'tasks.json').read_text(encoding='utf8')); rows=[]
for t in tasks:
 txt=extract(next(p for p in paths if p.name==t['file']),t['pages'][0]+2);words=txt.split();rank=json.loads((R/'retrieval'/(t['id']+'.json')).read_text(encoding='utf8'))['selected']
 for m in methods:
  parts=[' '.join(words[85*j:85*j+100]) for j in rank[m]];ctx=fit(parts);n=len(enc.encode(ctx))
  rows.append(dict(task=t['id'],method=m,budget_tokenizer='o200k_base',budget_tokens=budget,actual_context_tokens=n,selected_window_count=len(rank[m]),passage_sha256=hashlib.sha256(ctx.encode()).hexdigest()))
assert all(x['actual_context_tokens']<=budget for x in rows)
assert all(x['actual_context_tokens']>0 for x in rows)
with (R/'budget_matched_contexts.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print('sources',len(tasks),'rows',len(rows),'budget',budget,'min',min(x['actual_context_tokens'] for x in rows),'median',sorted(x['actual_context_tokens'] for x in rows)[len(rows)//2],'max',max(x['actual_context_tokens'] for x in rows))
