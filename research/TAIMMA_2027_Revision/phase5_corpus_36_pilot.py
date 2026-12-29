from prod import Client,R,ROOT
from pathlib import Path
import json, uuid, urllib.request, random, time

out = R/'phase5_corpus_36'
outcomes = out/'pilot'
outcomes.mkdir(exist_ok=True)
def read(p): return json.loads(p.read_text(encoding='utf8'))
def save(p,v):
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
    tmp.replace(p)

def ensure(admin,path,body):
    existing=next((v for v in admin.api(path) if v['code']==body['code']),None)
    return existing or admin.api(path.split('?')[0],body)

def textbooks(admin,subject,pdf):
    path='textbook-structures?subjectId='+subject
    draft=next((v for v in admin.api(path) if v['originalFileName']==pdf.name),None)
    if draft: return draft
    b=uuid.uuid4().hex
    data=(f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{pdf.name}"\r\nContent-Type: application/pdf\r\n\r\n'.encode()+pdf.read_bytes()+f'\r\n--{b}--\r\n'.encode())
    req=urllib.request.Request('https://api.nova.io.vn/api/v1/'+path,data=data,headers={'Authorization':'Bearer '+admin.token,'Content-Type':'multipart/form-data; boundary='+b,'Origin':'https://exam.nova.io.vn','User-Agent':'HAU-Exam/1.0'})
    with urllib.request.urlopen(req,timeout=140) as resp:return json.load(resp)['data']

def main():
    a,c,ad=[Client(code) for code in ('A130124','C130124','SYSADMIN')]
    config=ad.api('admin/ai-settings')
    assert (config['provider'],config['model'])==('OPENAI','gpt-4.1-mini')
    rows={r['source']:r for r in read(out/'inventory.json')}
    subjects={v['code']:v for v in a.api('subjects')}
    teacher=next(v['userId'] for v in a.api('subjects/'+subjects['PTIT379-T01']['id']+'/lecturers') if v['lecturerCode']=='C130124')
    choices=[
        (24,'PROD-QAGT2','Giải tích II','C01','Ứng dụng phép tính vi phân trong hình học','Độ cong của đường cong phẳng',11),
        (33,'RAG379-TKDN','Thống kê doanh nghiệp','C01','Các phương pháp trình bày số liệu thống kê','Phân biệt thang đo định danh, thứ bậc, khoảng và tỷ lệ',17),
        (36,'PTIT379-T01','Cấu trúc dữ liệu và giải thuật','C04','Ngăn xếp, hàng đợi, danh sách liên kết','Nguyên tắc LIFO của ngăn xếp và FIFO của hàng đợi',77),
    ]
    scope=[]
    for idx,code,name,ch_code,ch_name,topic,page in choices:
        if code not in subjects:
            subjects[code]=a.api('subjects',dict(code=code,name=name,managingFacultyId='CNTT',participatingFacultyIds=['CNTT']))
        sid=subjects[code]['id']
        lecturer_path=f'subjects/{sid}/lecturers'
        if not any(v['userId']==teacher for v in a.api(lecturer_path)):
            a.api(lecturer_path,dict(userId=teacher))
        chapter=ensure(a,'chapters?subjectId='+sid,dict(subjectId=sid,code=ch_code,name=ch_name,ordinal=int(ch_code[1:])))
        cid=chapter['id']
        top=ensure(a,'topics?chapterId='+cid,dict(chapterId=cid,code='RAG36-PILOT',name=topic))
        source=rows[idx]
        pdf=ROOT/'demo/mơi'/source['localFilename']
        draft=textbooks(a,sid,pdf)
        scope.append(dict(source=source,scope=dict(subjectId=sid,chapterId=cid,topicId=top['id']),subjectCode=code,topic=topic,physicalPageReference=page,structureStatus=draft['status'],structureId=draft['id']))
        print('Taxonomy',code,ch_code,draft['status'],flush=True)
    save(out/'pilot_design.json',scope)
    for item in scope:
        source=item['source']
        modes=['NO_CONTEXT','FULL_DOCUMENT','RAG','BM25_RAG','COVERAGE_RAG']
        random.Random('new-corpus-v1:'+str(source['source'])).shuffle(modes)
        for mode in modes:
            path=outcomes/f"S{source['source']:02d}_{mode}.json"
            if path.exists():continue
            body=dict(**item['scope'],count=3,difficulty='MEDIUM',language='VI',includeImages=False,imageMode='NONE',contextMode=mode,chunkSize=500,chunkOverlap=80,retrievalTopK=2,retrievalQuery=item['topic'],description='Soạn ba câu hỏi trắc nghiệm về '+item['topic']+'. Mỗi câu có bốn phương án, một đáp án đúng và giải thích. Kiểm tra khả năng hiểu và vận dụng ở mức trung bình.')
            if mode!='NO_CONTEXT':body['documentId']=source['documentId']
            row=dict(request=body,source=source['source'],sourceSha256=source['sha256'],status='SUBMITTING')
            save(path,row)
            try:
                job=c.api('ai/generate/questions',body)
                row.update(jobId=job['jobId'],status='PENDING')
            except RuntimeError as ex:
                row.update(status='REJECTED',error=ex.args)
                save(path,row)
                if ex.args[0][0]==429: return
            save(path,row)
            print(source['source'],mode,row['status'],flush=True)
if __name__=='__main__':main()
