import assert from 'node:assert/strict';
import {readFile,writeFile} from 'node:fs/promises';
const password=process.env.HAU_LOCAL_TEST_PASSWORD;
const gateway='http://localhost:8080';
const result={startedAt:new Date().toISOString(),environment:'Docker local, PostgreSQL compose volume',checks:[]};
const tag=Date.now().toString(36).toUpperCase();
const file=process.env.HAU_EXAM_ONLY==='true'?'docx/Bao/ket-qua-de-thi-local.json':'docx/Bao/ket-qua-nghiep-vu-local.json';
function check(step,res){result.checks.push({step,http:res.status,code:res.code??null});return res;}
async function req(path, session, method='GET', body){
  const headers=new Headers();
  if(session) headers.set('Authorization','Bearer '+session.accessToken);
  if(body!==undefined) headers.set('Content-Type','application/json');
  const response=await fetch(gateway+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body),signal:AbortSignal.timeout(40000)});
  if(response.headers.get('content-type')?.includes('application/pdf')){
    return {status:response.status,pdfMagic:Buffer.from(await response.arrayBuffer()).subarray(0,5).toString()};
  }
  const json=await response.json().catch(()=>({}));
  return {status:response.status,code:json.code,data:json.data};
}
function ok(res){assert.ok(res.status>=200&&res.status<300,'HTTP '+res.status+' '+(res.code??''));return res.data;}
function login(lecturerCode){return req('/api/v1/auth/login',null,'POST',{lecturerCode,password});}
try{
  assert.ok(password);
  const sessions=[];
  for(const [index,code] of ['SYSAMIN','A130124','C130124'].entries()){
    if(index) await new Promise(resolve=>setTimeout(resolve,1300));
    sessions.push(ok(check('Login role '+(index+1),await login(code))));
  }
  const [admin,subject,user]=sessions;
  assert.deepEqual([admin.role,subject.role,user.role],['SYSTEM_ADMIN','SUBJECT_ADMIN','USER']);
  result.checks.push({step:'Three role sessions',status:'PASS'});
  const pilot=JSON.parse(await readFile('docx/Bao/ket-qua-pilot-rag.json','utf8'));
  const {subjectId,chapterId}=pilot.task;
  const facultyId=subject.facultyId??'CNTT';
  try{
    const assignment=ok(check('Create assignment',await req('/api/v1/question-assignments',subject,'POST',{subjectId,chapterId,lecturerId:user.userId,requiredQuestionCount:1,requiredEasy:0,requiredMedium:1,requiredHard:0,deadline:new Date(Date.now()+604800000).toISOString().slice(0,10),note:'Kiểm thử nghiệp vụ cục bộ '+tag})));
    const assignmentPath='/api/v1/question-assignments/'+assignment.id;
    ok(check('Lecturer reads assigned work',await req(assignmentPath,user)));
    const draft=ok(check('Create draft question',await req('/api/v1/questions',user,'POST',{
      subjectId,chapterId,facultyId,assignmentId:assignment.id,
      content:'Theo học liệu, Hội nghị toàn quốc tháng 8 năm 1945 họp ở đâu? (QA '+tag+')',type:'SINGLE_CHOICE',difficulty:'MEDIUM',
      options:['Tân Trào','Pác Bó','Bến Tre','Huế'].map((content,index)=>({content,label:'ABCD'[index],correct:index===0,sortOrder:index}))
    })));
    const question='/api/v1/questions/'+draft.id;
    ok(check('Lecturer submits question',await req(question+'/submit',user,'POST')));
    assert.equal(check('Lecturer cannot approve',await req(question+'/approve',user,'POST')).status,403);
    ok(check('Subject administrator approves',await req(question+'/approve',subject,'POST')));
    const progress=ok(check('Read approval progress',await req(assignmentPath,user)));
    assert.equal(progress.progress.approved,1);
    result.approvedProgress=progress.progress.approved;
    const matrix=ok(check('Create exam matrix',await req('/api/v1/exam-matrices',subject,'POST',{
      name:'Ma trận QA '+tag,subjectId,facultyId,totalQuestions:1,rules:[{chapterId,difficulty:'MEDIUM',questionCount:1}]
    })));
    const approved=ok(check('Read approved questions',await req('/api/v1/questions/approved?subjectId='+subjectId+'&chapterId='+chapterId+'&difficulty=MEDIUM&size=100&sort=createdAt,asc',subject)));
    result.candidateTotal=approved.totalElements;
    const capacity=check('Check exam matrix capacity',await req('/api/v1/exam-matrices/'+matrix.id+'/capacity',subject));
    result.capacityOk=capacity.status===200;
    const exam=ok(check('Generate exam',await req('/api/v1/exams/generate',subject,'POST',{
      name:'Đề kiểm thử cục bộ '+tag,examCode:'QA-'+tag,durationMinutes:15,matrixId:matrix.id,startCode:1,endCode:1
    })));
    const pdf=check('Download exam PDF',await req('/api/v1/exams/'+exam.id+'/pdf',subject));
    assert.equal(pdf.status,200);
    assert.equal(pdf.pdfMagic,'%PDF-');
    result.examPdfVerified=true;
  }catch(e){result.examIssue=e.message;}
  if(process.env.HAU_EXAM_ONLY!=='true') try{
    const conf=Object.fromEntries((await readFile('.env.integrations.local','utf8')).split(/\r?\n/).flatMap(line=>{
      const m=/^(SMTP_[A-Z_]+)=(.*)$/.exec(line);
      return m?[[m[1],m[2].trim().replace(/^(['"])(.*)\1$/,'$2')]]:[];
    }));
    const recipient=conf.SMTP_TEST_RECIPIENT;
    assert.ok(recipient,'No designated SMTP test recipient');
    const path='/api/v1/admin/email-settings';
    let settings=ok(check('Read SMTP settings flags',await req(path,admin)));
    if (!settings.enabled || !settings.passwordConfigured) {
      settings=ok(check('Save authorized local SMTP settings',await req(path,admin,'PUT',{
        smtpHost:conf.SMTP_HOST,smtpPort:Number(conf.SMTP_PORT),smtpUsername:conf.SMTP_USERNAME,smtpPassword:conf.SMTP_APP_PASSWORD,
        fromEmail:conf.SMTP_FROM_EMAIL,fromName:conf.SMTP_FROM_NAME,security:conf.SMTP_SECURITY.toUpperCase(),
        enabled:/^true$/i.test(conf.SMTP_ENABLED)
      })));
    }
    result.smtpFlags={enabled:settings.enabled,passwordConfigured:settings.passwordConfigured,security:settings.security};
    const smtp=check('Send SMTP test mail',await req(path+'/test',admin,'POST',{recipient}));
    const contact=ok(check('Public contact creation',await req('/api/v1/public/contact',null,'POST',{
      name:'Kiểm thử HAU EXAM',email:recipient,subject:'Liên hệ thử '+tag,
      message:'Tin nhắn thử nghiệm trên môi trường cục bộ.'
    })));
    const contactPath='/api/v1/admin/contact/'+contact.id;
    assert.equal(check('Lecturer cannot read admin contact',await req(contactPath,user)).status,403);
    const saved=ok(check('System administrator reads persisted contact',await req(contactPath,admin)));
    assert.equal(saved.email,recipient);
    assert.equal(saved.status,'NEW');
    const reply=check('Reply to persisted contact',await req(contactPath+'/reply',admin,'POST',{
      replyMessage:'Phản hồi kiểm thử HAU EXAM trên môi trường cục bộ '+tag
    }));
    const after=ok(check('Verify persisted contact status after reply',await req(contactPath,admin)));
    assert.equal(after.status,reply.status<300?'REPLIED':'NEW');
    result.smtpAccepted=smtp.status>=200&&smtp.status<300;
    result.contactSmtpAccepted=reply.status>=200&&reply.status<300;
    result.contactStatus=after.status;
    result.inboxVerified=false;
  }catch(e){result.contactIssue=e.message;}
}catch(e){result.blocked=e.message;}
result.finishedAt=new Date().toISOString();
await writeFile(file,JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result,null,2));

