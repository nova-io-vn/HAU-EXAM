from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,zipfile,pymupdf,tiktoken
from xml.etree import ElementTree as ET
from phase5_corpus_36_pilot import ROOT,out,read,save
ENC=tiktoken.get_encoding('o200k_base')
def measure(r):
    source=r['source']
    p=ROOT/'demo/mơi'/source['localFilename']
    if p.suffix.lower()=='.pdf':
        with pymupdf.open(p) as doc:
            text='\n'.join(page.get_text() for page in doc)
    else:
        with zipfile.ZipFile(p) as book:
            xml=ET.fromstring(book.read('word/document.xml'))
            text='\n'.join(e.text or '' for e in xml.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'))
    return dict(source=source['source'],sha256=source['sha256'],localInputTokens=len(ENC.encode(text,disallowed_special=())))
def run():
    initial=read(out/'pilot_design.json')
    following=[r for r in read(out/'next_tasks.json') if r['structureStatus'] in ('READY','MANUAL_DOCX','CONFIRMED')]
    assert len({r['source']['source'] for r in initial+following})==len(initial+following)
    with ThreadPoolExecutor(max_workers=4) as pool:
        stats=list(pool.map(measure,initial+following))
    n=len(stats)
    raw=sum(r['localInputTokens'] for r in stats)
    budget_in=int(1.25*3*raw)+n*3*(7*1024+5*256)
    budget_out=n*3*7*2048
    ceiling=round((budget_in*.8+budget_out*3.2)/1e6,4)
    save(out/'gpt_budget_projection.json',dict(tasks=n,openAiJobs=n*21,plannedBothModels=n*42,questionsRequested=n*126,
          tokensInputAllowance=budget_in,tokensOutputAllowance=budget_out,usdAllowance=ceiling,
          ratePerMillion={'input':.8,'output':3.2},status='ESTIMATE_NOT_BILLING',sources=stats))
    print(n,round(raw/1e6,3),'million tokens for one full-text pass',ceiling,'USD reserved estimate')
if __name__=='__main__':run()
