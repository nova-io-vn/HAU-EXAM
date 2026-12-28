from prepare import *
from underthesea import word_tokenize
import torch,numpy as np,sys
from transformers import AutoModel,AutoTokenizer
from sklearn.feature_extraction.text import TfidfVectorizer,HashingVectorizer
sys.path.insert(0,str(R.parent/'scripts'))
from run_dense_hybrid import windows,bm25
from collections import Counter
import math,random,itertools
torch.set_num_threads(4)
model=next((Path.home()/'.cache/huggingface/hub/models--BAAI--bge-m3/snapshots').glob('*/pytorch_model.bin')).parent
tok=AutoTokenizer.from_pretrained(model,local_files_only=True)
net=AutoModel.from_pretrained(model,local_files_only=True).eval()
def embed(xs):
 out=[]
 with torch.inference_mode():
  for i in range(0,len(xs),8):
   inputs=tok(xs[i:i+8],return_tensors='pt',padding=True,truncation=True,max_length=512)
   out.extend(torch.nn.functional.normalize(net(**inputs).last_hidden_state[:,0],dim=-1).numpy())
 return np.array(out)
def rank(scores):return np.argsort(-scores,kind='stable').tolist()
def seg(s):return word_tokenize(s.lower(),format='text')
def select(terms):
 tf=TfidfVectorizer()
 X=tf.fit_transform(terms)
 rel=(X[1:]@X[0].T).toarray().ravel()
 sim=(X[1:]@X[1:].T).toarray()
 facets=tf.transform(terms[0].split())
 mat=(X[1:]@facets.T).toarray()
 best=np.zeros(mat.shape[1]);chosen=[]
 for _ in range(2):
  gain=np.maximum(mat-best,0).mean(axis=1)
  score=.75*gain+.25*rel-(.25*sim[:,chosen].max(axis=1) if chosen else 0)
  score[chosen]=-np.inf
  if score.max()<=0:break
  j=int(score.argmax());chosen.append(j);best=np.maximum(best,mat[j])
 return chosen
tasks=json.loads((R/'tasks.json').read_text(encoding='utf8'))
out=R/'retrieval';out.mkdir(exist_ok=True)
for task in tasks:
 dest=out/(task['id']+'.json')
 if dest.exists():continue
 text=extract(next(p for p in paths if p.name==task['file']),task['pages'][0]+2)
 assert hashlib.sha256(text.encode()).hexdigest()==task['text_hash']
 chunks=windows(text);xs=[task['topic']]+chunks
 terms=list(map(seg,xs))
 vectors=embed(xs);dense=rank(vectors[1:]@vectors[0])
 lexical=bm25(terms[0],terms[1:])
 hybrid=rank(np.array([sum(1/(61+order.index(i)) for order in [dense,lexical]) for i in range(len(chunks))]))
 H=HashingVectorizer(n_features=256,alternate_sign=False).transform(terms)
 cosine=rank((H[1:]@H[0].T).toarray().ravel())
 asp=select(terms)
 idx=dict(no=[],full=list(range(len(chunks))),cosine=cosine[:2],bm25=lexical[:2],aspect=asp,evidence=asp,dense=dense[:2],hybrid=hybrid[:2])
 sizes={k:len(tok.encode(text if k=='full' else ' '.join(chunks[j] for j in v),add_special_tokens=False)) for k,v in idx.items()}
 dest.write_text(json.dumps(dict(model=model.name,selected=idx,bge_tokens=sizes,bm25_whitespace=bm25(xs[0],chunks)[:2])),encoding='utf8')
 print(task['id'],flush=True)
