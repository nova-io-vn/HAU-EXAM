"""Prepare the next verified source tasks using the existing faculty-admin workflow."""
from pathlib import Path
import hashlib,json
from urllib.error import HTTPError
from phase5_corpus_36_pilot import Client,R,ROOT,out,read,save,ensure,textbooks
choices = [
    (3,'RAG379-VL3','Vật lý 3 và thí nghiệm',1,'Dao động – sóng','Biên độ, chu kỳ và tần số của dao động điều hòa',14,'physics'),
    (7,'RAG379-TKT','Toán kỹ thuật',2,'Các phép biến đổi tích phân','Điều kiện hội tụ của phép biến đổi Laplace',81,'mathematics'),
    (8,'RAG26-TCC','Toán cao cấp',2,'Hệ phương trình tuyến tính','Nghiệm của hệ phương trình tuyến tính thuần nhất',50,'mathematics'),
    (11,'RAG26-KTCT','Kinh tế chính trị',3,'Sản xuất hàng hóa và các quy luật kinh tế của sản xuất hàng hóa','Giá trị sử dụng và giá trị của hàng hóa',37,'political_economy'),
    (12,'PTIT379-T02','Khởi sự kinh doanh',1,'Tổng quan về khởi sự kinh doanh','Liệt kê và sàng lọc các ý tưởng kinh doanh',40,'business'),
    (14,'RAG379-KTTC2','Kế toán tài chính 2',5,'Kế toán tài sản cố định và đầu tư','Tính khấu hao tài sản cố định theo phương pháp đường thẳng',36,'accounting'),
    (18,'RAG26-LSD','Lịch sử Đảng Cộng sản Việt Nam',1,'Đảng Cộng sản Việt Nam ra đời và lãnh đạo đấu tranh giành chính quyền','Văn kiện được thông qua tại Hội nghị thành lập Đảng',29,'party_history'),
    (20,'RAG26-KTVM','Kinh tế vĩ mô',2,'Đo lường sản lượng quốc gia','Thu nhập cá nhân, thu nhập khả dụng và các chỉ tiêu so sánh quốc tế',42,'macroeconomics'),
    (23,'PROD-QAHTTT','Hệ thống thông tin quản lý',1,'Tổng quan về hệ thống thông tin quản lý','Phân biệt dữ liệu, thông tin và hệ thống thông tin quản lý',12,'information_systems'),
    (25,'PTIT379-T23','Điện tử tương tự',2,'Bộ khuếch đại thuật toán','Hệ số khuếch đại của mạch khuếch đại đảo dùng hồi tiếp âm',48,'electronics'),
    (35,'RAG379-TCTT','Tài chính tiền tệ',2,'Thị trường tài chính','Phân loại thị trường tài chính theo kỳ hạn của vốn lưu chuyển',46,'finance'),
]

def run():
    a,c=[Client(k) for k in ('A130124','C130124')]
    subjects={v['code']:v for v in a.api('subjects')}
    lecturer=next(v for v in a.api('subjects/'+subjects['PTIT379-T01']['id']+'/lecturers') if v['lecturerCode']=='C130124')
    inventory={r['source']:r for r in read(out/'inventory.json')}
    target=out/'next_tasks.json'
    done=read(target) if target.exists() else []
    present={row['source']['source'] for row in done if row['structureStatus'] in ('READY','MANUAL_DOCX')}
    for idx,code,title,ordinal,chapter,topic,page,family in choices:
        if idx in present:continue
        source=inventory[idx]
        pdf=ROOT/'demo/mơi'/source['localFilename']
        assert hashlib.sha256(pdf.read_bytes()).hexdigest()==source['sha256']
        assert c.api('documents/'+source['documentId'])['checksum']==source['sha256']
        s=subjects.get(code) or a.api('subjects',dict(code=code,name=title,managingFacultyId='CNTT',participatingFacultyIds=['CNTT']))
        sid=s['id']
        lp=f'subjects/{sid}/lecturers'
        if not any(v['userId']==lecturer['userId'] for v in a.api(lp)):a.api(lp,dict(userId=lecturer['userId']))
        chapter_path='chapters?subjectId='+sid
        old=a.api(chapter_path)
        next_order=max((int(v.get('ordinal') or 0) for v in old),default=0)+1
        ch=next((v for v in old if v['name'].casefold()==chapter.casefold()),None) or ensure(a,chapter_path,dict(subjectId=sid,code=f'R36-C{ordinal:02d}',name=chapter,ordinal=next_order))
        cid=ch['id']
        node=ensure(a,'topics?chapterId='+cid,dict(chapterId=cid,code=f'R36-S{idx:02d}',name=topic))
        try:
            structure=(textbooks(a,sid,pdf) if pdf.suffix.lower()==".pdf" else {"status":"MANUAL_DOCX","id":None})
        except HTTPError as error:
            structure={'status':f'HTTP_{error.code}','id':None}
        item=dict(source=source,scope=dict(subjectId=sid,chapterId=cid,topicId=node['id']),subjectCode=code,
                  topic=topic,physicalPageReference=page,sourceFamily=family,structureStatus=structure['status'],structureId=structure['id'])
        done=[row for row in done if row['source']['source']!=idx]+[item]
        save(target,done)
        print(idx,code,structure['status'],flush=True)
if __name__=='__main__':run()
