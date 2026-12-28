from prod import R,Client,json,re
import time
x=Client('A130124')
subjects={v['code']:v for v in x.api('subjects')}
teacher=next(v['userId'] for v in x.api('subjects/'+subjects['CN1']['id']+'/lecturers') if v['lecturerCode']=='C130124')
def ensure(path,body):
 items=x.api(path)
 old=next((a for a in items if a['code']==body['code']),None)
 if old:
  assert old['name']==body['name']
  return old
 return x.api(path.split('?')[0],body)
for t in json.loads((R/'tasks.json').read_text(encoding='utf8')):
 code='PTIT379-'+t['id']
 file=R/(code+'.json')
 if file.exists():continue
 name=re.sub('^(BG |Bài giảng |Giáo trình )| - [0-9]{4}$','',t['file'][:-4])
 title='[PTIT 379] '+name[0].upper()+name[1:]
 s=subjects.get(code) or x.api('subjects',dict(code=code,name=title,managingFacultyId='CNTT',participatingFacultyIds=['CNTT']))
 assert s['name']==title and s['managingFacultyId']=='CNTT'
 sid=s['id']
 url='subjects/'+sid+'/lecturers'
 if not any(v['userId']==teacher for v in x.api(url)):x.api(url,dict(userId=teacher))
 ch=ensure('chapters?subjectId='+sid,dict(subjectId=sid,code='CD01',name='Chuyên đề thực nghiệm · trang %s–%s'%tuple(t['pages']),ordinal=1))
 topic=ensure('topics?chapterId='+ch['id'],dict(chapterId=ch['id'],code='ND01',name=t['topic']))
 file.write_text(json.dumps(dict(subjectId=sid,chapterId=ch['id'],topicId=topic['id'])))
 print(code,flush=True)
 time.sleep(.6)
