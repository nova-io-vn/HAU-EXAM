"""Pilot budget-matched passages from original PDFs through the HAU EXAM job API."""
from collections import Counter
from pathlib import Path
import math, hashlib, random, re, time, unicodedata, zipfile
from xml.etree import ElementTree as ET
import numpy as np
import pymupdf
import tiktoken
import torch
from sklearn.feature_extraction.text import HashingVectorizer, TfidfVectorizer
from transformers import AutoModel, AutoTokenizer
from underthesea import word_tokenize

from phase5_corpus_36_pilot import Client, ROOT, out, read, save

METHODS = ('hashed_cosine', 'bm25_vi', 'aspect', 'bge_m3', 'hybrid_rrf60')
CAP = 256
ENC = tiktoken.get_encoding('o200k_base')
RUN = out/'matched_context_pilot'
RUN.mkdir(exist_ok=True)

def order(scores):
    return np.argsort(-np.asarray(scores), kind='stable').tolist()

def bm25(query, corpus):
    docs = [Counter(s.split()) for s in corpus]
    df = Counter(term for doc in docs for term in doc)
    avg = sum(sum(doc.values()) for doc in docs)/len(docs)
    return order([sum(math.log1p((len(docs)-df[t]+0.5)/(df[t]+0.5))*doc[t]*2.2
                      /(doc[t]+1.2*(0.25+0.75*sum(doc.values())/avg))
                      for t in set(query.split()) if doc[t]) for doc in docs])

def aspect(terms):
    v = TfidfVectorizer(tokenizer=str.split, token_pattern=None)
    a = v.fit_transform(terms)
    rel = (a[1:]@a[0].T).toarray().ravel()
    facets = (a[1:]@v.transform(terms[0].split()).T).toarray()
    sim = (a[1:]@a[1:].T).toarray()
    covered = np.zeros(facets.shape[1])
    chosen = []
    for _ in range(2):
        redundancy = sim[:,chosen].max(axis=1) if chosen else 0
        scores = .75*np.maximum(facets-covered,0).mean(axis=1)+.25*rel-.25*redundancy
        scores[chosen] = -np.inf
        j = int(scores.argmax())
        if scores[j] <= 0: break
        chosen.append(j)
        covered = np.maximum(covered,facets[j])
    return chosen

def truncate(value):
    ids = ENC.encode(value,disallowed_special=())
    return ENC.decode(ids[:CAP]).rstrip('\ufffd'), min(len(ids),CAP)

def prepare(tasks, target=RUN):
    target.mkdir(exist_ok=True)
    if all((target/f"S{item['source']['source']:02d}_{method}.json").exists() for item in tasks for method in METHODS):
        return
    torch.set_num_threads(4)
    model_dir = next(p.parent for p in (Path.home()/'.cache/huggingface/hub/models--BAAI--bge-m3/snapshots').glob('*/pytorch_model.bin'))
    tok = AutoTokenizer.from_pretrained(model_dir,local_files_only=True)
    model = AutoModel.from_pretrained(model_dir,local_files_only=True).eval()
    for item in tasks:
        source = item['source']
        if all((target/f"S{source['source']:02d}_{method}.json").exists() for method in METHODS):
            continue
        pdf = ROOT/source['relativePath'] if source.get('relativePath') else ROOT/'demo/mơi'/source['localFilename']
        assert hashlib.sha256(pdf.read_bytes()).hexdigest()==source['sha256']
        anchor = item['physicalPageReference']
        if pdf.suffix.lower()=='.docx':
            ns='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
            with zipfile.ZipFile(pdf) as archived:
                root=ET.fromstring(archived.read('word/document.xml'))
            paragraphs=[''.join(v.text or '' for v in p.iter(ns+'t')) for p in root.iter(ns+'p')]
            window=[(n,paragraphs[n-1]) for n in range(max(1,anchor-6),min(len(paragraphs),anchor+6)+1)]
            location='paragraph'
        else:
            with pymupdf.open(pdf) as doc:
                window=[(n,doc[n-1].get_text()) for n in range(max(1,anchor-2),min(len(doc),anchor+2)+1)]
            location='page'
        chunks=[]
        for reference,text in window:
            words=text.split()
            for start in range(0,len(words),85):
                chunks.append((reference,' '.join(words[start:start+100])))
                if start+100>=len(words):break
        assert chunks
        texts = [item['topic'],*[text for _,text in chunks]]
        terms = [word_tokenize(unicodedata.normalize('NFC',t).lower(),format='text') for t in texts]
        # Preserve multi-syllable Vietnamese words produced with an underscore.
        terms = [' '.join(re.findall(r'[\w]+',t)) for t in terms]
        with torch.inference_mode():
            embeddings = []
            for offset in range(0,len(texts),8):
                inputs = tok(texts[offset:offset+8],padding=True,truncation=True,max_length=512,return_tensors='pt')
                hidden = model(**inputs).last_hidden_state[:,0]
                embeddings.extend(torch.nn.functional.normalize(hidden,dim=1).numpy())
        vectors = np.asarray(embeddings)
        dense = order(vectors[1:]@vectors[0])
        lexical = bm25(terms[0],terms[1:])
        h = HashingVectorizer(n_features=256,alternate_sign=False).transform(terms)
        rrf = np.zeros(len(chunks))
        for ranking in (dense,lexical):
            for rank,j in enumerate(ranking,1):rrf[j]+=1/(60+rank)
        methods = dict(hashed_cosine=order((h[1:]@h[0].T).toarray().ravel())[:2],
                       bm25_vi=lexical[:2],aspect=aspect(terms),bge_m3=dense[:2],hybrid_rrf60=order(rrf)[:2])
        for method,indices in methods.items():
            text, tokens = truncate('\n\n'.join(chunks[j][1] for j in indices))
            path = target/f"S{source['source']:02d}_{method}.json"
            if path.exists():continue
            save(path,dict(source=source['source'],sourceSha256=source['sha256'],method=method,
                           passages=[dict(id=j+1,**{location:chunks[j][0]}) for j in indices],
                           modelRevision=model_dir.name,context=text,contextSha256=hashlib.sha256(text.encode()).hexdigest(),
                           contextTokens=len(ENC.encode(text,disallowed_special=())),status='PREPARED'))
        print('Prepared',source['source'],len(chunks),'chunks',flush=True)

def submit(tasks):
    c,ad = Client('C130124'),Client('SYSADMIN')
    state=ad.api('admin/ai-settings')
    assert (state['provider'],state['model'])==('OPENAI','gpt-4.1-mini')
    for item in tasks:
        source=item['source']
        modes=list(METHODS)
        random.Random('matched-v1:'+str(source['source'])).shuffle(modes)
        for method in modes:
            path=RUN/f"S{source['source']:02d}_{method}.json"
            row=read(path)
            if row['status']!='PREPARED':continue
            if not row['context']:
                row['status']='EMPTY_RETRIEVAL'
                save(path,row)
                continue
            prompt='Soạn ba câu hỏi trắc nghiệm về '+item['topic']+'. Mỗi câu có bốn phương án, một đáp án đúng và giải thích. Kiểm tra khả năng hiểu và vận dụng ở mức trung bình.'
            body=dict(**item['scope'],documentId=source['documentId'],count=3,difficulty='MEDIUM',
                      language='VI',includeImages=False,imageMode='NONE',contextMode='NO_CONTEXT',description=prompt,
                      additionalRequirements='Dữ liệu tham chiếu từ học liệu:\n'+row['context'])
            row.update(request=body,status='DISPATCHING')
            save(path,row)
            job=c.api('ai/generate/questions',body)
            row.update(jobId=job['jobId'],status='PENDING')
            save(path,row)
            print('Accepted',source['source'],method,flush=True)

if __name__=='__main__':
    tasks=read(out/'pilot_design.json')
    prepare(tasks)
    submit(tasks)
